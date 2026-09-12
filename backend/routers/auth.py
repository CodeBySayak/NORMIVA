from fastapi import APIRouter, HTTPException, Response, Request, Depends
from pydantic import BaseModel
import jwt
import datetime
from passlib.context import CryptContext
from database import get_db_connection

router = APIRouter(prefix="/api/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = "super-secret-normiva-key" # In production, use env var
ALGORITHM = "HS256"

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(days=7)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(request: Request):
    token = request.cookies.get("normiva_auth")
    if not token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            return None
        conn = get_db_connection()
        user = conn.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        if user:
            return dict(user)
    except Exception:
        pass
    return None

@router.post("/register")
def register(req: RegisterRequest, response: Response):
    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    conn = get_db_connection()
    existing_user = conn.execute("SELECT id FROM users WHERE email = ?", (req.email,)).fetchone()
    if existing_user:
        conn.close()
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_pwd = get_password_hash(req.password)
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (req.name, req.email, hashed_pwd)
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Auto-login after registration
    token = create_access_token({"sub": user_id})
    response.set_cookie(key="normiva_auth", value=token, httponly=True, max_age=7*24*60*60, samesite="lax")
    return {"success": True, "user": {"id": user_id, "name": req.name, "email": req.email}, "token": token}

@router.post("/login")
def login(req: LoginRequest, response: Response):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (req.email,)).fetchone()
    conn.close()
    
    if not user or not verify_password(req.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
        
    token = create_access_token({"sub": user['id']})
    response.set_cookie(key="normiva_auth", value=token, httponly=True, max_age=7*24*60*60, samesite="lax")
    return {"success": True, "user": {"id": user['id'], "name": user['name'], "email": user['email']}, "token": token}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("normiva_auth")
    return {"success": True}

@router.get("/me")
async def get_me(user: dict = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return {"success": True, "user": user}
