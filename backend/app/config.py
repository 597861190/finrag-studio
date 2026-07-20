"""应用配置."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _get_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(slots=True)
class Settings:
    """运行时配置."""

    app_name: str = os.getenv("APP_NAME", "FinRAG Studio Backend")
    app_env: str = os.getenv("APP_ENV", "development")
    api_prefix: str = os.getenv("API_PREFIX", "/api")
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    cors_origins: list[str] = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    )
    embedding_provider: str = os.getenv("EMBEDDING_PROVIDER", "hash")
    embedding_dimension: int = int(os.getenv("EMBEDDING_DIMENSION", "128"))
    retrieval_top_k: int = int(os.getenv("RETRIEVAL_TOP_K", "8"))
    rerank_top_k: int = int(os.getenv("RERANK_TOP_K", "5"))
    context_max_chunks: int = int(os.getenv("CONTEXT_MAX_CHUNKS", "4"))
    context_max_chars: int = int(os.getenv("CONTEXT_MAX_CHARS", "2400"))
    llm_provider: str = os.getenv("LLM_PROVIDER", "mock")
    llm_model: str = os.getenv("LLM_MODEL", "mock-finrag")
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    enable_sample_kb: bool = _get_bool("ENABLE_SAMPLE_KB", True)
    max_upload_size_mb: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "20"))
    evaluation_store_path: str = os.getenv(
        "EVALUATION_STORE_PATH",
        str(Path(__file__).resolve().parents[1] / "data" / "evaluation_store.json"),
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """返回单例配置."""

    return Settings()
