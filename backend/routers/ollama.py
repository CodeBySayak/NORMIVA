from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
import httpx
import re
from services.retrieval import retriever
from services.standard_finder import finder_service
from services.certification_finder import certification_service
from services.translation import detect_language, normalize_query, get_language_name
from services.web_search import search_web
from services.intent_extractor import extract_intent
from services.verification import verify_standard
from routers.auth import get_current_user
from database import get_db_connection

router = APIRouter(prefix="/api/ollama", tags=["ollama"])

OLLAMA_BASE_URL = "http://localhost:11434"

from typing import Optional

class ChatRequest(BaseModel):
    message: str
    language: str = "auto"
    conversation_id: Optional[int] = None

@router.get("/status")
async def check_ollama_status():
    """Check if Ollama is running and accessible."""
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/")
            if response.status_code == 200:
                return {"installed": True, "message": "Ollama is running"}
            return {"installed": False, "message": "Ollama responded with unexpected status"}
    except httpx.RequestError:
        return {"installed": False, "message": "Ollama is not accessible at localhost:11434"}

@router.get("/models")
async def get_local_models():
    """Detect available local models in Ollama."""
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if response.status_code == 200:
                data = response.json()
                models = [model.get("name") for model in data.get("models", [])]
                return {"success": True, "models": models}
            return {"success": False, "message": "Could not fetch models"}
    except httpx.RequestError:
        return {"success": False, "message": "Ollama is not accessible at localhost:11434"}

@router.post("/chat")
async def chat_with_model(request: ChatRequest, req: Request):
    """Send a message to Ollama deepseek-r1:1.5b with RAG context."""
    user = await get_current_user(req)
    
    def save_chat(reply_text):
        if user:
            try:
                conn = get_db_connection()
                conv_id = request.conversation_id
                if not conv_id:
                    title = request.message[:30] + "..." if len(request.message) > 30 else request.message
                    cursor = conn.execute("INSERT INTO conversations (user_id, title) VALUES (?, ?)", (user['id'], title))
                    conv_id = cursor.lastrowid
                    
                conv = conn.execute("SELECT id FROM conversations WHERE id = ? AND user_id = ?", (conv_id, user['id'])).fetchone()
                if conv:
                    conn.execute("INSERT INTO messages (conversation_id, role, content, language) VALUES (?, 'user', ?, ?)", (conv_id, request.message, request.language))
                    conn.execute("INSERT INTO messages (conversation_id, role, content, language) VALUES (?, 'assistant', ?, ?)", (conv_id, reply_text, request.language))
                    conn.execute("UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?", (conv_id,))
                    conn.commit()
                conn.close()
                return conv_id
            except Exception as e:
                print(f"Failed to save chat: {e}")
        return request.conversation_id

    try:
        # Language Detection & Normalization
        detected_lang = request.language
        if detected_lang == "auto":
            detected_lang = detect_language(request.message)
            
        search_query = request.message
        if detected_lang != "en":
            search_query = await normalize_query(request.message, detected_lang)
            
        lang_name = get_language_name(detected_lang)

        # Intelligent Intent Extraction
        intent_data = await extract_intent(search_query)
        search_term = intent_data.get("search_query", search_query)
        product = intent_data.get("product")
        is_number = intent_data.get("is_number")

        context = ""
        sources = []
        official_links_dict = {}
        standard_results = []
        
        # 1. Product-First Local Standard Search
        query_for_finder = product if product else (is_number if is_number else search_term)
        try:
            standards = finder_service.search(query_for_finder, top_k=5)
            # Filter strictly for relevance to product
            relevant_standards = [s for s in standards if s.get("relevance_score", 999) < 1.3]
            if relevant_standards:
                standard_results = relevant_standards
                context += "--- NORMIVA BIS STANDARDS DATABASE ---\n"
                
                # Perform verification on the top standard result
                top_standard = relevant_standards[0]
                verification_result = verify_standard(top_standard['is_number'], top_standard['title'])
                
                if verification_result['status'] == 'VERIFIED' and verification_result.get('title'):
                    top_standard['title'] = verification_result['title']
                
                for s in relevant_standards:
                    context += f"Relevant Indian Standard: {s['is_number']} — {s['title']}\n"
                    context += f"Department: {s['department']}\n"
                    context += f"Type: {s.get('type_of_standard', 'Specification')}\n\n"
                
                sources.append({
                    "source_type": "BIS_STANDARD",
                    "is_number": top_standard['is_number'],
                    "title": top_standard['title'],
                    "label": "BIS DATABASE",
                    "source": "NORMIVA BIS Standards Database [BIS DATABASE]", 
                    "relevance": "HIGH", 
                    "section_clause": "Standard Heading", 
                    "page_number": "1",
                    "verification_status": verification_result['status'],
                    "verification_source": verification_result['source']
                })
        except Exception as e:
            print(f"Standard Finder error: {e}")

        # 2. Certification Search (if intent matches or just broadly)
        try:
            cert_results = certification_service.search(search_term, top_k=3)
            relevant_cert_results = [r for r in cert_results if r["distance"] < 1.3]
            
            if relevant_cert_results:
                context += "--- NORMIVA CERTIFICATION KNOWLEDGE ---\n"
                for res in relevant_cert_results:
                    context += f"Q: {res['question']}\nA: {res['answer']}\nCategory: {res['category']}\n\n"
                    for src in res['official_sources']:
                        if src not in [s.get('source') for s in sources]:
                            sources.append({
                                "source_type": "CERTIFICATION",
                                "source": f"{src} [BIS OFFICIAL SOURCE]", 
                                "label": "BIS OFFICIAL SOURCE",
                                "question": res['question'],
                                "answer": res['answer'],
                                "category": res['category'],
                                "relevance": round(res['distance'], 4)
                            })
                    for link in res['official_links']:
                        official_links_dict[link['text']] = link['url']
        except Exception as e:
            print(f"Certification error: {e}")

        # 3. RAG Search (General Context)
        try:
            rag_results = retriever.search(search_term, top_k=2)
            relevant_rag_results = [r for r in rag_results if r.get("distance", 999) < 1.1]
            if relevant_rag_results:
                context += "--- NORMIVA LOCAL RAG KNOWLEDGE ---\n"
                for res in relevant_rag_results:
                    meta = res["metadata"]
                    context += f"Document: {meta['is_number']} (Page {meta['page_number']}, {meta['section_clause']})\nText: {res['text']}\n\n"
                    sources.append({
                        "source_type": "RAG_DOCUMENT",
                        "label": "BIS DATABASE",
                        "document_name": meta.get("document_name", ""),
                        "is_number": meta.get("is_number", ""),
                        "page_number": meta.get("page_number", ""),
                        "section_clause": meta.get("section_clause", ""),
                        "source": f"{meta.get('source_url', 'Local Document')} [BIS DATABASE]",
                        "relevance": round(res.get("distance", 0), 4),
                        "text": res['text']
                    })
        except Exception as e:
            print(f"Retrieval error: {e}")

        # Decide if local context is sufficient
        if not context.strip():
            # Trigger Web Fallback
            web_results = search_web(f"site:bis.gov.in {query_for_finder}")
            if not web_results:
                web_results = search_web(query_for_finder)

            if not web_results:
                return {
                    "success": True,
                    "reply": "I couldn't retrieve additional public BIS information right now. Please try again, or provide the IS number/product details.",
                    "sources": []
                }
            
            web_context = ""
            web_sources = []
            for res in web_results:
                web_context += f"Source: {res['domain']} ({res['url']})\nTitle: {res['title']}\nSnippet: {res['snippet']}\n\n"
                source_type = "WEB SOURCE"
                if "bis.gov.in" in res['domain']:
                    source_type = "OFFICIAL BIS SOURCE"
                elif "gov.in" in res['domain']:
                    source_type = "OFFICIAL GOVERNMENT SOURCE"
                    
                web_sources.append({
                    "source_type": "WEB",
                    "label": source_type,
                    "type": source_type,
                    "title": res['title'],
                    "domain": res['domain'],
                    "snippet": res['snippet'],
                    "url": res['url']
                })

            system_prompt = f"""You are NORMIVA, an expert BIS (Bureau of Indian Standards) assistant.
The following information was retrieved from public web sources. You must use it as source material to construct a tailored, natural answer.

Your workflow:
1. UNDERSTAND the user's specific question, product, and intent (e.g., "bring", "sell", "manufacture").
2. SELECT relevant regulatory/BIS facts from the web context. IGNORE non-regulatory info (e.g., recipes, prices).
3. WRITE a natural, conversational response that directly addresses their intent. Do not simply copy-paste chunks.

CRITICAL RULES:
1. Natural Language: Speak like a human expert. Do not say "Based on the web search..." or "According to the retrieved information...".
2. Tailored Answer: Adapt the information directly to what the user wants to accomplish.
3. Default Structure: Direct answer, relevant standard/info, short explanation tailored to intent, next step, concise source.
4. Accuracy & Truth: Do not invent standards, clauses, fees, or mandatory statuses. Clearly distinguish web-derived info.
5. Clarification: If the web context lacks relevant BIS info, ask a short clarification question (e.g., "Are you looking for certification or the applicable standard?"). Avoid repetitive generic disclaimers.
6. Multilingual: Understand the query, then respond naturally in the user's requested language ({lang_name}). Do not mechanically translate.

--- WEB CONTEXT ---
{web_context}
"""
            async with httpx.AsyncClient(timeout=120.0) as client:
                payload = {
                    "model": "deepseek-r1:1.5b",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": request.message}
                    ],
                    "stream": False
                }
                response = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
                if response.status_code == 200:
                    data = response.json()
                    reply = data["message"]["content"]
                    conv_id = save_chat(reply)
                    return {
                        "success": True,
                        "type": "web_fallback",
                        "reply": reply,
                        "web_sources": web_sources,
                        "conversation_id": conv_id
                    }
                return {"success": False, "message": "Ollama error", "details": response.text}

        # If Local Context is Sufficient, use the combined prompt
        official_links = [{"text": k, "url": v} for k, v in official_links_dict.items()]
        
        verification_info = ""
        for src in sources:
            if src.get("source_type") == "BIS_STANDARD" and "verification_status" in src:
                if src["verification_status"] == "VERIFIED":
                    verification_info += f"VERIFIED BIS STANDARD: {src['is_number']} — {src['title']}\n"
                    verification_info += f"✓ Verified against an official BIS source.\n"
                elif src["verification_status"] == "PARTIALLY_VERIFIED":
                    verification_info += f"I found a matching record in NORMIVA for {src['is_number']}, but I could not fully verify the current status from an official BIS source.\n"
                else:
                    verification_info += f"I found references to {src['is_number']}, but I could not verify it from an authoritative BIS source, so I don't want to present it as a confirmed BIS requirement.\n"
                break
        
        system_prompt = f"""You are NORMIVA, an expert AI assistant for Indian Standards and BIS services.
You must use the provided BIS context as source material to construct a tailored, natural answer.
{verification_info}
Your workflow:
1. UNDERSTAND what the user is asking, the product, and their intent (e.g., "bring", "sell", "manufacture").
2. SELECT relevant facts from the context.
3. REASON about how this answers the specific intent.
4. WRITE a new, natural response. Do not simply copy-paste or dump retrieved chunks.

CRITICAL RULES:
1. Natural Language: Speak like an intelligent human assistant. Do not use phrases like "According to the retrieved information..." or "NORMIVA has found...".
2. Tailored Answer: If they say "bring", explain in terms of importing/selling. If "manufacture", focus on manufacturing requirements. Adapt detail to the specific question.
3. Default Structure: 
   - Direct answer to their question
   - Relevant IS number/standard (mention this first if found)
   - Short explanation tailored to intent
   - Relevant next step
   - Source (keep it concise, avoid citation spam)
4. Do NOT invent missing information, requirements, fees, IS numbers, or mandatory statuses.
5. Multilingual: Understand the query, then respond naturally in the user's requested language ({lang_name}). Do not mechanically translate English context line-by-line.

--- BIS CONTEXT ---
{context}
"""
        async with httpx.AsyncClient(timeout=120.0) as client:
            payload = {
                "model": "deepseek-r1:1.5b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": request.message}
                ],
                "stream": False
            }
            response = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
            if response.status_code == 200:
                data = response.json()
                reply = data["message"]["content"]
                conv_id = save_chat(reply)
                return {
                    "success": True, 
                    "type": "database_match",
                    "reply": reply,
                    "sources": sources,
                    "official_links": official_links,
                    "standard_results": standard_results,
                    "conversation_id": conv_id
                }
            return {"success": False, "message": "Ollama error", "details": response.text}
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Ollama connection error: {str(e)}")
