from fastapi import APIRouter

router = APIRouter(prefix="/api")

@router.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok", "message": "NORMIVA Backend is running"}
