"""Authentication routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..schemas.admin import LoginRequest, TokenResponse, AdminInfo
from ..services.auth import authenticate_admin, create_access_token
from ..middleware.auth import get_current_admin

router = APIRouter(tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    admin = await authenticate_admin(db, body.username, body.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    token = create_access_token({"sub": admin.id})
    return TokenResponse(access_token=token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(admin=Depends(get_current_admin)):
    token = create_access_token({"sub": admin.id})
    return TokenResponse(access_token=token)


@router.get("/me", response_model=AdminInfo)
async def get_me(admin=Depends(get_current_admin)):
    return admin
