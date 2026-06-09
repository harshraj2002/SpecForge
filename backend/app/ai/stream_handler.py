"""
app/ai/stream_handler.py
SSE streaming utilities re-exported for external use.

The actual streaming logic lives in ollama_client.py (generate_stream).
This module re-exports the base64 token encoder used by generation_service
and chat_service so any future handler can import it from one place.
"""
import base64


def encode_token(token: str) -> str:
    """Base64-encode a token so it is safe as a single SSE data line."""
    return base64.b64encode(token.encode("utf-8")).decode("ascii")


def decode_token(b64: str) -> str:
    """Decode a base64-encoded SSE token back to a UTF-8 string."""
    return base64.b64decode(b64.encode("ascii")).decode("utf-8")


def format_sse(payload: str) -> str:
    """Wrap a payload in SSE data frame format."""
    return f"data: {payload}\n\n"


def format_sse_token(token: str) -> str:
    """Encode token and wrap in SSE frame — single call for generation loops."""
    return format_sse(encode_token(token))