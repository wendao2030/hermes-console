"""Authentication service: password hashing and JWT management."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models.admin import Admin


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    h = hashlib.sha256(f"{salt}:{password}".encode()).hexdigest()
    return f"sha256:{salt}:{h}"


def verify_password(plain: str, hashed: str) -> bool:
    try:
        scheme, salt, h = hashed.split(":", 2)
        if scheme != "sha256":
            return False
        return hashlib.sha256(f"{salt}:{plain}".encode()).hexdigest() == h
    except (ValueError, AttributeError):
        return False


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    # python-jose requires string claims
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        # Convert sub back to int if it looks like a number
        if "sub" in payload and isinstance(payload["sub"], str) and payload["sub"].isdigit():
            payload["sub"] = int(payload["sub"])
        return payload
    except JWTError:
        return None


async def authenticate_admin(db: AsyncSession, username: str, password: str) -> Admin | None:
    result = await db.execute(select(Admin).where(Admin.username == username))
    admin = result.scalar_one_or_none()
    if admin and verify_password(password, admin.password_hash):
        return admin
    return None


async def create_admin(db: AsyncSession, username: str, password: str) -> Admin:
    admin = Admin(username=username, password_hash=hash_password(password))
    db.add(admin)
    await db.commit()
    await db.refresh(admin)
    return admin


async def get_admin_by_id(db: AsyncSession, admin_id: int) -> Admin | None:
    result = await db.execute(select(Admin).where(Admin.id == admin_id))
    return result.scalar_one_or_none()
