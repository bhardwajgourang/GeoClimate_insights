# backend/app/services/embeddings.py
import os
from app.config import settings

# Minimal wrapper so callers don't need to import openai directly.
try:
    import openai
    openai.api_key = settings.OPENAI_API_KEY
except Exception:
    openai = None

def get_embedding(text: str, model: str = "text-embedding-3-small"):
    """
    Return embedding as list[float]. Requires OPENAI_API_KEY in env.
    If not configured, raises RuntimeError.
    """
    if openai is None:
        raise RuntimeError("openai package not available or OPENAI_API_KEY not set")
    resp = openai.Embedding.create(input=text, model=model)
    emb = resp["data"][0]["embedding"]
    return emb
