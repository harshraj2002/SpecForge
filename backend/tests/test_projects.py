"""
tests/test_projects.py
Tests for the /api/projects CRUD endpoints.

Coverage:
  - Happy path: create, list, get, update, delete
  - Edge cases: empty name, missing project, update partial fields
  - Error cases: 404 on unknown ID
"""
import pytest


@pytest.mark.asyncio
class TestProjectCRUD:

    async def test_list_projects_empty(self, client):
        """GET /api/projects returns empty list when no projects exist."""
        res = await client.get("/api/projects")
        assert res.status_code == 200
        assert res.json() == []

    async def test_create_project_success(self, client):
        """POST /api/projects creates a project and returns it."""
        payload = {"name": "My App", "model": "qwen2.5-coder:7b"}
        res = await client.post("/api/projects", json=payload)
        assert res.status_code == 201
        data = res.json()
        assert data["name"] == "My App"
        assert data["model"] == "qwen2.5-coder:7b"
        assert "id" in data
        assert "created_at" in data

    async def test_create_project_empty_name_rejected(self, client):
        """POST /api/projects with empty name returns 422."""
        res = await client.post("/api/projects", json={"name": ""})
        assert res.status_code == 422

    async def test_create_project_missing_name_rejected(self, client):
        """POST /api/projects with no name field returns 422."""
        res = await client.post("/api/projects", json={"model": "llama3"})
        assert res.status_code == 422

    async def test_list_projects_returns_all(self, client):
        """GET /api/projects returns all created projects, newest first."""
        await client.post("/api/projects", json={"name": "Project A"})
        await client.post("/api/projects", json={"name": "Project B"})
        res = await client.get("/api/projects")
        assert res.status_code == 200
        names = [p["name"] for p in res.json()]
        assert "Project A" in names
        assert "Project B" in names
        assert len(names) == 2

    async def test_get_project_by_id(self, client):
        """GET /api/projects/{id} returns the correct project."""
        create_res = await client.post("/api/projects", json={"name": "FindMe"})
        project_id = create_res.json()["id"]

        res = await client.get(f"/api/projects/{project_id}")
        assert res.status_code == 200
        assert res.json()["name"] == "FindMe"

    async def test_get_project_not_found(self, client):
        """GET /api/projects/{unknown_id} returns 404."""
        res = await client.get("/api/projects/nonexistent-uuid")
        assert res.status_code == 404
        assert "not found" in res.json()["detail"].lower()

    async def test_update_project_name(self, client):
        """PUT /api/projects/{id} updates project name."""
        create_res = await client.post("/api/projects", json={"name": "Old Name"})
        project_id = create_res.json()["id"]

        res = await client.put(f"/api/projects/{project_id}", json={"name": "New Name"})
        assert res.status_code == 200
        assert res.json()["name"] == "New Name"

    async def test_update_project_partial(self, client):
        """PUT with only model field leaves name unchanged."""
        create_res = await client.post("/api/projects", json={"name": "Keep This Name"})
        project_id = create_res.json()["id"]

        res = await client.put(f"/api/projects/{project_id}", json={"model": "deepseek-coder:6.7b"})
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == "Keep This Name"
        assert data["model"] == "deepseek-coder:6.7b"

    async def test_delete_project(self, client):
        """DELETE /api/projects/{id} removes the project."""
        create_res = await client.post("/api/projects", json={"name": "ToDelete"})
        project_id = create_res.json()["id"]

        res = await client.delete(f"/api/projects/{project_id}")
        assert res.status_code == 204

        # Verify it's gone
        get_res = await client.get(f"/api/projects/{project_id}")
        assert get_res.status_code == 404

    async def test_delete_project_not_found(self, client):
        """DELETE /api/projects/{unknown_id} returns 404."""
        res = await client.delete("/api/projects/does-not-exist")
        assert res.status_code == 404

    async def test_delete_project_cascades_artifacts(self, client, db_session):
        """Deleting a project removes its artifacts (cascade)."""
        from app.models.artifact import Artifact
        from sqlalchemy import select

        create_res = await client.post("/api/projects", json={"name": "WithArtifacts"})
        project_id = create_res.json()["id"]

        # Manually insert an artifact
        artifact = Artifact(
            id="test-art-1",
            project_id=project_id,
            type="spec",
            content="# Test spec",
            model="qwen2.5-coder:7b",
        )
        db_session.add(artifact)
        await db_session.commit()

        # Delete the project
        await client.delete(f"/api/projects/{project_id}")

        # Artifact should be gone
        result = await db_session.execute(
            select(Artifact).where(Artifact.project_id == project_id)
        )
        assert result.scalar_one_or_none() is None
