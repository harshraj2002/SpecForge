"""
tests/test_chat_export.py
Tests for chat history management and export endpoints.
"""
import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
class TestChatEndpoints:

    async def _create_project(self, client, name="Chat Project"):
        res = await client.post("/api/projects", json={"name": name})
        return res.json()["id"]

    async def test_get_chat_history_empty(self, client):
        """GET /api/chat/{id} returns empty list for new project."""
        project_id = await self._create_project(client)
        res = await client.get(f"/api/chat/{project_id}")
        assert res.status_code == 200
        assert res.json() == []

    async def test_get_chat_history_project_not_found(self, client):
        """GET /api/chat/{unknown} returns 404."""
        res = await client.get("/api/chat/nonexistent-id")
        assert res.status_code == 404

    async def test_clear_chat_history(self, client, db_session):
        """DELETE /api/chat/{id} clears all messages."""
        from app.models.chat_message import ChatMessage

        project_id = await self._create_project(client)

        # Add a message directly
        msg = ChatMessage(
            id="msg-1",
            project_id=project_id,
            role="user",
            content="Hello",
        )
        db_session.add(msg)
        await db_session.commit()

        res = await client.delete(f"/api/chat/{project_id}")
        assert res.status_code == 204

        # History should be empty now
        history_res = await client.get(f"/api/chat/{project_id}")
        assert history_res.json() == []

    async def test_send_message_project_not_found(self, client):
        """POST /api/chat/{unknown} returns 404."""
        res = await client.post("/api/chat/nonexistent", json={"content": "Hello"})
        assert res.status_code == 404

    async def test_send_message_empty_content_rejected(self, client):
        """POST /api/chat/{id} with empty content returns 422."""
        project_id = await self._create_project(client)
        res = await client.post(f"/api/chat/{project_id}", json={"content": ""})
        assert res.status_code == 422


@pytest.mark.asyncio
class TestExportEndpoints:

    async def _create_project_with_artifact(self, client, db_session):
        """Helper: create project and inject an artifact."""
        from app.models.artifact import Artifact

        create_res = await client.post("/api/projects", json={"name": "ExportProject"})
        project_id = create_res.json()["id"]

        artifact = Artifact(
            id="export-art-1",
            project_id=project_id,
            type="spec",
            content="# My Spec\n\nThis is the spec content.",
            model="qwen2.5-coder:7b",
        )
        db_session.add(artifact)
        await db_session.commit()
        return project_id

    async def test_export_markdown_returns_md_file(self, client, db_session):
        """GET /api/export/{id}/markdown returns markdown content."""
        project_id = await self._create_project_with_artifact(client, db_session)
        res = await client.get(f"/api/export/{project_id}/markdown")
        assert res.status_code == 200
        assert "text/markdown" in res.headers["content-type"]
        content = res.text
        assert "ExportProject" in content
        assert "My Spec" in content

    async def test_export_markdown_includes_all_artifacts(self, client, db_session):
        """Exported markdown contains all artifact types."""
        from app.models.artifact import Artifact

        create_res = await client.post("/api/projects", json={"name": "MultiArtifact"})
        project_id = create_res.json()["id"]

        for artifact_type in ["spec", "schema", "api"]:
            artifact = Artifact(
                id=f"art-{artifact_type}",
                project_id=project_id,
                type=artifact_type,
                content=f"# {artifact_type.upper()} content",
                model="qwen2.5-coder:7b",
            )
            db_session.add(artifact)
        await db_session.commit()

        res = await client.get(f"/api/export/{project_id}/markdown")
        content = res.text
        assert "SPEC" in content
        assert "SCHEMA" in content
        assert "API" in content

    async def test_export_zip_returns_zip_file(self, client, db_session):
        """GET /api/export/{id}/zip returns a ZIP file."""
        project_id = await self._create_project_with_artifact(client, db_session)
        res = await client.get(f"/api/export/{project_id}/zip")
        assert res.status_code == 200
        assert res.headers["content-type"] == "application/zip"
        # Verify it starts with ZIP magic bytes
        assert res.content[:2] == b'PK'

    async def test_export_project_not_found(self, client):
        """GET /api/export/{unknown}/markdown returns 404."""
        res = await client.get("/api/export/nonexistent/markdown")
        assert res.status_code == 404
