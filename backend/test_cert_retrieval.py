import faiss
import json
from sentence_transformers import SentenceTransformer
import numpy as np

index = faiss.read_index('backend/knowledge_base/certification/certification_index.faiss')
with open('backend/knowledge_base/certification/certification_index_metadata.json', 'r') as f:
    metadata = json.load(f)

model = SentenceTransformer('all-MiniLM-L6-v2')
query = 'Is BIS certification compulsory?'
query_embedding = model.encode([query])

distances, indices = index.search(np.array(query_embedding).astype('float32'), k=1)
idx = indices[0][0]
print(f"Top match: {metadata[idx]['question']}")
print(f"Answer: {metadata[idx]['answer']}")
