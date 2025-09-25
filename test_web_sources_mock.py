#!/usr/bin/env python3
"""Test web sources with mock data."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

from models import WebSearchSource, GenerationResponse, TestCase, TestCategory, TestSubCategory
from datetime import datetime

def test_web_sources_display():
    """Test web sources display with mock data."""
    print("🔍 Testing Web Sources Display")
    print("=" * 50)
    
    # Create mock web sources
    mock_sources = [
        WebSearchSource(
            title="3GPP TS 38.104 - Base Station Radio Transmission and Reception",
            url="https://www.3gpp.org/ftp/Specs/archive/38_series/38.104/",
            snippet="This specification defines the radio transmission and reception requirements for 5G base stations, including RF conformance testing procedures.",
            source_type="3gpp",
            search_term="3GPP 5G base station RF conformance",
            relevance_score=0.95,
            relevance_rank=1
        ),
        WebSearchSource(
            title="5G Base Station RF Conformance Testing - Ericsson",
            url="https://www.ericsson.com/en/5g/5g-base-stations",
            snippet="Ericsson's 5G base station RF conformance testing procedures and validation methods for commercial deployments.",
            source_type="vendor",
            search_term="5G base station RF conformance testing",
            relevance_score=0.88,
            relevance_rank=2
        ),
        WebSearchSource(
            title="3GPP TS 38.141-1 - Base Station Conformance Testing",
            url="https://www.3gpp.org/ftp/Specs/archive/38_series/38.141-1/",
            snippet="Conformance testing procedures for 5G base stations including conducted and radiated testing requirements.",
            source_type="3gpp",
            search_term="3GPP base station conformance testing",
            relevance_score=0.92,
            relevance_rank=3
        )
    ]
    
    # Create mock test cases
    mock_test_cases = [
        TestCase(
            serial_number="TC-RF-001",
            category=TestCategory.RF_CONFORMANCE,
            sub_category=TestSubCategory.TRANSMIT_POWER,
            test_description="Verify base station transmit power accuracy within specified limits",
            acceptance_criteria="Transmit power shall be within ±0.5 dB of the specified value",
            source_references=["3GPP TS 38.104 clause 6.2.1"],
            equipment_parameters={"frequency_band": "n78", "power_class": "3"}
        )
    ]
    
    # Create mock response
    response = GenerationResponse(
        request_id="test-123",
        test_cases=mock_test_cases,
        generation_metadata={
            "gpp_chunks_retrieved": 5,
            "web_results_found": 3,
            "llm_provider": "openai",
            "generation_time": "2.5s"
        },
        web_sources=mock_sources
    )
    
    # Display the response
    print(f"✅ Generated {len(response.test_cases)} test cases")
    print(f"🔍 Found {len(response.web_sources)} web sources")
    print()
    
    print("📋 Test Cases:")
    for i, test_case in enumerate(response.test_cases, 1):
        print(f"  {i}. {test_case.serial_number}: {test_case.category} - {test_case.sub_category}")
        print(f"     Description: {test_case.test_description}")
        print(f"     Criteria: {test_case.acceptance_criteria}")
        print()
    
    print("🌐 Web Sources:")
    for i, source in enumerate(response.web_sources, 1):
        source_type_icon = get_source_type_icon(source.source_type)
        print(f"  {i}. {source_type_icon} {source.source_type.upper()}")
        print(f"     Title: {source.title}")
        print(f"     URL: {source.url}")
        print(f"     Snippet: {source.snippet}")
        print(f"     Relevance: {source.relevance_score:.0%} (Rank #{source.relevance_rank})")
        print(f"     Found via: \"{source.search_term}\"")
        print()
    
    return True

def get_source_type_icon(source_type):
    """Get icon for source type."""
    icons = {
        '3gpp': '📋',
        'vendor': '🏭',
        'industry': '🌐',
        'web': '🔍'
    }
    return icons.get(source_type, '🔍')

if __name__ == "__main__":
    if test_web_sources_display():
        print("🎉 Web sources display test completed successfully!")
    else:
        print("❌ Web sources display test failed.")
