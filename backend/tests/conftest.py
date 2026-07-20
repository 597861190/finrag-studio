"""Pytest fixtures."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.config import get_settings


EVALUATION_STORE_PATH = Path("/tmp/finrag-studio-eval-tests/evaluation_store.json")
os.environ.setdefault("EVALUATION_STORE_PATH", str(EVALUATION_STORE_PATH))


@pytest.fixture(autouse=True)
def reset_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
