from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from jobpilot_core.db.database import get_db
from jobpilot_core.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

class SignupRequest(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = "JobPilot Candidate"

class LoginRequest(BaseModel):
    email: str
    password: str

class AuthResponse(BaseModel):
    user_id: str
    candidate_id: str
    email: str
    full_name: str
    auth_token: str

@router.post("/signup", response_model=AuthResponse)
async def signup(
    req: SignupRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        res = await AuthService.register_user(
            db, email=req.email, password=req.password, full_name=req.full_name or "JobPilot Candidate"
        )
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=AuthResponse)
async def login(
    req: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        res = await AuthService.login_user(
            db, email=req.email, password=req.password
        )
        return res
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
