import sqlite3, os
from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str
    language: str = "auto"
    conversation_id: Optional[int] = None

request = ChatRequest(message="Hello world", language="en")
user = {"id": 1}
reply_text = "Hi there"

DB_PATH = 'backend/knowledge_base/users.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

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
            else:
                print("Conv not found")
            conn.close()
            return conv_id
        except Exception as e:
            print(f"Failed to save chat: {e}")
    return request.conversation_id

print("Returned conv_id:", save_chat(reply_text))

