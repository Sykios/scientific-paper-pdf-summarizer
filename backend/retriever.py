"""
Vector store module using Chroma DB with hybrid retrieval (BM25 + Embeddings).
Uses bge-small embeddings and BM25 for document retrieval.
"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from typing import List, Dict, Tuple
import numpy as np


class HybridRetriever:
    """Hybrid retrieval using BM25 and dense embeddings."""
    
    def __init__(self, persist_directory: str = "./data/chroma_db"):
        """
        Initialize hybrid retriever.
        
        Args:
            persist_directory: Directory to persist Chroma DB
        """
        self.persist_directory = persist_directory
        
        # Initialize Chroma client
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Initialize embedding model (bge-small)
        self.embedding_model = SentenceTransformer('BAAI/bge-small-en-v1.5')
        
        # Initialize collection
        self.collection = None
        self.bm25 = None
        self.documents = []
        self.metadatas = []
        
    def create_collection(self, collection_name: str = "scientific_papers"):
        """
        Create or get a collection.
        
        Args:
            collection_name: Name of the collection
        """
        try:
            self.collection = self.client.get_collection(name=collection_name)
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
    
    def add_documents(self, chunks: List[Dict[str, any]]):
        """
        Add document chunks to the vector store.
        
        Args:
            chunks: List of document chunks with metadata
        """
        if not self.collection:
            self.create_collection()
        
        texts = [chunk['text'] for chunk in chunks]
        metadatas = [{
            'title': chunk['title'],
            'page_number': str(chunk['page_number']),
            'pdf_path': chunk['pdf_path']
        } for chunk in chunks]
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        
        # Add to Chroma
        ids = [f"chunk_{i}" for i in range(len(self.documents), len(self.documents) + len(texts))]
        
        self.collection.add(
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        # Update BM25 index
        self.documents.extend(texts)
        self.metadatas.extend(metadatas)
        tokenized_docs = [doc.lower().split() for doc in self.documents]
        self.bm25 = BM25Okapi(tokenized_docs)
    
    def retrieve_bm25(self, query: str, top_k: int = 5) -> List[Tuple[str, Dict, float]]:
        """
        Retrieve documents using BM25.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of tuples (text, metadata, score)
        """
        if not self.bm25 or not self.documents:
            return []
        
        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = np.argsort(scores)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:  # Only include relevant results
                results.append((
                    self.documents[idx],
                    self.metadatas[idx],
                    float(scores[idx])
                ))
        
        return results
    
    def retrieve_embeddings(self, query: str, top_k: int = 5) -> List[Tuple[str, Dict, float]]:
        """
        Retrieve documents using embeddings.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of tuples (text, metadata, score)
        """
        if not self.collection:
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])[0]
        
        # Query Chroma
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, len(self.documents))
        )
        
        if not results['documents'][0]:
            return []
        
        # Format results
        formatted_results = []
        for doc, metadata, distance in zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        ):
            # Convert distance to similarity score (1 - distance for cosine)
            score = 1 - distance
            formatted_results.append((doc, metadata, score))
        
        return formatted_results
    
    def hybrid_retrieve(self, query: str, top_k: int = 5, alpha: float = 0.5) -> List[Dict]:
        """
        Retrieve documents using hybrid approach (BM25 + embeddings).
        
        Args:
            query: Search query
            top_k: Number of top results to return
            alpha: Weight for BM25 (1-alpha for embeddings)
            
        Returns:
            List of dictionaries with text, metadata, and combined score
        """
        # Get results from both methods
        bm25_results = self.retrieve_bm25(query, top_k=top_k * 2)
        embedding_results = self.retrieve_embeddings(query, top_k=top_k * 2)
        
        # Normalize scores
        def normalize_scores(results):
            if not results:
                return []
            scores = [r[2] for r in results]
            max_score = max(scores) if scores else 1.0
            min_score = min(scores) if scores else 0.0
            score_range = max_score - min_score if max_score > min_score else 1.0
            
            return [
                (text, metadata, (score - min_score) / score_range)
                for text, metadata, score in results
            ]
        
        bm25_results = normalize_scores(bm25_results)
        embedding_results = normalize_scores(embedding_results)
        
        # Combine scores
        combined_scores = {}
        for text, metadata, score in bm25_results:
            key = text
            combined_scores[key] = {
                'text': text,
                'metadata': metadata,
                'score': alpha * score
            }
        
        for text, metadata, score in embedding_results:
            key = text
            if key in combined_scores:
                combined_scores[key]['score'] += (1 - alpha) * score
            else:
                combined_scores[key] = {
                    'text': text,
                    'metadata': metadata,
                    'score': (1 - alpha) * score
                }
        
        # Sort by combined score and return top-k
        sorted_results = sorted(
            combined_scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )[:top_k]
        
        return sorted_results
    
    def clear_collection(self):
        """Clear all documents from the collection."""
        if self.collection:
            self.client.delete_collection(name=self.collection.name)
            self.collection = None
            self.documents = []
            self.metadatas = []
            self.bm25 = None
