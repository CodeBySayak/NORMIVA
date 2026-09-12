import httpx
from langdetect import detect, detect_langs

OLLAMA_BASE_URL = "http://localhost:11434"

# A basic dictionary to quickly map known keywords to English
# to assist the FAISS search if Ollama translation fails or is unnecessary.
TERMINOLOGY_DICT = {
    "प्रमाणन": "certification",
    "সার্টিফিকেশন": "certification",
    "சான்றிதழ்": "certification",
    "ధృవీకరణ": "certification",
    "प्रमाणपत्र": "certification",
    "बीआईएस": "BIS",
    "मानक": "standard",
    "মানক": "standard",
    "தரநிலைகள்": "standard",
    "ప్రమాణాలు": "standard",
    "मानके": "standard",
    "लाइसेंस": "licence",
    "লাইসেন্স": "licence",
    "अनिवार्य": "compulsory",
    "বাধ্যতামূলক": "compulsory",
    "கட்டாயமா": "compulsory",
    "परीक्षण": "testing",
    "प्रयोगशाला": "laboratory",
    "दूध": "milk",
    "उत्पाद": "products",
    "पণ্য": "products",
    "பொருட்கள்": "products",
    "ఉత్పత్తులు": "products",
    "उत्पादने": "products"
}

def get_language_name(lang_code: str) -> str:
    lang_map = {
        "en": "English",
        "hi": "Hindi",
        "bn": "Bengali",
        "ta": "Tamil",
        "te": "Telugu",
        "mr": "Marathi"
    }
    return lang_map.get(lang_code, "English")

def detect_language(text: str) -> str:
    """Detects the language of the text. Defaults to 'en' if uncertain."""
    try:
        langs = detect_langs(text)
        if langs and langs[0].prob > 0.5:
            # We only support specific languages, fallback to en if unsupported
            detected = langs[0].lang
            if detected in ["en", "hi", "bn", "ta", "te", "mr"]:
                return detected
        return "en"
    except Exception:
        return "en"

async def normalize_query(query: str, detected_lang: str) -> str:
    """Translates/Normalizes a non-English query to English for FAISS retrieval."""
    if detected_lang == "en":
        return query
        
    # 1. Simple dictionary replacement for code-mixed / mixed terminology
    normalized_query = query
    for word, english_word in TERMINOLOGY_DICT.items():
        normalized_query = normalized_query.replace(word, english_word)

    # 2. Use DeepSeek to translate the query fully to English for search
    system_prompt = (
        "You are a helpful translation assistant. "
        "Translate the user's query into English so it can be searched in an English database. "
        "Output ONLY the English translation, with no quotes, no explanations, and no conversational text."
    )
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            payload = {
                "model": "deepseek-r1:1.5b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                "stream": False
            }
            response = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
            if response.status_code == 200:
                data = response.json()
                translation = data["message"]["content"].strip()
                # DeepSeek-R1 sometimes outputs <think> tags even with instructions,
                # so we need to clean it if present.
                import re
                translation = re.sub(r'<think>.*?</think>', '', translation, flags=re.DOTALL).strip()
                
                if translation:
                    return translation
    except Exception as e:
        print(f"Translation normalization failed: {e}")
        
    return normalized_query
