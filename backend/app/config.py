# backend/app/config.py
"""
Compatibility wrapper for Pydantic settings.

Pydantic v2.12 moved BaseSettings to the separate package `pydantic-settings`.
This file tries to use the new package when needed while remaining compatible
with older Pydantic versions.
"""
from typing import Optional
import os

# Try to import BaseSettings in a robust way that handles pydantic v2.12+
try:
    import pydantic as _pydantic

    try:
        # Attempt to get BaseSettings from pydantic (older versions)
        BaseSettings = _pydantic.BaseSettings  # may raise PydanticImportError on v2.12+
        Field = _pydantic.Field
    except Exception:
        # If that fails (v2.12+), import from pydantic-settings package
        from pydantic_settings import BaseSettings  # type: ignore
        # Field still lives in pydantic
        from pydantic import Field  # type: ignore
except Exception:
    # Very fallback: try importing directly from pydantic-settings and pydantic
    from pydantic_settings import BaseSettings  # type: ignore
    from pydantic import Field  # type: ignore


class Settings(BaseSettings):
    ENV: str = Field("development", env="ENV")
    DATABASE_URL: str = Field("postgresql://postgres:postgres@localhost:5432/climacast", env="DATABASE_URL")
    OPENAI_API_KEY: Optional[str] = Field(None, env="OPENAI_API_KEY")
    GEMINI_API_KEY: Optional[str] = Field(None, env="GEMINI_API_KEY")
    VECTOR_DB_API_KEY: Optional[str] = Field(None, env="VECTOR_DB_API_KEY")
    HOST: str = Field("0.0.0.0", env="HOST")
    PORT: int = Field(8000, env="PORT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
