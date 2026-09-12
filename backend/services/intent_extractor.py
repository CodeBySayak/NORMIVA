import httpx
import json
import re

OLLAMA_BASE_URL = "http://localhost:11434"

async def extract_intent(query: str):
    """
    Extract product, intent, is_number, and generate a clean search query
    using deepseek-r1:1.5b.
    """
    system_prompt = """You are a strict query analysis assistant for NORMIVA, a BIS (Bureau of Indian Standards) application.
Analyze the user's query and extract the core product, intent, and any IS number.
Normalize informal terms (e.g., "bring", "start business", "sell", "make") into regulatory intents (e.g., "certification", "compliance").
Translate non-English products to English.
CRITICAL: The "product" field MUST be the exact, isolated noun phrase of the product (e.g., "coconut oil", "cement", "pressure cooker"). Do NOT include action verbs like "manufacture", "bring", or "sell" in the product name.

Return ONLY a valid JSON object with this exact structure, no markdown, no other text:
{
    "product": "name of the core product or null if none",
    "intent": "certification | standard discovery | testing | compliance | unknown",
    "is_number": "IS number if mentioned, e.g. 'IS 542', or null",
    "search_query": "optimal 3-5 word search string combining product and 'BIS standard' or 'certification'"
}
"""
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            payload = {
                "model": "deepseek-r1:1.5b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                "stream": False,
                "format": "json"
            }
            response = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
            if response.status_code == 200:
                data = response.json()
                content = data["message"]["content"]
                
                # Cleanup if model adds markdown or think blocks
                content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                    
                try:
                    parsed = json.loads(content)
                    return parsed
                except json.JSONDecodeError:
                    print(f"Failed to parse JSON from intent extractor: {content}")
                    
    except Exception as e:
        print(f"Intent extraction error: {e}")
        
    # Fallback heuristic if LLM extraction fails
    return {
        "product": query,
        "intent": "unknown",
        "is_number": None,
        "search_query": f"{query} BIS standard"
    }
