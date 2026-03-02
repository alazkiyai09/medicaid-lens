"""Shared test fixtures for MedicaidLens API tests.

Generates synthetic data and loads it into a test DuckDB instance.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api.database import Database


@pytest.fixture(scope="session")
def data_dir() -> Path:
    """Path to processed data directory."""
    d = PROJECT_ROOT / "data" / "processed"
    if not d.exists() or not list(d.glob("*.parquet")):
        pytest.skip("No parquet data found. Run: python pipeline/generate_synthetic_data.py")
    return d


@pytest.fixture(scope="session")
def db(data_dir: Path) -> Database:
    """Session-scoped Database loaded with synthetic data."""
    database = Database()
    database.load_parquet_files(data_dir)
    return database


@pytest.fixture(scope="session")
def client(db: Database) -> TestClient:
    """FastAPI TestClient with pre-loaded database."""
    # Override the global database singleton
    import api.database as db_module
    db_module._db = db

    from api.main import app
    return TestClient(app)
