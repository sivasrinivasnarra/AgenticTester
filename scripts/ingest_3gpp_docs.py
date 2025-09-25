#!/usr/bin/env python3
"""Script to ingest 3GPP documents into the vector store."""

import sys
import argparse
from pathlib import Path
from loguru import logger

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from data_ingestion.gpp_downloader import GPPDocumentDownloader
from data_ingestion.document_processor import DocumentProcessor
from vector_store.faiss_store import FAISSVectorStore
from config import settings


def main():
    """Main function to ingest 3GPP documents."""
    parser = argparse.ArgumentParser(description="Ingest 3GPP documents into vector store")
    parser.add_argument("--release", default="17", help="3GPP release version (default: 17)")
    parser.add_argument("--max-docs", type=int, default=5, help="Maximum documents to download (default: 5)")
    parser.add_argument("--skip-download", action="store_true", help="Skip downloading, only process existing files")
    parser.add_argument("--docs-path", help="Path to 3GPP documents directory")
    parser.add_argument("--username", help="3GPP username for authentication")
    parser.add_argument("--password", help="3GPP password for authentication")
    
    args = parser.parse_args()
    
    # Configure logger
    logger.add("logs/ingestion.log", rotation="10 MB", level="INFO")
    
    try:
        # Initialize components
        downloader = GPPDocumentDownloader(username=args.username, password=args.password)
        processor = DocumentProcessor()
        vector_store = FAISSVectorStore()
        
        # Set custom docs path if provided
        if args.docs_path:
            downloader.docs_path = Path(args.docs_path)
        
        pdf_files = []
        
        if not args.skip_download:
            logger.info(f"Downloading 3GPP documents for Release {args.release}")
            pdf_files = downloader.setup_initial_documents(args.release)
        else:
            logger.info("Skipping download, processing existing files")
            # Find existing PDF files
            pdf_files = list(Path(settings.gpp_docs_path).rglob("*.pdf"))
        
        if not pdf_files:
            logger.error("No PDF files found to process")
            return 1
        
        logger.info(f"Processing {len(pdf_files)} PDF files")
        
        # Process documents and add to vector store
        total_chunks = 0
        for pdf_file in pdf_files:
            try:
                logger.info(f"Processing: {pdf_file}")
                chunks = processor.process_document(pdf_file)
                
                if chunks:
                    chunk_ids = vector_store.add_chunks(chunks)
                    total_chunks += len(chunk_ids)
                    logger.info(f"Added {len(chunk_ids)} chunks from {pdf_file.name}")
                else:
                    logger.warning(f"No chunks created from {pdf_file.name}")
                    
            except Exception as e:
                logger.error(f"Error processing {pdf_file}: {e}")
                continue
        
        # Print final statistics
        stats = vector_store.get_stats()
        logger.info(f"Ingestion complete!")
        logger.info(f"Total chunks in vector store: {stats['total_chunks']}")
        logger.info(f"Chunks added in this run: {total_chunks}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Fatal error during ingestion: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
