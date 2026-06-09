"""
app/routers/artifacts.py
Individual artifact fetch and delete endpoints.

These complement the /projects/{id}/artifacts list endpoint
and let the frontend delete a single artifact (e.g. to force regeneration).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.artifact import Artifact, ARTIFACT_TYPES
from app.schemas.artifact import ArtifactResponse
from app.services.project_service import project_service

router = APIRouter(prefix="/api/artifacts", tags=["artifacts"])


@router.get("/{project_id}/{artifact_type}", response_model=ArtifactResponse)
async def get_artifact(
    project_id: str,
    artifact_type: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single artifact by project + type."""
    if artifact_type not in ARTIFACT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid artifact type '{artifact_type}'. Valid: {ARTIFACT_TYPES}",
        )
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(
        select(Artifact).where(
            Artifact.project_id == project_id,
            Artifact.type == artifact_type,
        )
    )
    artifact = result.scalar_one_or_none()
    if not artifact:
        raise HTTPException(
            status_code=404,
            detail=f"Artifact '{artifact_type}' not yet generated for this project",
        )
    return artifact


@router.delete("/{project_id}/{artifact_type}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_artifact(
    project_id: str,
    artifact_type: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a single artifact so it can be regenerated fresh."""
    if artifact_type not in ARTIFACT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid artifact type '{artifact_type}'. Valid: {ARTIFACT_TYPES}",
        )
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(
        select(Artifact).where(
            Artifact.project_id == project_id,
            Artifact.type == artifact_type,
        )
    )
    artifact = result.scalar_one_or_none()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")

    await db.delete(artifact)
    await db.commit()