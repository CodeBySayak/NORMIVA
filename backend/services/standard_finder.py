import os
import json
import sqlite3
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

class StandardFinderService:
    def __init__(self):
        self.model = None
        self.index = None
        self.metadata = []
        self.db_path = ""
        self._initialize_paths()

    def _initialize_paths(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.faiss_path = os.path.join(base_dir, "knowledge_base", "standards_index.faiss")
        self.meta_path = os.path.join(base_dir, "knowledge_base", "standards_index_metadata.json")
        self.db_path = os.path.join(base_dir, "knowledge_base", "standards.db")

    def _lazy_load(self):
        if self.model is None:
            print("Loading Standard Finder embedding model...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            
        if self.index is None:
            if not os.path.exists(self.faiss_path):
                raise FileNotFoundError("FAISS standards index not found.")
            print(f"Loading FAISS standards index from {self.faiss_path}")
            self.index = faiss.read_index(self.faiss_path)
            
            with open(self.meta_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)

    def search(self, query: str, top_k: int = 5):
        self._lazy_load()
        
        # Create embedding for the query
        query_embedding = self.model.encode([query]).astype("float32")
        
        # Search the index
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        for i, idx in enumerate(indices[0]):
            if idx == -1:
                continue
            
            meta = self.metadata[idx]
            is_number = meta["is_number"]
            dist = float(distances[0][i])
            
            # Filter extremely irrelevant results
            if dist > 1.3:
                continue
                
            cursor.execute("SELECT * FROM standards WHERE is_number = ?", (is_number,))
            row = cursor.fetchone()
            
            if row:
                res = dict(row)
                res["relevance_score"] = round(dist, 4)
                results.append(res)
                
        conn.close()
        return results

    def get_by_is_number(self, is_number: str):
        self._lazy_load()
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM standards WHERE is_number = ?", (is_number,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None

finder_service = StandardFinderService()

