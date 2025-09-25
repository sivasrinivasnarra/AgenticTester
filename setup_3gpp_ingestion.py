#!/usr/bin/env python3
"""Setup script for 3GPP document ingestion with authentication."""

import os
if not os.getenv("OPENAI_API_KEY"): raise RuntimeError("OPENAI_API_KEY is not set")
import sys
from pathlib import Path

def setup_credentials():
    """Setup 3GPP credentials interactively."""
    print("🔐 3GPP Document Download Setup")
    print("=" * 50)
    print("To download 3GPP documents, you need to provide your 3GPP registration credentials.")
    print("If you don't have an account, register at: https://www.3gpp.org/")
    print()
    
    username = input("Enter your 3GPP username: ").strip()
    password = input("Enter your 3GPP password: ").strip()
    
    if not username or not password:
        print("❌ Username and password are required!")
        return False
    
    # Create .env file
    env_content = f"""# LLM API Keys
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY=your_google_api_key_here

# Vector Database Configuration
VECTOR_DB_PATH=./data/vector_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Application Configuration
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=True

# Database Configuration
DATABASE_URL=sqlite:///./data/test_cases.db

# Security
SECRET_KEY=your_secret_key_here
MAX_FILE_SIZE=50MB

# 3GPP Documents
GPP_DOCS_PATH=./data/3gpp_docs

# 3GPP Authentication
GPP_USERNAME={username}
GPP_PASSWORD={password}
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Credentials saved to .env file")
    return True

def run_ingestion():
    """Run the 3GPP document ingestion."""
    print("\n📥 Starting 3GPP Document Ingestion")
    print("=" * 50)
    
    # Import and run the ingestion script
    sys.path.append(str(Path(__file__).parent / "src"))
    
    try:
        from scripts.ingest_3gpp_docs import main as ingest_main
        import argparse
        
        # Parse arguments for ingestion
        args = argparse.Namespace(
            release="17",
            max_docs=5,
            skip_download=False,
            docs_path=None,
            username=os.getenv('GPP_USERNAME'),
            password=os.getenv('GPP_PASSWORD')
        )
        
        # Run ingestion
        result = ingest_main()
        return result == 0
        
    except Exception as e:
        print(f"❌ Error during ingestion: {e}")
        return False

def main():
    """Main setup function."""
    print("🚀 Telecom Test Case Generator - 3GPP Setup")
    print("=" * 60)
    
    # Check if .env exists
    if not Path('.env').exists():
        print("📝 Setting up environment configuration...")
        if not setup_credentials():
            return 1
    else:
        print("✅ Environment configuration found")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check if credentials are available
    if not os.getenv('GPP_USERNAME') or not os.getenv('GPP_PASSWORD'):
        print("❌ 3GPP credentials not found in .env file")
        print("Please run this script again to set up credentials")
        return 1
    
    print(f"✅ Using 3GPP account: {os.getenv('GPP_USERNAME')}")
    
    # Ask user if they want to proceed with download
    proceed = input("\nDo you want to download 3GPP documents now? (y/n): ").strip().lower()
    if proceed != 'y':
        print("⏭️  Skipping download. You can run ingestion later with:")
        print("   python scripts/ingest_3gpp_docs.py --username YOUR_USERNAME --password YOUR_PASSWORD")
        return 0
    
    # Run ingestion
    if run_ingestion():
        print("\n✅ 3GPP document ingestion completed successfully!")
        print("You can now start the application and generate test cases.")
        return 0
    else:
        print("\n❌ 3GPP document ingestion failed!")
        return 1

if __name__ == "__main__":
    exit(main())
