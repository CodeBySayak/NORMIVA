import json
import sqlite3
import os
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

def setup_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create the schema based ONLY on fields actually present
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS standards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        is_number TEXT UNIQUE,
        title TEXT,
        department TEXT,
        section_or_committee TEXT,
        published_on TEXT,
        degree_of_equivalence TEXT,
        type_of_standard TEXT,
        number_of_revisions TEXT,
        number_of_amendments TEXT,
        relevant_ministry TEXT,
        superseding_is TEXT,
        language TEXT,
        reaffirmation_year TEXT,
        ics_code TEXT,
        group_name TEXT,
        sub_group TEXT,
        sub_sub_group TEXT,
        sector TEXT,
        sub_sector TEXT,
        sub_sub_sector TEXT,
        certification TEXT,
        sustainable_development_goals TEXT,
        identical_or_equivalent_standards TEXT,
        raw_text TEXT,
        source_file TEXT
    )
    ''')
    conn.commit()
    return conn

def import_metadata(json_path, db_path, faiss_path):
    if not os.path.exists(json_path):
        print(f"Error: {json_path} not found.")
        return
        
    print("Loading embedding model (all-MiniLM-L6-v2)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    dimension = model.get_sentence_embedding_dimension()
    index = faiss.IndexFlatL2(dimension)
    
    conn = setup_db(db_path)
    cursor = conn.cursor()
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    records = data.get("records", [])
    
    total = len(records)
    imported = 0
    skipped = 0
    duplicates = 0
    
    faiss_metadata = []
    texts_to_embed = []
    
    for record in records:
        is_number = record.get("is_number")
        title = record.get("title")
        
        # Validation
        if not is_number or not str(is_number).startswith("IS "):
            skipped += 1
            continue
            
        if not title:
            skipped += 1
            continue
            
        # Check duplicate
        cursor.execute("SELECT 1 FROM standards WHERE is_number = ?", (is_number,))
        if cursor.fetchone():
            duplicates += 1
            continue
            
        # Insert
        cursor.execute('''
        INSERT INTO standards (
            is_number, title, department, section_or_committee, published_on,
            degree_of_equivalence, type_of_standard, number_of_revisions,
            number_of_amendments, relevant_ministry, superseding_is, language,
            reaffirmation_year, ics_code, group_name, sub_group, sub_sub_group,
            sector, sub_sector, sub_sub_sector, certification, sustainable_development_goals,
            identical_or_equivalent_standards, raw_text, source_file
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            is_number, title, record.get("department"), record.get("section_or_committee"),
            record.get("published_on"), record.get("degree_of_equivalence"), record.get("type_of_standard"),
            record.get("number_of_revisions"), record.get("number_of_amendments"), record.get("relevant_ministry"),
            record.get("superseding_is"), record.get("language"), record.get("reaffirmation_year"),
            record.get("ics_code"), record.get("group"), record.get("sub_group"), record.get("sub_sub_group"),
            record.get("sector"), record.get("sub_sector"), record.get("sub_sub_sector"),
            record.get("certification"), record.get("sustainable_development_goals"),
            record.get("identical_or_equivalent_standards"), record.get("raw_text"), record.get("source_file")
        ))
        
        # Build embedding text
        embed_text = f"{title}. Department: {record.get('department', '')}. Category: {record.get('group', '')}, {record.get('sub_group', '')}"
        texts_to_embed.append(embed_text)
        faiss_metadata.append({"is_number": is_number})
        
        imported += 1

    conn.commit()
    conn.close()
    
    if texts_to_embed:
        print(f"Generating embeddings for {len(texts_to_embed)} standards...")
        embeddings = model.encode(texts_to_embed, show_progress_bar=True)
        index.add(np.array(embeddings).astype("float32"))
        faiss.write_index(index, faiss_path)
        
        # Save FAISS metadata mapping
        meta_path = faiss_path.replace(".faiss", "_metadata.json")
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(faiss_metadata, f, indent=4)
    
    print("\n--- Import Summary ---")
    print(f"Total records in JSON: {total}")
    print(f"Successfully imported: {imported}")
    print(f"Skipped/Invalid: {skipped}")
    print(f"Duplicates: {duplicates}")
    print(f"SQLite DB saved at: {db_path}")
    print(f"FAISS index saved at: {faiss_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(__file__))
    json_path = os.path.join(base_dir, "knowledge_base", "NORMIVA_BIS_Metadata_v2.json")
    db_path = os.path.join(base_dir, "knowledge_base", "standards.db")
    faiss_path = os.path.join(base_dir, "knowledge_base", "standards_index.faiss")
    
    import_metadata(json_path, db_path, faiss_path)
