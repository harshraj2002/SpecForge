"""app/routers/chat.py — Chat endpoints with SSE streaming"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse
from app.services.chat_service import chat_service
from app.services.project_service import project_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/{project_id}", response_model=list[ChatMessageResponse])
async def get_chat_history(project_id: str, db: AsyncSession = Depends(get_db)):
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return await chat_service.get_history(db, project_id)


@router.post("/{project_id}")
async def send_message(
    project_id: str,
    message: ChatMessageCreate,
    db: AsyncSession = Depends(get_db),
):
    """Send a chat message and stream the AI response."""
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return StreamingResponse(
        chat_service.stream_response(
            db=db,
            project_id=project_id,
            user_message=message.content,
            model=project.model,
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.delete("/{project_id}", status_code=204)
async def clear_chat(project_id: str, db: AsyncSession = Depends(get_db)):
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    await chat_service.clear_history(db, project_id)
