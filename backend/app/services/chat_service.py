"""
app/services/chat_service.py

FIX: Same independent-session pattern as generation_service.
     Chat inserts (user message, assistant message) now use fresh sessions
     so they never contend with the open StreamingResponse session.
"""
import uuid
import base64
from typing import AsyncGenerator

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.ollama_client import ollama
from app.database import AsyncSessionLocal
from app.models.artifact import Artifact
from app.models.chat_message import ChatMessage
from app.prompts.templates import build_chat_prompt


def _encode_token(token: str) -> str:
    return base64.b64encode(token.encode("utf-8")).decode("ascii")


class ChatService:

    async def get_history(self, db: AsyncSession, project_id: str) -> list[ChatMessage]:
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.project_id == project_id)
            .order_by(ChatMessage.created_at)
        )
        return list(result.scalars().all())

    async def clear_history(self, db: AsyncSession, project_id: str) -> None:
        await db.execute(delete(ChatMessage).where(ChatMessage.project_id == project_id))
        await db.commit()

    async def stream_response(
        self,
        db: AsyncSession,
        project_id: str,
        user_message: str,
        model: str,
    ) -> AsyncGenerator[str, None]:

        # 1. Save user message with independent session
        async with AsyncSessionLocal() as session:
            user_msg = ChatMessage(
                id=str(uuid.uuid4()),
                project_id=project_id,
                role="user",
                content=user_message,
            )
            session.add(user_msg)
            await session.commit()

        # 2. Load history and spec using the request session (read-only, safe)
        history_msgs = await self.get_history(db, project_id)
        history = [{"role": m.role, "content": m.content} for m in history_msgs]

        spec_result = await db.execute(
            select(Artifact).where(
                Artifact.project_id == project_id,
                Artifact.type == "spec",
            )
        )
        spec_artifact = spec_result.scalar_one_or_none()
        spec_content = spec_artifact.content if spec_artifact else ""

        # 3. Build prompt
        system_prompt, full_prompt = build_chat_prompt(
            spec_content, history[:-1], user_message
        )

        # 4. Stream tokens
        response_parts: list[str] = []
        try:
            async for token in ollama.generate_stream(
                prompt=full_prompt,
                model=model,
                system=system_prompt,
            ):
                response_parts.append(token)
                yield f"data: {_encode_token(token)}\n\n"

            # 5. Save assistant message with independent session
            assistant_content = "".join(response_parts)
            async with AsyncSessionLocal() as session:
                assistant_msg = ChatMessage(
                    id=str(uuid.uuid4()),
                    project_id=project_id,
                    role="assistant",
                    content=assistant_content,
                )
                session.add(assistant_msg)
                await session.commit()

            yield "data: [DONE]\n\n"

        except Exception as e:
            yield f"data: [ERROR] {str(e)}\n\n"


chat_service = ChatService()