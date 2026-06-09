"""app/models/artifact.py — Generated artifact ORM model"""
import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


# Valid artifact types — matches UI tab names
ARTIFACT_TYPES = ["spec", "architecture", "schema", "api", "backend", "frontend", "tests", "readme"]


class Artifact(Base):
    __tablename__ = "artifacts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String, ForeignKey("projects.id", ondelete="CASCADE"))
    type: Mapped[str] = mapped_column(String(50), nullable=False)   # one of ARTIFACT_TYPES
    content: Mapped[str] = mapped_column(Text, nullable=False)      # Markdown content
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_used: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    project: Mapped["Project"] = relationship("Project", back_populates="artifacts")  # noqa: F821
