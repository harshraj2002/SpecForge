"""
app/routers/generate.py — AI generation endpoints (Server-Sent Events streaming).

SSE protocol used here:
  Token:       "data: <base64-encoded-token>\n\n"
  Type marker: "data: [TYPE:spec]\n\n"
  Done:        "data: [DONE]\n\n"
  Error:       "data: [ERROR] message\n\n"

FIX: multi_stream no longer delegates [DONE] to stream_artifact per-artifact
(send_done=False). It emits a single [DONE] only at the very end, so the
frontend does not stop after the first artifact completes.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.ollama_client import ollama
from app.database import get_db
from app.prompts.templates import ARTIFACT_ORDER
from app.schemas.chat import GenerateRequest
from app.services.generation_service import generation_service
from app.services.project_service import project_service

router = APIRouter(prefix="/api/generate", tags=["generate"])


@router.get("/models")
async def list_models():
    try:
        models = await ollama.list_models()
        return {"models": models, "available": True}
    except Exception as e:
        return {"models": [], "available": False, "error": str(e)}


@router.get("/health")
async def ollama_health():
    available = await ollama.is_available()
    return {"ollama_available": available}


@router.post("/artifact")
async def generate_artifact(
    request: GenerateRequest, db: AsyncSession = Depends(get_db)
):
    """Stream a single artifact type (SSE, base64-encoded tokens)."""
    project = await project_service.get_project(db, request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    artifact_type = request.artifact_type or "spec"

    return StreamingResponse(
        generation_service.stream_artifact(
            db=db,
            project_id=request.project_id,
            requirement=request.requirement,
            artifact_type=artifact_type,
            model=request.model,
            send_done=True,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.post("/all")
async def generate_all_artifacts(
    request: GenerateRequest, db: AsyncSession = Depends(get_db)
):
    """
    Stream all 9 artifact types sequentially (SSE).

    Protocol per artifact:
      1. "data: [TYPE:<type>]\\n\\n"   — signals frontend which tab is active
      2. "data: <base64token>\\n\\n"   — content tokens (many)
      3. (next artifact starts — no intermediate DONE)
    Final:
      "data: [DONE]\\n\\n"            — sent once after ALL artifacts complete
    """
    project = await project_service.get_project(db, request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    async def multi_stream():
        for artifact_type in ARTIFACT_ORDER:
            # Tell the frontend which tab to switch to
            yield f"data: [TYPE:{artifact_type}]\n\n"

            # send_done=False — suppress per-artifact [DONE] so the frontend
            # does NOT stop reading after the first artifact
            async for chunk in generation_service.stream_artifact(
                db=db,
                project_id=request.project_id,
                requirement=request.requirement,
                artifact_type=artifact_type,
                model=request.model,
                send_done=False,
            ):
                # Forward tokens and errors; [DONE] won't appear (send_done=False)
                yield chunk

        # Single [DONE] after all artifacts are complete
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        multi_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
