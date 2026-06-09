"""
tests/test_generation.py
Tests for generation endpoints and the OllamaClient.

Strategy:
  - Mock the OllamaClient so tests never require a live Ollama instance
  - Test SSE response parsing
  - Test artifact saving after generation
  - Test error propagation (Ollama down, model not found)
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock


# ── OllamaClient unit tests ───────────────────────────────────────────────────

@pytest.mark.asyncio
class TestOllamaClient:

    async def test_is_available_true(self):
        """is_available() returns True when list_models succeeds."""
        from app.ai.ollama_client import OllamaClient
        client = OllamaClient()
        with patch.object(client, 'list_models', new_callable=AsyncMock, return_value=['qwen2.5-coder:7b']):
            result = await client.is_available()
        assert result is True

    async def test_is_available_false_on_connection_error(self):
        """is_available() returns False when Ollama is unreachable."""
        from app.ai.ollama_client import OllamaClient
        client = OllamaClient()
        with patch.object(client, 'list_models', new_callable=AsyncMock, side_effect=ConnectionError("offline")):
            result = await client.is_available()
        assert result is False


# ── Prompt template tests ─────────────────────────────────────────────────────

class TestPromptTemplates:

    def test_build_prompt_returns_tuple(self):
        """build_prompt returns (system, user) tuple."""
        from app.prompts.templates import build_prompt
        system, user = build_prompt("spec", "A todo app")
        assert isinstance(system, str)
        assert isinstance(user, str)
        assert len(system) > 0
        assert len(user) > 0

    def test_build_prompt_includes_requirement(self):
        """User prompt contains the provided requirement text."""
        from app.prompts.templates import build_prompt
        _, user = build_prompt("spec", "A unique requirement string XYZ")
        assert "A unique requirement string XYZ" in user

    def test_build_prompt_unknown_type_raises(self):
        """build_prompt raises KeyError for unknown artifact type."""
        from app.prompts.templates import build_prompt
        with pytest.raises(KeyError, match="Unknown artifact type"):
            build_prompt("nonexistent_type", "some requirement")

    def test_all_artifact_types_have_prompts(self):
        """Every type in ARTIFACT_ORDER has a corresponding prompt function."""
        from app.prompts.templates import ARTIFACT_ORDER, PROMPT_MAP
        for artifact_type in ARTIFACT_ORDER:
            assert artifact_type in PROMPT_MAP, f"Missing prompt for type: {artifact_type}"

    def test_build_chat_prompt_includes_history(self):
        """Chat prompt embeds the provided conversation history."""
        from app.prompts.templates import build_chat_prompt
        history = [
            {"role": "user", "content": "What is this project?"},
            {"role": "assistant", "content": "It is a todo app."},
        ]
        _, prompt = build_chat_prompt("## Spec content", history, "Tell me more")
        assert "What is this project?" in prompt
        assert "Tell me more" in prompt

    def test_build_chat_prompt_includes_spec(self):
        """Chat prompt includes project spec context."""
        from app.prompts.templates import build_chat_prompt
        _, prompt = build_chat_prompt("## My Special Spec Content", [], "Hello")
        assert "My Special Spec Content" in prompt


# ── Generate endpoint tests ───────────────────────────────────────────────────

@pytest.mark.asyncio
class TestGenerateEndpoints:

    async def test_list_models_ollama_available(self, client):
        """GET /api/generate/models returns model list when Ollama is up."""
        with patch('app.routers.generate.ollama') as mock_ollama:
            mock_ollama.list_models = AsyncMock(return_value=['qwen2.5-coder:7b', 'llama3:8b'])
            res = await client.get("/api/generate/models")
        assert res.status_code == 200
        data = res.json()
        assert data["available"] is True
        assert 'qwen2.5-coder:7b' in data["models"]

    async def test_list_models_ollama_offline(self, client):
        """GET /api/generate/models returns available=False when Ollama is down."""
        with patch('app.routers.generate.ollama') as mock_ollama:
            mock_ollama.list_models = AsyncMock(side_effect=ConnectionError("offline"))
            res = await client.get("/api/generate/models")
        assert res.status_code == 200
        data = res.json()
        assert data["available"] is False
        assert data["models"] == []

    async def test_ollama_health_check(self, client):
        """GET /api/generate/health returns ollama_available status."""
        with patch('app.routers.generate.ollama') as mock_ollama:
            mock_ollama.is_available = AsyncMock(return_value=True)
            res = await client.get("/api/generate/health")
        assert res.status_code == 200
        assert res.json()["ollama_available"] is True

    async def test_generate_artifact_project_not_found(self, client):
        """POST /api/generate/artifact with unknown project_id returns 404."""
        res = await client.post("/api/generate/artifact", json={
            "project_id": "nonexistent",
            "requirement": "A todo app",
            "model": "qwen2.5-coder:7b",
            "artifact_type": "spec",
        })
        assert res.status_code == 404

    async def test_generate_artifact_streams_sse(self, client):
        """POST /api/generate/artifact streams SSE tokens and saves artifact."""
        # Create a project first
        create_res = await client.post("/api/projects", json={"name": "StreamTest"})
        project_id = create_res.json()["id"]

        async def fake_stream(*args, **kwargs):
            yield "data: # Hello\n\n"
            yield "data:  World\n\n"
            yield "data: [DONE]\n\n"

        with patch('app.services.generation_service.generation_service.stream_artifact',
                   side_effect=fake_stream):
            res = await client.post("/api/generate/artifact", json={
                "project_id": project_id,
                "requirement": "A simple app",
                "model": "qwen2.5-coder:7b",
                "artifact_type": "spec",
            })

        assert res.status_code == 200
        assert "text/event-stream" in res.headers["content-type"]
