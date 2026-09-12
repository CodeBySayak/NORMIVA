import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

class RetrievalService:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(__file__))
        self.vector_store_dir = os.path.join(self.base_dir, "knowledge_base", "vector_store")
        self.faiss_path = os.path.join(self.vector_store_dir, "index.faiss")
        self.metadata_path = os.path.join(self.vector_store_dir, "metadata.json")
        
        self.index = None
        self.metadata = None
        self.model = None

    def _load_resources(self):
        """Lazy load the model and FAISS index to avoid startup overhead if not configured."""
        if self.model is None:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            
        if self.index is None:
            if not os.path.exists(self.faiss_path):
                raise FileNotFoundError("FAISS index not found. Run ingestion/build_index.py first.")
            self.index = faiss.read_index(self.faiss_path)
            
        if self.metadata is None:
            with open(self.metadata_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)

    def search(self, query: str, top_k: int = 3):
        self._load_resources()
        
        # Embed the query
        query_embedding = self.model.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        
        # Search FAISS
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1 or idx >= len(self.metadata):
                continue
            
            chunk_data = self.metadata[idx]
            results.append({
                "text": chunk_data["text"],
                "metadata": chunk_data["metadata"],
                "distance": float(distances[0][i])
            })
            
        return results

# Singleton instance
retriever = RetrievalService()
