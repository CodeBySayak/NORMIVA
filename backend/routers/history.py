from fastapi import APIRouter, HTTPException, Depends
from routers.auth import get_current_user
from database import get_db_connection

router = APIRouter(prefix="/api/history", tags=["history"])

@router.get("/conversations")
async def get_conversations(user: dict = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
        
    conn = get_db_connection()
    conversations = conn.execute(
        "SELECT * FROM conversations WHERE user_id = ? ORDER BY updated_at DESC", 
        (user['id'],)
    ).fetchall()
    conn.close()
    
    return {"success": True, "conversations": [dict(c) for c in conversations]}

@router.get("/conversations/{conversation_id}/messages")
async def get_messages(conversation_id: int, user: dict = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
        
    conn = get_db_connection()
    # Verify ownership
    conv = conn.execute(
        "SELECT id FROM conversations WHERE id = ? AND user_id = ?", 
        (conversation_id, user['id'])
    ).fetchone()
    
    if not conv:
        conn.close()
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    messages = conn.execute(
        "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC", 
        (conversation_id,)
    ).fetchall()
    conn.close()
    
    return {"success": True, "messages": [dict(m) for m in messages]}
