"""
app/ai/ollama_client.py
Async HTTP client for the Ollama local API.

Ollama API reference:
  POST http://localhost:11434/api/generate
  POST http://localhost:11434/api/chat  (for conversation mode)
  GET  http://localhost:11434/api/tags  (list installed models)

Streaming works by reading newline-delimited JSON from the response body.
Each line is a JSON object: {"model": "...", "response": "token", "done": false}
"""
import json
from typing import AsyncGenerator

import httpx

from app.config import settings


class OllamaClient:
    """
    Thin async wrapper around the Ollama HTTP API.
    Supports both streaming and non-streaming generation.
    """

    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or settings.ollama_base_url
        # Timeout: connect fast, but allow long generation times
        self._timeout = httpx.Timeout(10.0, read=settings.ollama_timeout)

    # ------------------------------------------------------------------
    # Model management
    # ------------------------------------------------------------------

    async def list_models(self) -> list[str]:
        """Return list of model names installed in Ollama."""
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                resp = await client.get(f"{self.base_url}/api/tags")
                resp.raise_for_status()
                data = resp.json()
                return [m["name"] for m in data.get("models", [])]
            except httpx.ConnectError:
                raise ConnectionError(
                    "Cannot connect to Ollama. "
                    "Make sure Ollama is running: `ollama serve`"
                )

    async def is_available(self) -> bool:
        """Quick health check — True if Ollama is reachable."""
        try:
            await self.list_models()
            return True
        except Exception:
            return False

    # ------------------------------------------------------------------
    # Streaming generation
    # ------------------------------------------------------------------

    async def generate_stream(
        self,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        options: dict | None = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream tokens from Ollama one by one.

        Yields individual text tokens as strings.
        Raises ConnectionError if Ollama is unreachable.
        Raises ValueError if the model is not found.

        Usage:
            async for token in client.generate_stream(prompt, model="qwen2.5-coder:7b"):
                print(token, end="", flush=True)
        """
        model = model or settings.ollama_default_model

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": options or {"num_predict": settings.max_tokens},
        }
        if system:
            payload["system"] = system

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/api/generate",
                    json=payload,
                ) as response:
                    if response.status_code == 404:
                        raise ValueError(
                            f"Model '{model}' not found in Ollama. "
                            f"Run: `ollama pull {model}`"
                        )
                    response.raise_for_status()

                    # Each line is a JSON chunk: {"response": "token", "done": false}
                    async for line in response.aiter_lines():
                        if not line.strip():
                            continue
                        try:
                            chunk = json.loads(line)
                            token = chunk.get("response", "")
                            if token:
                                yield token
                            if chunk.get("done", False):
                                break
                        except json.JSONDecodeError:
                            # Skip malformed lines
                            continue

            except httpx.ConnectError:
                raise ConnectionError(
                    "Cannot connect to Ollama at "
                    f"{self.base_url}. Is it running?"
                )

    # ------------------------------------------------------------------
    # Non-streaming (full response at once)
    # ------------------------------------------------------------------

    async def generate(
        self,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
    ) -> str:
        """Collect the full streamed response and return as a single string."""
        parts: list[str] = []
        async for token in self.generate_stream(prompt, model=model, system=system):
            parts.append(token)
        return "".join(parts)


# Module-level singleton — import and use directly
ollama = OllamaClient()
