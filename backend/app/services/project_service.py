"""app/services/project_service.py — Project CRUD logic"""
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:

    async def list_projects(self, db: AsyncSession) -> list[Project]:
        result = await db.execute(select(Project).order_by(Project.created_at.desc()))
        return list(result.scalars().all())

    async def get_project(self, db: AsyncSession, project_id: str) -> Project | None:
        result = await db.execute(select(Project).where(Project.id == project_id))
        return result.scalar_one_or_none()

    async def create_project(self, db: AsyncSession, data: ProjectCreate) -> Project:
        project = Project(
            id=str(uuid.uuid4()),
            name=data.name,
            description=data.description,
            model=data.model,
        )
        db.add(project)
        await db.commit()
        await db.refresh(project)
        return project

    async def update_project(
        self, db: AsyncSession, project: Project, data: ProjectUpdate
    ) -> Project:
        if data.name is not None:
            project.name = data.name
        if data.description is not None:
            project.description = data.description
        if data.model is not None:
            project.model = data.model
        project.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(project)
        return project

    async def delete_project(self, db: AsyncSession, project: Project) -> None:
        await db.delete(project)
        await db.commit()


project_service = ProjectService()
