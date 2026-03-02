"""Procedure code endpoints.

GET / — list all codes
GET /{code} — code statistics
GET /{code}/distribution — percentile distribution
GET /{code}/top-providers — top providers for this code
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from api.cache import get_all_codes_cached, get_code_stats_cached
from api.database import get_database
from api.models.schemas import CodeDistribution, CodeStats, CodeTopProvider

router = APIRouter()


@router.get("", summary="List all procedure codes")
async def list_codes():
    """All procedure codes with basic statistics."""
    db = get_database()
    return get_all_codes_cached(id(db), db)


@router.get("/{hcpcs_code}", response_model=CodeStats)
async def get_code_stats(hcpcs_code: str) -> CodeStats:
    """National statistics for a procedure code."""
    db = get_database()
    data = get_code_stats_cached(id(db), db, hcpcs_code.upper())
    if data is None:
        raise HTTPException(status_code=404, detail=f"Code {hcpcs_code} not found")
    return CodeStats(**data)


@router.get("/{hcpcs_code}/distribution", response_model=CodeDistribution)
async def get_code_distribution(hcpcs_code: str) -> CodeDistribution:
    """Percentile distribution for a code's cost per claim."""
    db = get_database()
    data = db.get_code_distribution(hcpcs_code.upper())
    if data is None:
        raise HTTPException(status_code=404, detail=f"Code {hcpcs_code} not found")
    return CodeDistribution(**data)


@router.get("/{hcpcs_code}/top-providers")
async def get_code_top_providers(
    hcpcs_code: str,
    limit: int = Query(20, ge=1, le=100),
):
    """Top providers for a specific code by spending."""
    db = get_database()
    results = db.get_code_top_providers(hcpcs_code.upper(), limit=limit)
    return [CodeTopProvider(**r) for r in results]
