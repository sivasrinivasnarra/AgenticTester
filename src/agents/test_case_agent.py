"""Main agent for orchestrating test case generation."""

import json
import uuid
from typing import List, Dict, Any, Optional
from loguru import logger

import sys
import re
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from models import (
    TestCase, TestCategory, TestSubCategory, 
    GenerationRequest, GenerationResponse, EquipmentSpecification
)
from vector_store.faiss_store import FAISSVectorStore
from agents.llm_provider import LLMManager
from agents.web_search import WebSearchAgent


class TestCaseGenerationAgent:
    """Main agent for orchestrating test case generation process."""
    
    def __init__(self, vector_store: FAISSVectorStore = None):
        self.vector_store = vector_store or FAISSVectorStore()
        self.llm_manager = LLMManager()
        self.web_search = WebSearchAgent()
        
        # Test case generation prompt template
        self.prompt_template = self._load_prompt_template()
    
    def _load_prompt_template(self) -> str:
        """Load the test case generation prompt template."""
        return """
You are an expert in 3GPP telecommunications standards and test case generation. Your task is to generate comprehensive test cases for telecom equipment based on the provided specifications and 3GPP standards.

EQUIPMENT SPECIFICATION:
{equipment_spec}

USER REQUIREMENTS:
{user_prompt}

RELEVANT 3GPP STANDARDS:
{gpp_context}

ADDITIONAL CONTEXT:
{web_context}

INSTRUCTIONS:
Generate test cases that cover the specified categories and sub-categories. Each test case must include:

1. Serial Number: Unique identifier (format: TC-CATEGORY-NUMBER)
2. Category: Primary test category
3. Sub-Category: Specific test sub-category
4. Test Description: Detailed description of what is being tested
5. Acceptance Criteria: Clear, measurable criteria for test success
6. Source References: Specific 3GPP clause references

REQUIREMENTS:
- Ensure test cases are specific to the equipment specifications
- Reference relevant 3GPP clauses for each test case
- Make acceptance criteria measurable and objective
- Cover both positive and negative test scenarios where applicable
- Consider equipment-specific parameters (frequency bands, power levels, etc.)

VALID CATEGORIES (use exactly these):
- "RF Conformance"
- "RRM Tests"  
- "Protocol Tests"
- "SIM/USIM Functionality"

VALID SUB-CATEGORIES (use exactly these):
For RF Conformance: "Transmit Power", "Spectrum Emission", "Receiver Sensitivity", "Adjacent Channel"
For RRM Tests: "Handover", "Power Control", "Admission Control", "Load Balancing"
For Protocol Tests: "Attach/Detach", "Paging", "Authentication", "Mobility"
For SIM/USIM Functionality: "Card Detection", "PIN Verification", "File Access", "Security Features"

OUTPUT FORMAT:
Return a JSON array of test cases with the following structure:
[
  {{
    "serial_number": "TC-RF-001",
    "category": "RF Conformance",
    "sub_category": "Transmit Power",
    "test_description": "Verify that the equipment transmits at the specified power level within tolerance",
    "acceptance_criteria": "Transmit power shall be within ±0.5 dB of the specified value",
    "source_references": ["3GPP TS 38.101-1 clause 6.2.1", "3GPP TS 38.141-1 clause 6.1.1"]
  }}
]

CRITICAL REQUIREMENT: You MUST generate exactly {max_cases} test cases. Do not generate fewer or more than requested.

Generate exactly {max_cases} test cases covering the requested categories.
"""
    
    def generate_test_cases(self, request: GenerationRequest) -> GenerationResponse:
        """Generate test cases based on the provided request."""
        request_id = str(uuid.uuid4())
        logger.info(f"Starting test case generation for request {request_id}")
        
        try:
            # Step 1: Retrieve relevant 3GPP context
            gpp_context = self._retrieve_3gpp_context(request)
            
            # Step 2: Perform web search for additional context
            web_context = self._perform_web_search(request)
            
            # Step 3: Generate test cases using LLM
            test_cases = self._generate_with_retry(request, gpp_context, web_context)
            
            # Step 4: Post-process and validate test cases
            validated_cases = self._validate_test_cases(test_cases, request)
            
            # Step 5: Create response with web sources
            web_sources = self._extract_web_sources(web_context)
            
            response = GenerationResponse(
                request_id=request_id,
                test_cases=validated_cases,
                generation_metadata={
                    "gpp_chunks_retrieved": len(gpp_context.get('chunks', [])),
                    "web_results_found": len(web_context.get('results', [])),
                    "llm_provider": self.llm_manager.get_available_providers()[0] if self.llm_manager.get_available_providers() else "none",
                    "generation_time": "calculated_later"
                },
                web_sources=web_sources
            )
            
            logger.info(f"Generated {len(validated_cases)} test cases for request {request_id}")
            return response
            
        except Exception as e:
            logger.error(f"Error generating test cases for request {request_id}: {e}")
            raise
    
    def _retrieve_3gpp_context(self, request: GenerationRequest) -> Dict[str, Any]:
        """Retrieve relevant 3GPP context using vector search."""
        logger.info("Retrieving relevant 3GPP context")
        
        # Create search queries based on user prompt and equipment spec
        search_queries = self._create_search_queries(request)
        
        all_chunks = []
        for query in search_queries:
            results = self.vector_store.search(query, top_k=5, similarity_threshold=0.7)
            all_chunks.extend([result.chunk for result in results])
        
        # Remove duplicates
        unique_chunks = list({chunk.chunk_id: chunk for chunk in all_chunks}.values())
        
        # Format context
        context_text = self._format_3gpp_context(unique_chunks)
        
        return {
            "chunks": unique_chunks,
            "context_text": context_text,
            "queries_used": search_queries
        }
    
    def _create_search_queries(self, request: GenerationRequest) -> List[str]:
        """Create search queries based on request content."""
        queries = []
        
        # Base query from user prompt
        queries.append(request.user_prompt)
        
        # Equipment-specific queries
        if request.equipment_spec.parameters:
            for param, value in request.equipment_spec.parameters.items():
                queries.append(f"{param} {value} conformance testing")
        
        # Category-specific queries
        for category in request.categories:
            queries.append(f"{category.value} test cases 3GPP")
        
        # Sub-category specific queries
        for sub_category in request.sub_categories:
            queries.append(f"{sub_category.value} conformance requirements")
        
        return queries[:5]  # Limit to 5 queries
    
    def _format_3gpp_context(self, chunks: List) -> str:
        """Format 3GPP chunks into context text."""
        if not chunks:
            return "No relevant 3GPP context found."
        
        context = "Relevant 3GPP Standards Context:\n\n"
        
        for i, chunk in enumerate(chunks, 1):
            context += f"{i}. Source: {chunk.source_reference}\n"
            context += f"   Content: {chunk.content[:500]}...\n"
            context += f"   Metadata: {chunk.metadata}\n\n"
        
        return context
    
    def _perform_web_search(self, request: GenerationRequest) -> Dict[str, Any]:
        """Perform web search for additional context."""
        logger.info("Performing web search for additional context")
        
        try:
            # Extract equipment type from specification
            equipment_type = self._extract_equipment_type(request.equipment_spec)
            
            # Perform comprehensive search and get raw results
            web_results_string = self.web_search.search_comprehensive(
                request.user_prompt, 
                equipment_type
            )
            
            # Get raw results for web sources
            raw_results = []
            try:
                # Search for 3GPP updates
                raw_results.extend(self.web_search.search_3gpp_updates(request.user_prompt))
                
                # Search for vendor implementations
                if equipment_type:
                    feature_match = re.search(r'(RF|RRM|Protocol|SIM/USIM)\s*(conformance|test|requirements)', request.user_prompt, re.IGNORECASE)
                    feature = feature_match.group(1) if feature_match else ""
                    if feature:
                        raw_results.extend(self.web_search.search_vendor_implementations(equipment_type, feature))
            except Exception as e:
                logger.warning(f"Error getting raw web results: {e}")
            
            return {
                "results": web_results_string,
                "raw_results": raw_results,
                "equipment_type": equipment_type
            }
            
        except Exception as e:
            logger.warning(f"Web search failed: {e}")
            return {
                "results": "Web search unavailable",
                "raw_results": [],
                "equipment_type": "unknown"
            }
    
    def _extract_equipment_type(self, spec: EquipmentSpecification) -> str:
        """Extract equipment type from specification."""
        content = spec.content.lower()
        
        # Common equipment types
        if "base station" in content or "bs" in content:
            return "base station"
        elif "user equipment" in content or "ue" in content:
            return "user equipment"
        elif "sim" in content or "usim" in content:
            return "sim card"
        elif "core network" in content:
            return "core network"
        else:
            return "telecom equipment"
    
    def _generate_with_llm(self, request: GenerationRequest, gpp_context: Dict, web_context: Dict) -> List[TestCase]:
        """Generate test cases using LLM."""
        logger.info("Generating test cases with LLM")
        
        # Prepare prompt
        prompt = self.prompt_template.format(
            equipment_spec=request.equipment_spec.content[:2000],  # Limit length
            user_prompt=request.user_prompt,
            gpp_context=gpp_context.get('context_text', ''),
            web_context=web_context.get('results', ''),
            max_cases=request.max_test_cases
        )
        
        # Add explicit count requirement at the end
        prompt += f"\n\nIMPORTANT: You must generate EXACTLY {request.max_test_cases} test cases. Count them carefully and ensure the JSON array contains exactly {request.max_test_cases} objects."
        
        try:
            # Generate response
            response = self.llm_manager.generate_response(prompt)
            
            # Parse JSON response
            test_cases_data = self._parse_llm_response(response)
            
            # Convert to TestCase objects
            test_cases = []
            for i, case_data in enumerate(test_cases_data):
                try:
                    # Map invalid categories to valid ones
                    category = self._map_to_valid_category(case_data.get('category', 'RF Conformance'))
                    sub_category = self._map_to_valid_sub_category(case_data.get('sub_category', 'Transmit Power'), category)
                    
                    test_case = TestCase(
                        serial_number=case_data.get('serial_number', f"TC-{i+1:03d}"),
                        category=TestCategory(category),
                        sub_category=TestSubCategory(sub_category),
                        test_description=case_data.get('test_description', ''),
                        acceptance_criteria=case_data.get('acceptance_criteria', ''),
                        source_references=case_data.get('source_references', []),
                        equipment_parameters=request.equipment_spec.parameters
                    )
                    test_cases.append(test_case)
                except Exception as e:
                    logger.warning(f"Error parsing test case {i}: {e}")
            
            return test_cases
            
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise
    
    def _parse_llm_response(self, response: str) -> List[Dict[str, Any]]:
        """Parse LLM response to extract test cases."""
        try:
            # Try to find JSON array in response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback: try to parse the entire response
                return json.loads(response)
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            # Return empty list if parsing fails
            return []
    
    def _validate_test_cases(self, test_cases: List[TestCase], request: GenerationRequest) -> List[TestCase]:
        """Validate and filter test cases."""
        validated = []
        
        for case in test_cases:
            # Basic validation
            if (case.test_description and 
                case.acceptance_criteria and 
                case.source_references):
                validated.append(case)
            else:
                logger.warning(f"Skipping incomplete test case: {case.serial_number}")
        
        # Filter by requested categories if specified
        if request.categories:
            validated = [case for case in validated if case.category in request.categories]
        
        if request.sub_categories:
            validated = [case for case in validated if case.sub_category in request.sub_categories]
        
        return validated[:request.max_test_cases]
    
    def _map_to_valid_category(self, category: str) -> str:
        """Map invalid categories to valid ones."""
        category_lower = category.lower()
        
        if 'rf' in category_lower or 'radio' in category_lower or 'frequency' in category_lower:
            return "RF Conformance"
        elif 'rrm' in category_lower or 'resource' in category_lower or 'mobility' in category_lower:
            return "RRM Tests"
        elif 'protocol' in category_lower or 'conformance' in category_lower:
            return "Protocol Tests"
        elif 'sim' in category_lower or 'usim' in category_lower or 'card' in category_lower:
            return "SIM/USIM Functionality"
        else:
            return "RF Conformance"  # Default fallback
    
    def _map_to_valid_sub_category(self, sub_category: str, category: str) -> str:
        """Map invalid sub-categories to valid ones based on category."""
        sub_category_lower = sub_category.lower()
        
        if category == "RF Conformance":
            if 'power' in sub_category_lower or 'transmit' in sub_category_lower:
                return "Transmit Power"
            elif 'spectrum' in sub_category_lower or 'emission' in sub_category_lower:
                return "Spectrum Emission"
            elif 'receiver' in sub_category_lower or 'sensitivity' in sub_category_lower:
                return "Receiver Sensitivity"
            elif 'adjacent' in sub_category_lower or 'channel' in sub_category_lower:
                return "Adjacent Channel"
            else:
                return "Transmit Power"
        
        elif category == "RRM Tests":
            if 'handover' in sub_category_lower:
                return "Handover"
            elif 'power' in sub_category_lower:
                return "Power Control"
            elif 'admission' in sub_category_lower:
                return "Admission Control"
            elif 'load' in sub_category_lower or 'balancing' in sub_category_lower:
                return "Load Balancing"
            else:
                return "Handover"
        
        elif category == "Protocol Tests":
            if 'attach' in sub_category_lower or 'detach' in sub_category_lower:
                return "Attach/Detach"
            elif 'paging' in sub_category_lower:
                return "Paging"
            elif 'auth' in sub_category_lower:
                return "Authentication"
            elif 'mobility' in sub_category_lower:
                return "Mobility"
            else:
                return "Attach/Detach"
        
        elif category == "SIM/USIM Functionality":
            if 'card' in sub_category_lower or 'detection' in sub_category_lower:
                return "Card Detection"
            elif 'pin' in sub_category_lower:
                return "PIN Verification"
            elif 'file' in sub_category_lower or 'access' in sub_category_lower:
                return "File Access"
            elif 'security' in sub_category_lower:
                return "Security Features"
            else:
                return "Card Detection"
        
        return "Transmit Power"  # Default fallback
    
    def _extract_web_sources(self, web_context: Dict[str, Any]) -> List['WebSearchSource']:
        """Extract and format web search sources."""
        from models import WebSearchSource
        
        sources = []
        raw_results = web_context.get('raw_results', [])
        
        for result in raw_results:
            try:
                source = WebSearchSource(
                    title=result.get('title', ''),
                    url=result.get('url', ''),
                    snippet=result.get('snippet', ''),
                    source_type=result.get('source_type', 'web'),
                    search_term=result.get('search_term', ''),
                    relevance_score=result.get('relevance_score', 0.5),
                    relevance_rank=result.get('relevance_rank', 1)
                )
                sources.append(source)
            except Exception as e:
                logger.warning(f"Error creating web source: {e}")
                continue
        
        # Sort by relevance score (highest first)
        sources.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return sources[:10]  # Return top 10 most relevant sources
    
    def _generate_with_retry(self, request: GenerationRequest, gpp_context: Dict, web_context: Dict, max_retries: int = 3) -> List[TestCase]:
        """Generate test cases with retry logic to ensure we get the requested number."""
        for attempt in range(max_retries):
            try:
                test_cases = self._generate_with_llm(request, gpp_context, web_context)
                
                # If we have enough test cases, return them
                if len(test_cases) >= request.max_test_cases:
                    logger.info(f"Generated {len(test_cases)} test cases on attempt {attempt + 1}")
                    return test_cases[:request.max_test_cases]
                
                # If we have some test cases but not enough, try to generate more
                if len(test_cases) > 0:
                    remaining_needed = request.max_test_cases - len(test_cases)
                    logger.warning(f"Only generated {len(test_cases)} test cases, need {remaining_needed} more. Attempt {attempt + 1}/{max_retries}")
                    
                    # Create a new request for the remaining test cases
                    remaining_request = GenerationRequest(
                        equipment_spec=request.equipment_spec,
                        user_prompt=f"Generate {remaining_needed} additional test cases. {request.user_prompt}",
                        categories=request.categories,
                        sub_categories=request.sub_categories,
                        max_test_cases=remaining_needed
                    )
                    
                    additional_cases = self._generate_with_llm(remaining_request, gpp_context, web_context)
                    test_cases.extend(additional_cases)
                    
                    if len(test_cases) >= request.max_test_cases:
                        logger.info(f"Generated total {len(test_cases)} test cases after retry")
                        return test_cases[:request.max_test_cases]
                
                # If we still don't have enough, try again with a more specific prompt
                if attempt < max_retries - 1:
                    logger.warning(f"Attempt {attempt + 1} failed to generate enough test cases. Retrying with enhanced prompt...")
                    continue
                    
            except Exception as e:
                logger.error(f"Error in attempt {attempt + 1}: {e}")
                if attempt == max_retries - 1:
                    raise
        
        # If we still don't have enough after all retries, return what we have
        logger.warning(f"Could only generate {len(test_cases)} test cases after {max_retries} attempts")
        return test_cases
