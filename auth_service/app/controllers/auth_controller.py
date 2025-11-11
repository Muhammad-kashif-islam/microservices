# auth_service/auth_controller.py

from fastapi import FastAPI, APIRouter, HTTPException, status
from pydantic import BaseModel
from passlib.hash import bcrypt
from jose import jwt, JWTError
from datetime import datetime, timedelta
import os
from app.models import User  # ORM, in auth_service
from fastapi import Request
from fastapi.security import HTTPBearer

security = HTTPBearer()


app = FastAPI(title="Auth Service")

auth_router = APIRouter( tags=["Authentication"])

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class LoginSchema(BaseModel):
    phone: str
    password: str

class SignupSchema(BaseModel):
    name: str
    phone: str
    password: str
    role: str  # "admin" or "user"

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@auth_router.post("/signup")
async def signup(s: SignupSchema):
    existing = await User.get_or_none(phone=s.phone)
    if existing:
        raise HTTPException(status_code=400, detail="Phone already registered")
    hashed_pw = bcrypt.hash(s.password)
    user = await User.create(name=s.name, phone=s.phone, password=hashed_pw, role=s.role)
    return {"message": "User created", "user_id": user.id}

@auth_router.post("/signin")
async def signin(l: LoginSchema):
    user = await User.get_or_none(phone=l.phone)
    if not user or not bcrypt.verify(l.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token_data = {"sub": user.phone, "role": user.role}
    token = create_access_token(token_data)
    return {"access_token": token, "token_type": "Bearer"}



@auth_router.get("/verify")
async def verify_token(request: Request):
    """Verify token for gateway"""
    auth_header = request.headers.get("authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No token provided")
    
    try:
        token = auth_header.split(" ")[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Get user from database
        user = await User.get_or_none(phone=payload.get("sub"))
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        # Return user data for gateway headers
        return {
            "user_id": user.id,
            "email": user.phone,  # Using phone as email for now
            "role": user.role,
            "name": user.name
        }
        
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")