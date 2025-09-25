#!/usr/bin/env python3
"""Debug script to test vector store loading."""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_vector_store():
    """Test vector store initialization and loading."""
    print("🔍 Testing Vector Store Initialization")
    print("=" * 50)
    
    try:
        from vector_store.faiss_store import FAISSVectorStore
        from config import settings
        
        print(f"Vector DB path: {settings.vector_db_path}")
        print(f"Path exists: {Path(settings.vector_db_path).exists()}")
        
        # Check if index files exist
        index_path = Path(settings.vector_db_path) / "faiss_index.bin"
        metadata_path = Path(settings.vector_db_path) / "chunk_metadata.pkl"
        
        print(f"Index file exists: {index_path.exists()}")
        print(f"Metadata file exists: {metadata_path.exists()}")
        
        # Initialize vector store
        print("\n📥 Initializing vector store...")
        store = FAISSVectorStore()
        
        # Get stats
        stats = store.get_stats()
        print(f"\n📊 Vector Store Stats:")
        print(f"  Total chunks: {stats['total_chunks']}")
        print(f"  Embedding dimension: {stats['embedding_dimension']}")
        print(f"  Embedding model: {stats['embedding_model']}")
        print(f"  Index type: {stats['index_type']}")
        
        # Test search
        print(f"\n🔍 Testing search...")
        results = store.search("transmit power", top_k=3)
        print(f"  Search results: {len(results)}")
        for i, result in enumerate(results):
            print(f"    {i+1}. Score: {result.score:.3f}, Text: {result.text[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_vector_store()
    exit(0 if success else 1)
