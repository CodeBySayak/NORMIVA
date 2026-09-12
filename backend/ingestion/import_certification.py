import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

def import_certification(json_path, faiss_path, meta_path):
    if not os.path.exists(json_path):
        print(f"Error: {json_path} not found.")
        return
        
    print("Loading embedding model (all-MiniLM-L6-v2)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    dimension = model.get_sentence_embedding_dimension()
    index = faiss.IndexFlatL2(dimension)
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    records = data.get("records", [])
    
    total = len(records)
    imported = 0
    
    faiss_metadata = []
    texts_to_embed = []
    
    for record in records:
        question = record.get("question", "")
        answer = record.get("answer", "")
        category = record.get("category", "")
        
        if not question or not answer:
            continue
            
        # The embedding text should combine the question and answer for best semantic matching
        embed_text = f"Question: {question}\nAnswer: {answer}\nCategory: {category}"
        texts_to_embed.append(embed_text)
        
        # Handle single ID or list of IDs
        source_ids = record.get("source_id", [])
        if isinstance(source_ids, str):
            source_ids = [source_ids]
            
        link_ids = record.get("official_link_id", [])
        if isinstance(link_ids, str):
            link_ids = [link_ids]
            
        sources = [data.get("sources", {}).get(sid, {}).get("title", sid) for sid in source_ids]
        
        links = []
        for lid in link_ids:
            link_data = data.get("official_links", {}).get(lid, {})
            if link_data:
                links.append({
                    "text": link_data.get("text", link_data.get("title", "Official Link")),
                    "url": link_data.get("url", "")
                })

        faiss_metadata.append({
            "id": record.get("id"),
            "category": category,
            "question": question,
            "answer": answer,
            "official_sources": sources,
            "official_links": links
        })
        
        imported += 1
        
    if texts_to_embed:
        print(f"Generating embeddings for {len(texts_to_embed)} certification records...")
        embeddings = model.encode(texts_to_embed, show_progress_bar=True)
        index.add(np.array(embeddings).astype("float32"))
        faiss.write_index(index, faiss_path)
        
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(faiss_metadata, f, indent=4)
            
    print("\n--- Import Summary ---")
    print(f"Total records in JSON: {total}")
    print(f"Successfully imported: {imported}")
    print(f"FAISS index saved at: {faiss_path}")
    print(f"Metadata saved at: {meta_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(__file__))
    json_path = os.path.join(base_dir, "knowledge_base", "certification", "NORMIVA_BIS_Certification_Knowledge_v1.json")
    faiss_path = os.path.join(base_dir, "knowledge_base", "certification", "certification_index.faiss")
    meta_path = os.path.join(base_dir, "knowledge_base", "certification", "certification_index_metadata.json")
    
    import_certification(json_path, faiss_path, meta_path)
