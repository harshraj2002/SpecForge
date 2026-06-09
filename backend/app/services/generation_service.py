"""
app/services/generation_service.py

KEY FIX — Separate DB session for saves during streaming:
  FastAPI's StreamingResponse holds the request's DB session open for the
  entire stream duration. When stream_artifact() called _save_artifact()
  using that same session and then the next artifact started, SQLite's
  single-writer lock caused silent save failures for artifacts after the
  first one (schema, folders, backend were blank because saves failed).

  Fix: _save_artifact() creates its own fresh AsyncSession using the
  session factory directly, completely independent of the streaming session.
  This means each artifact's save is a clean, isolated transaction.
"""
import uuid
import base64
from typing import AsyncGenerator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.ollama_client import ollama
from app.database import AsyncSessionLocal
from app.models.artifact import Artifact
from app.prompts.templates import build_prompt, ARTIFACT_ORDER


def _encode_token(token: str) -> str:
    return base64.b64encode(token.encode("utf-8")).decode("ascii")


class GenerationService:

    async def stream_artifact(
        self,
        db: AsyncSession,           # kept for API compatibility; NOT used for saves
        project_id: str,
        requirement: str,
        artifact_type: str,
        model: str,
        send_done: bool = True,
    ) -> AsyncGenerator[str, None]:
        system_prompt, user_prompt = build_prompt(artifact_type, requirement)
        full_content_parts: list[str] = []

        try:
            async for token in ollama.generate_stream(
                prompt=user_prompt,
                model=model,
                system=system_prompt,
            ):
                full_content_parts.append(token)
                yield f"data: {_encode_token(token)}\n\n"

            # Save with an independent session — never blocks the stream
            full_content = "".join(full_content_parts)
            await self._save_artifact(
                project_id, artifact_type, full_content, model, user_prompt
            )

            if send_done:
                yield "data: [DONE]\n\n"

        except ConnectionError as e:
            yield f"data: [ERROR] {str(e)}\n\n"
        except ValueError as e:
            yield f"data: [ERROR] {str(e)}\n\n"
        except Exception as e:
            if full_content_parts:
                partial = "".join(full_content_parts)
                await self._save_artifact(
                    project_id, artifact_type,
                    partial + "\n\n---\n*Generation interrupted*",
                    model, user_prompt
                )
            yield f"data: [ERROR] Unexpected error: {str(e)}\n\n"

    async def _save_artifact(
        self,
        project_id: str,
        artifact_type: str,
        content: str,
        model: str,
        prompt_used: str,
    ) -> None:
        """
        Save artifact using a fresh independent DB session.
        This avoids SQLite lock contention with the open streaming session.
        """
        async with AsyncSessionLocal() as session:
            # Delete existing artifact of same type (upsert pattern)
            result = await session.execute(
                select(Artifact).where(
                    Artifact.project_id == project_id,
                    Artifact.type == artifact_type,
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                await session.delete(existing)
                await session.flush()

            artifact = Artifact(
                id=str(uuid.uuid4()),
                project_id=project_id,
                type=artifact_type,
                content=content,
                model=model,
                prompt_used=prompt_used[:2000] if prompt_used else None,
            )
            session.add(artifact)
            await session.commit()

    async def list_artifacts(self, db: AsyncSession, project_id: str) -> list[Artifact]:
        result = await db.execute(
            select(Artifact)
            .where(Artifact.project_id == project_id)
            .order_by(Artifact.created_at)
        )
        return list(result.scalars().all())


generation_service = GenerationService()