"""
app/schemas/project.py — Pydantic v2 request/response schemas for Projects.
"""
from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING, List
from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from app.schemas.artifact import ArtifactResponse


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    model: str = "qwen2.5-coder:7b"


class ProjectUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    model: str | None = None


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: str | None
    model: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectWithArtifacts(ProjectResponse):
    """Extended response that includes the project's generated artifacts."""
    artifacts: List[ArtifactResponse] = []
