"""app/routers/export.py — Markdown and ZIP export endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.export_service import export_service
from app.services.project_service import project_service

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("/{project_id}/markdown")
async def export_markdown(project_id: str, db: AsyncSession = Depends(get_db)):
    """Download full spec as a single Markdown file."""
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    content = await export_service.export_markdown(db, project)
    filename = f"{project.name.lower().replace(' ', '-')}-spec.md"

    return Response(
        content=content.encode("utf-8"),
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{project_id}/zip")
async def export_zip(project_id: str, db: AsyncSession = Depends(get_db)):
    """Download all artifacts as a ZIP archive."""
    project = await project_service.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    zip_bytes = await export_service.export_zip(db, project)
    filename = f"{project.name.lower().replace(' ', '-')}-specforge.zip"

    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
