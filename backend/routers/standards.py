from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.standard_finder import finder_service
from services.translation import detect_language, normalize_query

router = APIRouter(prefix="/api/standards", tags=["standards"])

class SearchRequest(BaseModel):
    query: str
    language: str = "auto"

@router.post("/search")
async def search_standards(request: SearchRequest):
    """Search for relevant BIS standards based on a natural language query."""
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
        
    try:
        # Language Detection & Normalization
        detected_lang = request.language
        if detected_lang == "auto":
            detected_lang = detect_language(request.query)
            
        search_query = request.query
        if detected_lang != "en":
            search_query = await normalize_query(request.query, detected_lang)
        results = finder_service.search(search_query, top_k=5)
        return {
            "success": True,
            "query": request.query,
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/by-is-number/{is_number:path}")
async def get_standard_by_is_number(is_number: str):
    """Retrieve a single standard by its IS number."""
    record = finder_service.get_by_is_number(is_number)
    if record:
        return {"success": True, "data": record}
    raise HTTPException(status_code=404, detail="Standard not found")

