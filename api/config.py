"""MedicaidLens API configuration."""

from __future__ import annotations

import os
from pathlib import Path


# Project root = directory containing this package's parent
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = Path(os.getenv(
    "MEDICAIDLENS_DATA_DIR",
    str(PROJECT_ROOT / "data" / "processed"),
))

CORS_ORIGINS = os.getenv("MEDICAIDLENS_CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

RATE_LIMIT_DEFAULT = os.getenv("MEDICAIDLENS_RATE_LIMIT", "60/minute")
RATE_LIMIT_SEARCH = os.getenv("MEDICAIDLENS_RATE_LIMIT_SEARCH", "30/minute")
RATE_LIMIT_EXPORT = os.getenv("MEDICAIDLENS_RATE_LIMIT_EXPORT", "5/minute")

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
