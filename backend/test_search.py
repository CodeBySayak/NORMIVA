import httpx
import json
import sys

def test_search(query):
    url = "http://localhost:8000/api/search"
    payload = {
        "query": query,
        "top_k": 2
    }
    
    try:
        response = httpx.post(url, json=payload, timeout=30.0)
        response.raise_for_status()
        data = response.json()
        
        print(f"\n--- Search Results for: '{query}' ---\n")
        
        if not data.get("results"):
            print("No results found.")
            return

        for idx, result in enumerate(data["results"], 1):
            meta = result["metadata"]
            print(f"Result #{idx} (Distance: {result['distance']:.4f})")
            print(f"Source: {meta['document_name']} (IS: {meta['is_number']}, Page {meta['page_number']}, {meta['section_clause']})")
            print(f"Text:\n{result['text']}\n")
            print("-" * 50)
            
    except httpx.RequestError:
        print("Error: Could not connect to the backend. Make sure it is running (uvicorn main:app --reload)")
    except Exception as e:
        print(f"Error during search: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "requirements for electrical safety"
    test_search(query)
