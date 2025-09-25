#!/usr/bin/env python3
"""Simple test script to verify the project setup."""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all modules can be imported."""
    print("🧪 Testing module imports...")
    
    try:
        from config import settings
        print("✅ Configuration module imported successfully")
    except Exception as e:
        print(f"❌ Configuration import failed: {e}")
        return False
    
    try:
        from models import TestCase, TestCategory
        print("✅ Models module imported successfully")
    except Exception as e:
        print(f"❌ Models import failed: {e}")
        return False
    
    try:
        from data_ingestion.document_processor import DocumentProcessor
        print("✅ Document processor imported successfully")
    except Exception as e:
        print(f"❌ Document processor import failed: {e}")
        return False
    
    try:
        from vector_store.faiss_store import FAISSVectorStore
        print("✅ Vector store imported successfully")
    except Exception as e:
        print(f"❌ Vector store import failed: {e}")
        return False
    
    try:
        from agents.llm_provider import LLMFactory
        print("✅ LLM provider imported successfully")
    except Exception as e:
        print(f"❌ LLM provider import failed: {e}")
        return False
    
    return True

def test_configuration():
    """Test configuration loading."""
    print("\n🔧 Testing configuration...")
    
    try:
        from config import settings
        
        print(f"✅ Vector DB path: {settings.vector_db_path}")
        print(f"✅ Embedding model: {settings.embedding_model}")
        print(f"✅ App host: {settings.app_host}")
        print(f"✅ App port: {settings.app_port}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_directory_structure():
    """Test that required directories exist or can be created."""
    print("\n📁 Testing directory structure...")
    
    required_dirs = [
        "data",
        "data/vector_db",
        "data/3gpp_docs", 
        "logs",
        "temp",
        "static"
    ]
    
    for dir_path in required_dirs:
        path = Path(dir_path)
        try:
            path.mkdir(parents=True, exist_ok=True)
            print(f"✅ Directory {dir_path} ready")
        except Exception as e:
            print(f"❌ Failed to create directory {dir_path}: {e}")
            return False
    
    return True

def main():
    """Run all tests."""
    print("🚀 Testing Telecom Test Case Generator Setup")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_configuration),
        ("Directory Structure", test_directory_structure)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name} test...")
        if test_func():
            passed += 1
            print(f"✅ {test_name} test passed")
        else:
            print(f"❌ {test_name} test failed")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The project is ready to use.")
        print("\n📋 Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure API keys in .env file")
        print("3. Run data ingestion: python scripts/ingest_3gpp_docs.py")
        print("4. Start the application: python -m src.main")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
