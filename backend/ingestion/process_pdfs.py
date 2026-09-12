import os
import json
import fitz  # PyMuPDF
import re
import hashlib

def process_pdfs(docs_dir, output_file, manifest_file):
    processed_chunks = []
    manifest = []
    
    if not os.path.exists(docs_dir):
        print(f"Directory {docs_dir} does not exist.")
        return

    processed_hashes = set()
    valid_pdfs_processed = 0

    for filename in os.listdir(docs_dir):
        if filename.endswith(".pdf"):
            filepath = os.path.join(docs_dir, filename)
            doc_name = filename
            
            # Hash to detect exact duplicates
            with open(filepath, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
                
            if file_hash in processed_hashes:
                print(f"Skipping {filename}: Duplicate file detected.")
                continue
            
            processed_hashes.add(file_hash)
            
            # Extract metadata dynamically
            is_number = extract_is_number(filename)
            category = "Standard" # Default category
            
            doc_status = "Success"
            doc_text_length = 0
            
            try:
                doc = fitz.open(filepath)
                
                # Check for empty PDF
                if len(doc) == 0:
                    doc_status = "Failed: Empty PDF"
                    print(f"Warning: {filename} is empty.")
                    
                doc_chunks = []
                for page_num in range(len(doc)):
                    page = doc.load_page(page_num)
                    text = page.get_text()
                    
                    if text:
                        doc_text_length += len(text)
                    
                    # Clean text
                    cleaned_text = clean_text(text)
                    
                    # Chunk text based on double newlines or Clauses
                    chunks = split_into_chunks(cleaned_text)
                    
                    for idx, chunk in enumerate(chunks):
                        if not chunk.strip():
                            continue
                        
                        # Try to find a section/clause header in this chunk
                        section = extract_section(chunk)
                        
                        metadata = {
                            "document_name": doc_name,
                            "is_number": is_number,
                            "page_number": page_num + 1,
                            "section_clause": section,
                            "source_url": f"local://{filename}",
                            "document_category": category,
                            "chunk_index": idx
                        }
                        
                        doc_chunks.append({
                            "text": chunk.strip(),
                            "metadata": metadata
                        })
                doc.close()
                
                # Validation: Minimum text length
                if doc_status == "Success" and doc_text_length < 50:
                    doc_status = "Failed: Low extractable text"
                    print(f"Warning: {filename} has very little text ({doc_text_length} chars).")
                    doc_chunks = [] # Don't add to processed chunks
                
                if doc_status == "Success":
                    processed_chunks.extend(doc_chunks)
                    valid_pdfs_processed += 1
                
            except Exception as e:
                doc_status = f"Failed: Exception {str(e)}"
                print(f"Error processing {filename}: {e}")
                
            # Add to manifest
            manifest.append({
                "document_name": doc_name,
                "is_number": is_number,
                "category": category,
                "source": f"local://{filename}",
                "processing_status": doc_status,
                "chunks_extracted": len(doc_chunks) if doc_status == "Success" else 0
            })

    # Save chunks to JSON
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(processed_chunks, f, indent=4)
        
    # Save manifest
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=4)
        
    print(f"Processed {len(processed_chunks)} chunks from {valid_pdfs_processed} valid documents.")
    print(f"Chunks output saved to {output_file}")
    print(f"Manifest saved to {manifest_file}")

def extract_is_number(filename):
    match = re.search(r'is[_\s\-]?(\d+)', filename.lower())
    if match:
        return f"IS {match.group(1)}"
    return "Unknown IS"

def clean_text(text):
    # Remove multiple spaces
    text = re.sub(r' +', ' ', text)
    # Remove multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text

def split_into_chunks(text):
    if "Clause" in text:
        parts = re.split(r'(?m)^(?=Clause)', text)
        return [p for p in parts if p.strip()]
    return text.split('\n\n')

def extract_section(chunk):
    match = re.search(r'(Clause \d+)', chunk, re.IGNORECASE)
    if match:
        return match.group(1)
    return "General"

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(__file__))
    docs_dir = os.path.join(base_dir, "knowledge_base", "documents")
    output_file = os.path.join(base_dir, "knowledge_base", "processed", "chunks.json")
    manifest_file = os.path.join(base_dir, "knowledge_base", "manifest.json")
    process_pdfs(docs_dir, output_file, manifest_file)
