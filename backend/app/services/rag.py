# backend/app/services/rag.py
from app.db import crud
from app.services.embeddings import get_embedding
from typing import List, Dict, Any
import json
from app.config import settings

# For LLM calls, we'll provide a simple wrapper using OpenAI Chat completions (or similar).
try:
    import openai
    openai.api_key = settings.OPENAI_API_KEY
except Exception:
    openai = None

def build_context_from_climatology(rows: List[Dict[str, Any]]):
    """
    rows: list of dict with keys month, variable, value
    returns a string context that LLM can use.
    """
    by_var = {}
    for r in rows:
        var = r["variable"]
        by_var.setdefault(var, {})[int(r["month"])] = r["value"]
    parts = []
    for var, mvals in by_var.items():
        parts.append(f"Variable: {var}")
        for m in range(1,13):
            v = mvals.get(m, "NA")
            parts.append(f"  month {m}: {v}")
    return "\n".join(parts)

def call_llm_with_context(prompt: str, max_tokens: int = 256):
    if openai is None:
        raise RuntimeError("OpenAI not configured. Set OPENAI_API_KEY.")
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # replace with a model you have access to / prefer
        messages=[{"role":"system","content":"You are a factual climate assistant."},
                  {"role":"user","content":prompt}],
        max_tokens=max_tokens,
        temperature=0.0
    )
    return resp.choices[0].message.content

async def rag_answer_for_station(station_id: int, user_question: str):
    # 1) read climatology rows for station
    rows = await crud.get_climatology_for_station(station_id)
    context = build_context_from_climatology(rows)
    prompt = (
        "You are a climate assistant that MUST use the context below. "
        "Context is monthly climatology (month=1..12). Answer concisely.\n\n"
        f"CONTEXT:\n{context}\n\nQUESTION:\n{user_question}\n\n"
        "Give a short answer and list which variables/months you used."
    )
    answer = call_llm_with_context(prompt)
    return {"answer": answer, "used_context_len": len(context)}
