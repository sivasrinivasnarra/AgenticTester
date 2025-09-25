#!/usr/bin/env python3
"""Debug script to test web sources functionality."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

from agents.web_search import WebSearchAgent
from models import WebSearchSource

def test_web_search():
    """Test web search functionality."""
    print("🔍 Testing Web Search Agent")
    print("=" * 50)
    
    try:
        # Initialize web search agent
        web_agent = WebSearchAgent(max_results=3)
        
        # Test 3GPP search
        print("Testing 3GPP search...")
        gpp_results = web_agent.search_3gpp_updates("5G base station RF conformance")
        print(f"Found {len(gpp_results)} 3GPP results")
        
        for i, result in enumerate(gpp_results[:2]):
            print(f"  {i+1}. {result.get('title', 'No title')}")
            print(f"     URL: {result.get('url', 'No URL')}")
            print(f"     Type: {result.get('source_type', 'No type')}")
            print(f"     Score: {result.get('relevance_score', 'No score')}")
            print()
        
        # Test vendor search
        print("Testing vendor search...")
        vendor_results = web_agent.search_vendor_implementations("base station", "RF")
        print(f"Found {len(vendor_results)} vendor results")
        
        for i, result in enumerate(vendor_results[:2]):
            print(f"  {i+1}. {result.get('title', 'No title')}")
            print(f"     URL: {result.get('url', 'No URL')}")
            print(f"     Type: {result.get('source_type', 'No type')}")
            print(f"     Score: {result.get('relevance_score', 'No score')}")
            print()
        
        # Test WebSearchSource creation
        print("Testing WebSearchSource creation...")
        all_results = gpp_results + vendor_results
        
        sources = []
        for result in all_results[:3]:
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
                print(f"  ✅ Created source: {source.title[:50]}...")
            except Exception as e:
                print(f"  ❌ Error creating source: {e}")
        
        print(f"\n🎉 Successfully created {len(sources)} web sources!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    if test_web_search():
        print("\n✅ Web sources test completed successfully!")
    else:
        print("\n❌ Web sources test failed.")
