import faiss
import json
import os
import numpy as np
from sentence_transformers import SentenceTransformer

class CertificationFinder:
    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.faiss_path = os.path.join(base_dir, "knowledge_base", "certification", "certification_index.faiss")
        self.meta_path = os.path.join(base_dir, "knowledge_base", "certification", "certification_index_metadata.json")
        self.index = None
        self.metadata = []
        self._load_index()

    def _load_index(self):
        if os.path.exists(self.faiss_path) and os.path.exists(self.meta_path):
            self.index = faiss.read_index(self.faiss_path)
            with open(self.meta_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)

    def search(self, query: str, top_k: int = 3):
        if not self.index or not self.metadata:
            return []
            
        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(np.array(query_embedding).astype("float32"), k=top_k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
                
            dist = float(dist)
            meta = self.metadata[idx]
            
            # Map distance to qualitative relevance
            relevance = "High"
            if dist > 0.8:
                relevance = "Medium"
            if dist > 1.2:
                relevance = "Low"
                
            results.append({
                "distance": dist,
                "relevance": relevance,
                "category": meta.get("category", ""),
                "question": meta.get("question", ""),
                "answer": meta.get("answer", ""),
                "official_sources": meta.get("official_sources", []),
                "official_links": meta.get("official_links", [])
            })
            
        return results

certification_service = CertificationFinder()
