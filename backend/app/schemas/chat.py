"""app/schemas/chat.py"""
from datetime import datetime
from pydantic import BaseModel, Field


class ChatMessageCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=10_000)


class ChatMessageResponse(BaseModel):
    id: str
    project_id: str
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class GenerateRequest(BaseModel):
    """Request body for spec/artifact generation endpoints."""
    project_id: str
    requirement: str = Field(..., min_length=10, max_length=10_000,
                             description="Natural language project description")
    model: str = "qwen2.5-coder:7b"
    artifact_type: str | None = None  # None = generate all; else specific type
