import httpx
import asyncio

async def test_rag():
    url = "http://localhost:8000/api/ollama/chat"
    
    questions = [
        "What does 'Hazard' mean according to the safety standard?",
        "Can you explain the rules for importing medical devices?"
    ]
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        for q in questions:
            print(f"\n--- Question: {q} ---")
            response = await client.post(url, json={"message": q})
            data = response.json()
            if data.get("success"):
                print(f"Answer:\n{data['reply']}\n")
                print("Sources:")
                for s in data.get("sources", []):
                    print(f"- {s['is_number']} ({s['section_clause']}), Distance: {s['distance']}")
            else:
                print(f"Error: {data}")
                
if __name__ == "__main__":
    asyncio.run(test_rag())
