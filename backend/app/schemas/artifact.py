"""app/schemas/artifact.py"""
from datetime import datetime
from pydantic import BaseModel


class ArtifactResponse(BaseModel):
    id: str
    project_id: str
    type: str
    content: str
    model: str
    prompt_used: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
