"""Hermes Console — Admin Backend API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Hermes Console",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow the admin frontend and client connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Mount routers ───────────────────────────────────────────────────
from .routers import auth, skills, errors, logs, prompts  # noqa: E402

app.include_router(auth.router, prefix="/api/admin")
app.include_router(skills.router, prefix="/api/skills")
app.include_router(errors.router, prefix="/api/errors")
app.include_router(logs.router, prefix="/api/logs")
app.include_router(prompts.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}
