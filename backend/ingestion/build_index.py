import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

def build_index():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    chunks_path = os.path.join(base_dir, "knowledge_base", "processed", "chunks.json")
    vector_store_dir = os.path.join(base_dir, "knowledge_base", "vector_store")
    os.makedirs(vector_store_dir, exist_ok=True)
    
    if not os.path.exists(chunks_path):
        print(f"Error: {chunks_path} not found. Run process_pdfs.py first.")
        return

    with open(chunks_path, 'r', encoding='utf-8') as f:
        chunks = json.load(f)

    if not chunks:
        print("No chunks found in chunks.json")
        return

    print("Loading embedding model (all-MiniLM-L6-v2)...")
    # Using a small, fast model for local embeddings
    model = SentenceTransformer('all-MiniLM-L6-v2')

    print(f"Generating embeddings for {len(chunks)} chunks...")
    texts = [chunk['text'] for chunk in chunks]
    embeddings = model.encode(texts, show_progress_bar=True)
    
    # Ensure float32 for FAISS
    embeddings = np.array(embeddings).astype('float32')

    # Initialize FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    # Save FAISS index
    faiss_path = os.path.join(vector_store_dir, "index.faiss")
    faiss.write_index(index, faiss_path)

    # Save metadata mapping
    metadata_path = os.path.join(vector_store_dir, "metadata.json")
    with open(metadata_path, 'w', encoding='utf-8') as f:
        # We save the entire chunks list since it contains text + metadata
        json.dump(chunks, f, indent=4)

    print(f"Successfully built FAISS index with {index.ntotal} vectors.")
    print(f"Index saved to {faiss_path}")
    print(f"Metadata saved to {metadata_path}")

if __name__ == "__main__":
    build_index()
