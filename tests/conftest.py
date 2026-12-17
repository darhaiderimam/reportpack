from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.paths import EXAMPLES_DIR, ROOT_DIR


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def sample_csv() -> Path:
    path = EXAMPLES_DIR / "sample_meta_export.csv"
    assert path.is_file(), f"Missing sample CSV at {path}"
    return path


@pytest.fixture
def root() -> Path:
    return ROOT_DIR
