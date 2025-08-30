"""Vector store module for semantic search using FAISS and SentenceTransformers."""

import logging
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import re
from collections import Counter
import math
import streamlit as st
from src.utils.config import Config

logger = logging.getLogger(__name__)

class VectorStore:
    """Handles vector storage and similarity search using FAISS."""
    
    def __init__(self, model_name: str = None):
        """Initialize vector store.
        
        Args:
            model_name: Name of the sentence transformer model
        """
        self.model_name = model_name or Config.get_model_config("embeddings")
        self.model = None
        self.index = None
        self.chunks = []
        self.dimension = Config.VECTOR_DIMENSION
        
        # Initialize model
        self._load_model()
    
    def _load_model(self):
        """Initialize simple TF-IDF based similarity search."""
        try:
            # Simple TF-IDF system - no models to load
            self.model = "simple_tfidf"  # Placeholder
            self.vocabulary = {}
            self.idf_scores = {}
            logger.info("Initialized simple TF-IDF based similarity search")
        except Exception as e:
            logger.error(f"Error initializing vector store: {str(e)}")
            st.error(f"Error initializing vector store: {str(e)}")
            raise
    
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create TF-IDF based embeddings for a list of texts.
        
        Args:
            texts: List of text strings
            
        Returns:
            Numpy array of TF-IDF vectors
        """
        try:
            if not texts:
                return np.array([])
            
            # Tokenize and build vocabulary
            tokenized_texts = [self._tokenize(text) for text in texts]
            self._build_vocabulary(tokenized_texts)
            
            # Create TF-IDF vectors
            embeddings = []
            for tokens in tokenized_texts:
                tfidf_vector = self._create_tfidf_vector(tokens)
                embeddings.append(tfidf_vector)
            
            return np.array(embeddings, dtype='float32')
            
        except Exception as e:
            logger.error(f"Error creating embeddings: {str(e)}")
            raise
    
    def create_index(self, chunks: List[Dict[str, Any]]) -> None:
        """Create simple TF-IDF index from text chunks.
        
        Args:
            chunks: List of text chunks with metadata
        """
        try:
            if not chunks:
                raise ValueError("No chunks provided")
            
            # Store chunks
            self.chunks = chunks
            
            # Extract text content
            texts = [chunk['content'] for chunk in chunks]
            
            # Create TF-IDF embeddings
            with st.spinner("Creating TF-IDF vectors..."):
                self.embeddings = self.create_embeddings(texts)
            
            # Store for similarity search
            self.index = True  # Simple flag to indicate index is ready
            
            logger.info(f"Created TF-IDF index with {len(chunks)} chunks")
            st.success(f"✅ Vector index created with {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Error creating index: {str(e)}")
            st.error(f"Error creating vector index: {str(e)}")
            raise
    
    def search(self, query: str, k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Search for similar chunks using the query.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of tuples (chunk, similarity_score)
        """
        try:
            if not self.index or not self.chunks:
                raise ValueError("Index not created or no chunks available")
            
            # Create query embedding
            query_embedding = self.create_embeddings([query])[0]
            
            # Calculate cosine similarity with all chunks
            similarities = []
            for i, chunk_embedding in enumerate(self.embeddings):
                similarity = self._cosine_similarity(query_embedding, chunk_embedding)
                similarities.append((i, similarity))
            
            # Sort by similarity and get top k
            similarities.sort(key=lambda x: x[1], reverse=True)
            top_k = similarities[:k]
            
            # Prepare results
            results = []
            for idx, score in top_k:
                if idx < len(self.chunks):
                    chunk = self.chunks[idx]
                    results.append((chunk, float(score)))
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            raise
    
    def get_relevant_context(self, query: str, max_chunks: int = 3, min_score: float = 0.1) -> str:
        """Get relevant context for a query.
        
        Args:
            query: Search query
            max_chunks: Maximum number of chunks to include
            min_score: Minimum similarity score threshold
            
        Returns:
            Combined context string
        """
        try:
            results = self.search(query, k=max_chunks)
            
            # Filter by minimum score and combine context
            relevant_chunks = []
            for chunk, score in results:
                if score >= min_score:
                    relevant_chunks.append(chunk['content'])
            
            if not relevant_chunks:
                return "No relevant context found."
            
            # Combine chunks with separators
            context = "\n\n--- Document Context ---\n\n".join(relevant_chunks)
            return context
            
        except Exception as e:
            logger.error(f"Error getting relevant context: {str(e)}")
            return "Error retrieving context."
    
    def save_index(self, save_path: Path) -> None:
        """Save the TF-IDF index and chunks to disk.
        
        Args:
            save_path: Directory path to save the index
        """
        try:
            save_path.mkdir(parents=True, exist_ok=True)
            
            # Save embeddings and metadata
            data_path = save_path / "tfidf_data.pkl"
            with open(data_path, 'wb') as f:
                pickle.dump({
                    'chunks': self.chunks,
                    'embeddings': self.embeddings,
                    'vocabulary': self.vocabulary,
                    'idf_scores': self.idf_scores,
                    'model_name': self.model_name
                }, f)
            
            logger.info(f"Saved vector store to {save_path}")
            
        except Exception as e:
            logger.error(f"Error saving index: {str(e)}")
            raise
    
    def load_index(self, load_path: Path) -> bool:
        """Load the TF-IDF index and chunks from disk.
        
        Args:
            load_path: Directory path to load the index from
            
        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            data_path = load_path / "tfidf_data.pkl"
            
            if not data_path.exists():
                return False
            
            # Load TF-IDF data
            with open(data_path, 'rb') as f:
                data = pickle.load(f)
                self.chunks = data['chunks']
                self.embeddings = data['embeddings']
                self.vocabulary = data['vocabulary']
                self.idf_scores = data['idf_scores']
                
                # Check if model name matches
                if data['model_name'] != self.model_name:
                    logger.warning(f"Model name mismatch: {data['model_name']} vs {self.model_name}")
            
            self.index = True  # Mark as loaded
            logger.info(f"Loaded vector store from {load_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading index: {str(e)}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store.
        
        Returns:
            Dictionary containing statistics
        """
        stats = {
            'total_chunks': len(self.chunks),
            'model_name': self.model_name,
            'vocabulary_size': len(self.vocabulary) if hasattr(self, 'vocabulary') else 0,
            'index_ready': bool(self.index)
        }
        
        if self.chunks:
            # Calculate text statistics
            total_chars = sum(len(chunk['content']) for chunk in self.chunks)
            total_words = sum(len(chunk['content'].split()) for chunk in self.chunks)
            
            stats.update({
                'total_characters': total_chars,
                'total_words': total_words,
                'average_chunk_size': total_chars / len(self.chunks)
            })
        
        return stats
    
    def update_index(self, new_chunks: List[Dict[str, Any]]) -> None:
        """Update the index with new chunks.
        
        Args:
            new_chunks: List of new text chunks to add
        """
        try:
            if not new_chunks:
                return
            
            # Add new chunks to existing ones
            self.chunks.extend(new_chunks)
            
            # Recreate the entire index (for simplicity)
            # In production, you might want to implement incremental updates
            self.create_index(self.chunks)
            
            logger.info(f"Updated index with {len(new_chunks)} new chunks")
            
        except Exception as e:
            logger.error(f"Error updating index: {str(e)}")
            raise
    
    def clear_index(self) -> None:
        """Clear the current index and chunks."""
        self.index = None
        self.chunks = []
        logger.info("Cleared vector store index")
    
    def search_with_metadata_filter(self, query: str, metadata_filter: Dict[str, Any], k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Search with metadata filtering.
        
        Args:
            query: Search query
            metadata_filter: Dictionary of metadata key-value pairs to filter by
            k: Number of results to return
            
        Returns:
            List of tuples (chunk, similarity_score)
        """
        try:
            # First get all search results
            all_results = self.search(query, k=len(self.chunks))
            
            # Filter by metadata
            filtered_results = []
            for chunk, score in all_results:
                chunk_metadata = chunk.get('metadata', {})
                
                # Check if chunk matches all filter criteria
                matches = True
                for key, value in metadata_filter.items():
                    if chunk_metadata.get(key) != value:
                        matches = False
                        break
                
                if matches:
                    filtered_results.append((chunk, score))
                    
                    # Stop when we have enough results
                    if len(filtered_results) >= k:
                        break
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error in filtered search: {str(e)}")
            return []
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization of text."""
        # Convert to lowercase and extract words
        words = re.findall(r'\b\w+\b', text.lower())
        return words
    
    def _build_vocabulary(self, tokenized_texts: List[List[str]]) -> None:
        """Build vocabulary and calculate IDF scores."""
        # Build vocabulary
        all_words = set()
        for tokens in tokenized_texts:
            all_words.update(tokens)
        
        self.vocabulary = {word: idx for idx, word in enumerate(sorted(all_words))}
        
        # Calculate IDF scores
        doc_count = len(tokenized_texts)
        word_doc_count = Counter()
        
        for tokens in tokenized_texts:
            unique_words = set(tokens)
            for word in unique_words:
                word_doc_count[word] += 1
        
        self.idf_scores = {}
        for word in self.vocabulary:
            df = word_doc_count.get(word, 0)
            idf = math.log(doc_count / (df + 1))  # Add 1 to avoid division by zero
            self.idf_scores[word] = idf
    
    def _create_tfidf_vector(self, tokens: List[str]) -> np.ndarray:
        """Create TF-IDF vector for a document."""
        vector = np.zeros(len(self.vocabulary))
        
        # Calculate term frequencies
        tf_counter = Counter(tokens)
        doc_length = len(tokens)
        
        for word, tf in tf_counter.items():
            if word in self.vocabulary:
                idx = self.vocabulary[word]
                tf_score = tf / doc_length  # Normalized term frequency
                idf_score = self.idf_scores.get(word, 0)
                vector[idx] = tf_score * idf_score
        
        return vector
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)