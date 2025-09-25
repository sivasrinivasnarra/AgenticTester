"""Web search functionality for additional context retrieval."""

from typing import List, Dict, Any, Optional
from duckduckgo_search import DDGS
from loguru import logger
import re


class WebSearchAgent:
    """Agent for performing web searches to gather additional context."""
    
    def __init__(self, max_results: int = 5):
        self.max_results = max_results
        self.ddgs = DDGS()
    
    def search_3gpp_updates(self, query: str) -> List[Dict[str, Any]]:
        """Search for 3GPP-related updates and clarifications."""
        search_terms = [
            f"3GPP {query}",
            f"3GPP TS {query}",
            f"3GPP specification {query}",
            f"3GPP conformance {query}"
        ]
        
        results = []
        for term in search_terms:
            try:
                search_results = self.ddgs.text(term, max_results=self.max_results)
                for i, result in enumerate(search_results):
                    if self._is_relevant_3gpp_content(result):
                        results.append({
                            'title': result.get('title', ''),
                            'url': result.get('href', ''),
                            'snippet': result.get('body', ''),
                            'source_type': '3gpp',
                            'search_term': term,
                            'relevance_score': 1.0 - (i * 0.1),  # Higher score for earlier results
                            'relevance_rank': i + 1
                        })
            except Exception as e:
                logger.warning(f"Web search failed for term '{term}': {e}")
        
        return results[:self.max_results]
    
    def search_vendor_implementations(self, equipment_type: str, feature: str) -> List[Dict[str, Any]]:
        """Search for vendor-specific implementations and test cases."""
        search_terms = [
            f"{equipment_type} {feature} test case",
            f"{equipment_type} {feature} conformance",
            f"{equipment_type} {feature} validation",
            f"5G {equipment_type} {feature} testing"
        ]
        
        results = []
        for term in search_terms:
            try:
                search_results = self.ddgs.text(term, max_results=self.max_results)
                for i, result in enumerate(search_results):
                    if self._is_relevant_vendor_content(result):
                        results.append({
                            'title': result.get('title', ''),
                            'url': result.get('href', ''),
                            'snippet': result.get('body', ''),
                            'source_type': 'vendor',
                            'search_term': term,
                            'relevance_score': 1.0 - (i * 0.1),
                            'relevance_rank': i + 1
                        })
            except Exception as e:
                logger.warning(f"Vendor search failed for term '{term}': {e}")
        
        return results[:self.max_results]
    
    def search_regulatory_updates(self, region: str = "global") -> List[Dict[str, Any]]:
        """Search for regulatory updates and compliance requirements."""
        search_terms = [
            f"5G regulatory requirements {region}",
            f"5G compliance testing {region}",
            f"telecom equipment certification {region}",
            f"5G spectrum allocation {region}"
        ]
        
        results = []
        for term in search_terms:
            try:
                search_results = self.ddgs.text(term, max_results=self.max_results)
                for result in search_results:
                    if self._is_relevant_regulatory_content(result):
                        results.append({
                            'title': result.get('title', ''),
                            'url': result.get('href', ''),
                            'snippet': result.get('body', ''),
                            'source': 'regulatory_search',
                            'search_term': term
                        })
            except Exception as e:
                logger.warning(f"Regulatory search failed for term '{term}': {e}")
        
        return results[:self.max_results]
    
    def search_technical_clarifications(self, technical_term: str) -> List[Dict[str, Any]]:
        """Search for technical clarifications and interpretations."""
        search_terms = [
            f"3GPP {technical_term} clarification",
            f"3GPP {technical_term} interpretation",
            f"3GPP {technical_term} FAQ",
            f"3GPP {technical_term} guidance"
        ]
        
        results = []
        for term in search_terms:
            try:
                search_results = self.ddgs.text(term, max_results=self.max_results)
                for result in search_results:
                    if self._is_relevant_technical_content(result):
                        results.append({
                            'title': result.get('title', ''),
                            'url': result.get('href', ''),
                            'snippet': result.get('body', ''),
                            'source': 'technical_search',
                            'search_term': term
                        })
            except Exception as e:
                logger.warning(f"Technical search failed for term '{term}': {e}")
        
        return results[:self.max_results]
    
    def _is_relevant_3gpp_content(self, result: Dict[str, Any]) -> bool:
        """Check if search result is relevant 3GPP content."""
        title = result.get('title', '').lower()
        snippet = result.get('body', '').lower()
        
        # Check for 3GPP indicators
        gpp_indicators = ['3gpp', '3gpp.org', 'specification', 'ts ', 'tr ', 'conformance']
        return any(indicator in title or indicator in snippet for indicator in gpp_indicators)
    
    def _is_relevant_vendor_content(self, result: Dict[str, Any]) -> bool:
        """Check if search result is relevant vendor content."""
        title = result.get('title', '').lower()
        snippet = result.get('body', '').lower()
        
        # Check for vendor and testing indicators
        vendor_indicators = ['test', 'conformance', 'validation', 'certification', 'equipment']
        return any(indicator in title or indicator in snippet for indicator in vendor_indicators)
    
    def _is_relevant_regulatory_content(self, result: Dict[str, Any]) -> bool:
        """Check if search result is relevant regulatory content."""
        title = result.get('title', '').lower()
        snippet = result.get('body', '').lower()
        
        # Check for regulatory indicators
        regulatory_indicators = ['regulatory', 'compliance', 'certification', 'fcc', 'ce', 'itu']
        return any(indicator in title or indicator in snippet for indicator in regulatory_indicators)
    
    def _is_relevant_technical_content(self, result: Dict[str, Any]) -> bool:
        """Check if search result is relevant technical content."""
        title = result.get('title', '').lower()
        snippet = result.get('body', '').lower()
        
        # Check for technical indicators
        technical_indicators = ['technical', 'specification', 'standard', 'protocol', 'implementation']
        return any(indicator in title or indicator in snippet for indicator in technical_indicators)
    
    def format_search_results(self, results: List[Dict[str, Any]]) -> str:
        """Format search results for inclusion in LLM prompts."""
        if not results:
            return "No additional web search results found."
        
        formatted = "Additional context from web search:\n\n"
        
        for i, result in enumerate(results, 1):
            formatted += f"{i}. {result['title']}\n"
            formatted += f"   URL: {result['url']}\n"
            formatted += f"   Content: {result['snippet'][:200]}...\n"
            formatted += f"   Source: {result.get('source_type', 'web')}\n\n"
        
        return formatted
    
    def search_comprehensive(self, query: str, equipment_type: str = None) -> str:
        """Perform comprehensive search combining multiple search types."""
        all_results = []
        
        # 3GPP updates
        gpp_results = self.search_3gpp_updates(query)
        all_results.extend(gpp_results)
        
        # Vendor implementations (if equipment type specified)
        if equipment_type:
            vendor_results = self.search_vendor_implementations(equipment_type, query)
            all_results.extend(vendor_results)
        
        # Technical clarifications
        tech_results = self.search_technical_clarifications(query)
        all_results.extend(tech_results)
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_results = []
        for result in all_results:
            if result['url'] not in seen_urls:
                seen_urls.add(result['url'])
                unique_results.append(result)
        
        return self.format_search_results(unique_results[:self.max_results])
