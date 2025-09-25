"""FAISS-based vector store for document embeddings."""

import pickle
import numpy as np
import faiss
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from sentence_transformers import SentenceTransformer
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from models import DocumentChunk, SearchResult
from config import settings


class FAISSVectorStore:
    """FAISS-based vector store for document embeddings and similarity search."""
    
    def __init__(self, embedding_model: str = None):
        self.embedding_model_name = embedding_model or settings.embedding_model
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        self.dimension = self.embedding_model.get_sentence_embedding_dimension()
        
        # FAISS index
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        self.chunk_metadata: Dict[int, DocumentChunk] = {}
        self.next_id = 0
        
        # Storage paths
        self.store_path = Path(settings.vector_db_path)
        self.store_path.mkdir(parents=True, exist_ok=True)
        self.index_path = self.store_path / "faiss_index.bin"
        self.metadata_path = self.store_path / "chunk_metadata.pkl"
        
        # Load existing index if available
        self._load_index()
    
    def _load_index(self):
        """Load existing FAISS index and metadata."""
        if self.index_path.exists() and self.metadata_path.exists():
            try:
                # Load FAISS index
                self.index = faiss.read_index(str(self.index_path))
                
                # Load metadata
                with open(self.metadata_path, 'rb') as f:
                    self.chunk_metadata = pickle.load(f)
                
                # Set next_id
                if self.chunk_metadata:
                    self.next_id = max(self.chunk_metadata.keys()) + 1
                
                logger.info(f"Loaded FAISS index with {len(self.chunk_metadata)} chunks")
                
            except Exception as e:
                logger.error(f"Error loading existing index: {e}")
                self._initialize_empty_index()
        else:
            self._initialize_empty_index()
    
    def _initialize_empty_index(self):
        """Initialize empty FAISS index."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.chunk_metadata = {}
        self.next_id = 0
        logger.info("Initialized empty FAISS index")
    
    def _save_index(self):
        """Save FAISS index and metadata to disk."""
        try:
            # Save FAISS index
            faiss.write_index(self.index, str(self.index_path))
            
            # Save metadata
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.chunk_metadata, f)
            
            logger.info(f"Saved FAISS index with {len(self.chunk_metadata)} chunks")
            
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text."""
        try:
            embedding = self.embedding_model.encode(text, convert_to_numpy=True)
            # Normalize for cosine similarity
            embedding = embedding / np.linalg.norm(embedding)
            return embedding.astype('float32')
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return np.zeros(self.dimension, dtype='float32')
    
    def add_chunks(self, chunks: List[DocumentChunk]) -> List[str]:
        """Add document chunks to the vector store."""
        if not chunks:
            return []
        
        logger.info(f"Adding {len(chunks)} chunks to vector store")
        
        # Generate embeddings
        texts = [chunk.content for chunk in chunks]
        embeddings = self.embedding_model.encode(texts, convert_to_numpy=True)
        
        # Normalize embeddings for cosine similarity
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        embeddings = embeddings.astype('float32')
        
        # Add to FAISS index
        chunk_ids = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = str(self.next_id)
            
            # Store in FAISS index
            self.index.add(embedding.reshape(1, -1))
            
            # Store metadata
            chunk.embedding = embedding.tolist()
            self.chunk_metadata[self.next_id] = chunk
            
            chunk_ids.append(chunk_id)
            self.next_id += 1
        
        # Save index
        self._save_index()
        
        logger.info(f"Added {len(chunks)} chunks to vector store")
        return chunk_ids
    
    def search(self, query: str, top_k: int = 10, similarity_threshold: float = 0.7) -> List[SearchResult]:
        """Search for similar chunks using vector similarity."""
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)
            
            # Search FAISS index
            scores, indices = self.index.search(query_embedding.reshape(1, -1), top_k)
            
            # Filter by similarity threshold and create results
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx == -1:  # FAISS returns -1 for empty slots
                    continue
                
                if score >= similarity_threshold:
                    chunk = self.chunk_metadata[idx]
                    result = SearchResult(
                        chunk=chunk,
                        similarity_score=float(score),
                        relevance_rank=len(results) + 1
                    )
                    results.append(result)
            
            logger.info(f"Found {len(results)} relevant chunks for query")
            return results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []
    
    def search_by_category(self, query: str, category: str, top_k: int = 5) -> List[SearchResult]:
        """Search for chunks within a specific category."""
        try:
            # Get all results
            all_results = self.search(query, top_k=100)
            
            # Filter by category
            filtered_results = []
            for result in all_results:
                chunk_metadata = result.chunk.metadata
                if (chunk_metadata.get('category') == category or 
                    category.lower() in result.chunk.content.lower()):
                    filtered_results.append(result)
                    if len(filtered_results) >= top_k:
                        break
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error searching by category: {e}")
            return []
    
    def get_chunk_by_id(self, chunk_id: str) -> Optional[DocumentChunk]:
        """Retrieve a specific chunk by ID."""
        try:
            idx = int(chunk_id)
            return self.chunk_metadata.get(idx)
        except (ValueError, KeyError):
            return None
    
    def get_document_chunks(self, document_id: str) -> List[DocumentChunk]:
        """Get all chunks for a specific document."""
        chunks = []
        for chunk in self.chunk_metadata.values():
            if chunk.document_id == document_id:
                chunks.append(chunk)
        return chunks
    
    def delete_document(self, document_id: str) -> bool:
        """Delete all chunks for a specific document."""
        try:
            # Find chunks to delete
            chunks_to_delete = []
            for idx, chunk in self.chunk_metadata.items():
                if chunk.document_id == document_id:
                    chunks_to_delete.append(idx)
            
            if not chunks_to_delete:
                logger.warning(f"No chunks found for document {document_id}")
                return False
            
            # Remove from metadata
            for idx in chunks_to_delete:
                del self.chunk_metadata[idx]
            
            # Rebuild index (FAISS doesn't support deletion)
            self._rebuild_index()
            
            logger.info(f"Deleted {len(chunks_to_delete)} chunks for document {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document {document_id}: {e}")
            return False
    
    def _rebuild_index(self):
        """Rebuild FAISS index from current metadata."""
        try:
            if not self.chunk_metadata:
                self._initialize_empty_index()
                return
            
            # Create new index
            self.index = faiss.IndexFlatIP(self.dimension)
            
            # Add all embeddings back
            embeddings = []
            new_metadata = {}
            new_id = 0
            
            for old_id, chunk in self.chunk_metadata.items():
                if chunk.embedding:
                    embedding = np.array(chunk.embedding, dtype='float32')
                    embeddings.append(embedding)
                    new_metadata[new_id] = chunk
                    new_id += 1
            
            if embeddings:
                embeddings_array = np.vstack(embeddings)
                self.index.add(embeddings_array)
            
            self.chunk_metadata = new_metadata
            self.next_id = new_id
            
            # Save rebuilt index
            self._save_index()
            
            logger.info(f"Rebuilt index with {len(self.chunk_metadata)} chunks")
            
        except Exception as e:
            logger.error(f"Error rebuilding index: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics."""
        return {
            "total_chunks": len(self.chunk_metadata),
            "embedding_dimension": self.dimension,
            "embedding_model": self.embedding_model_name,
            "index_type": "FAISS IndexFlatIP",
            "store_path": str(self.store_path)
        }
