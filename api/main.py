"""MedicaidLens FastAPI application.

Open API for exploring $1.09T in Medicaid spending and
AI-generated fraud risk scores across 617,503 providers.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.config import CORS_ORIGINS
from api.database import Database, get_database
from api.routers import codes, export, providers, states, stats, watchlist

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load DuckDB with pre-computed data at startup."""
    logging.basicConfig(level=logging.INFO)
    logger.info("Starting MedicaidLens API...")
    db = get_database()
    logger.info("Database ready.")
    yield
    logger.info("Shutting down MedicaidLens API...")


app = FastAPI(
    title="MedicaidLens API",
    description=(
        "Open API for exploring $1.09T in Medicaid spending and "
        "AI-generated fraud risk scores across 617,503 providers. "
        "Full documentation at /docs."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Register routers
app.include_router(providers.router, prefix="/api/v1/providers", tags=["Providers"])
app.include_router(codes.router, prefix="/api/v1/codes", tags=["Procedure Codes"])
app.include_router(states.router, prefix="/api/v1/states", tags=["States"])
app.include_router(watchlist.router, prefix="/api/v1/watchlist", tags=["Watchlist"])
app.include_router(stats.router, prefix="/api/v1/stats", tags=["Statistics"])
app.include_router(export.router, prefix="/api/v1/export", tags=["Export"])


from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

@app.get("/health")
async def health():
    return {"status": "ok"}

# Serve the React Frontend for Hugging Face Spaces Deployment
FRONTEND_DIST = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")

if os.path.exists(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

    @app.get("/{catchall:path}")
    async def serve_react_app(catchall: str):
        # Serve the API docs and endpoints normally (prevent catchall swallow)
        if catchall.startswith("api/") or catchall in ["docs", "redoc", "openapi.json"]:
            raise HTTPException(status_code=404, detail="Not Found")
        
        # Check if the requested file exists in dist (e.g., favicon.ico, images)
        file_path = os.path.join(FRONTEND_DIST, catchall)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
            
        # Otherwise serve index.html for React Router
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
else:
    logger.warning("Frontend dist folder not found. Running in API-only mode.")
