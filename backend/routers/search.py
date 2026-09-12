from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.retrieval import retriever

router = APIRouter(prefix="/api/search", tags=["search"])

class SearchRequest(BaseModel):
    query: str
    top_k: int = 3

@router.post("")
async def search_knowledge_base(request: SearchRequest):
    """Search the FAISS index for relevant BIS document chunks."""
    try:
        results = retriever.search(request.query, request.top_k)
        return {
            "success": True,
            "query": request.query,
            "results": results
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")
