# backend/app/main.py
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import stations, climatology, ai_summary, forecast
from app.db import init_db
import asyncio

app = FastAPI(title="ClimaCast Backend")

# CORS for local frontend dev; adjust origins in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stations.router)
app.include_router(climatology.router)
app.include_router(ai_summary.router)
app.include_router(forecast.router)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.on_event("startup")
async def startup_event():
    # Ensure DB schema exists - run DDL (idempotent)
    # If init_db.create_tables is async, await it directly.
    try:
        await init_db.create_tables()
    except AttributeError:
        # Fallback: if init_db exposes a top-level function named `create_tables_async` or similar,
        # we attempt to call it. Otherwise, run the script as a subprocess (safe fallback).
        import importlib, subprocess, sys
        importlib.reload(init_db)
        if hasattr(init_db, "create_tables"):
            await init_db.create_tables()
        else:
            # fallback: run the script file directly (synchronous)
            subprocess.run([sys.executable, "app/db/init_db.py"], check=True)
