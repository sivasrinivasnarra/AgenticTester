#!/usr/bin/env python3
"""Quick 3GPP document ingestion script."""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def main():
    """Quick ingestion with command line credentials."""
    if len(sys.argv) < 3:
        print("Usage: python quick_ingest.py <username> <password> [max_docs]")
        print("Example: python quick_ingest.py myuser mypass 5")
        return 1
    
    username = sys.argv[1]
    password = sys.argv[2]
    max_docs = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    
    print(f"🔐 Using 3GPP credentials: {username}")
    print(f"📥 Downloading up to {max_docs} documents...")
    
    try:
        from data_ingestion.gpp_downloader import GPPDocumentDownloader
        from data_ingestion.document_processor import DocumentProcessor
        from vector_store.faiss_store import FAISSVectorStore
        from loguru import logger
        
        # Configure logger
        logger.add("logs/ingestion.log", rotation="10 MB", level="INFO")
        
        # Initialize components
        downloader = GPPDocumentDownloader(username=username, password=password)
        processor = DocumentProcessor()
        vector_store = FAISSVectorStore()
        
        # Download documents
        print("📥 Downloading 3GPP documents...")
        pdf_files = downloader.setup_initial_documents("17", max_docs)
        
        if not pdf_files:
            print("❌ No documents downloaded. Check your credentials and network connection.")
            return 1
        
        print(f"✅ Downloaded {len(pdf_files)} documents")
        
        # Process documents
        print("🔄 Processing documents...")
        total_chunks = 0
        for pdf_file in pdf_files:
            try:
                print(f"Processing: {pdf_file.name}")
                chunks = processor.process_document(pdf_file)
                
                if chunks:
                    chunk_ids = vector_store.add_chunks(chunks)
                    total_chunks += len(chunk_ids)
                    print(f"  ✅ Added {len(chunk_ids)} chunks")
                else:
                    print(f"  ⚠️  No chunks created")
                    
            except Exception as e:
                print(f"  ❌ Error processing {pdf_file.name}: {e}")
                continue
        
        # Print final statistics
        stats = vector_store.get_stats()
        print(f"\n🎉 Ingestion complete!")
        print(f"📊 Total chunks in vector store: {stats['total_chunks']}")
        print(f"📈 Chunks added in this run: {total_chunks}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
