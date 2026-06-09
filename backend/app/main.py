"""
app/main.py
SpecForge FastAPI application entry point.

Startup sequence:
  1. Create DB tables (idempotent — safe to run every time)
  2. Register all routers
  3. Configure CORS for local frontend dev
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import create_tables
from app.routers import artifacts, chat, export, generate, projects


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run on startup and shutdown."""
    # Startup: ensure all DB tables exist
    await create_tables()
    print("✅ Database tables ready")
    print(f"🤖 Ollama URL: {settings.ollama_base_url}")
    print(f"📦 Default model: {settings.ollama_default_model}")
    yield
    # Shutdown: nothing to clean up for SQLite


app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    description="AI-Powered Spec-to-Code Generator using local Ollama LLMs",
    lifespan=lifespan,
)

# CORS — allow the Vite dev server and any localhost origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
app.include_router(projects.router)
app.include_router(generate.router)
app.include_router(artifacts.router)
app.include_router(chat.router)
app.include_router(export.router)


@app.get("/api/health")
async def health():
    """Simple health check — confirms the API is running."""
    return {"status": "ok", "version": settings.app_version}