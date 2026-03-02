"""Watchlist endpoint.

GET / — flagged providers (risk >= 50) with optional filters
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from api.database import get_database
from api.models.schemas import ProviderSummary, WatchlistResponse

router = APIRouter()


@router.get("", response_model=WatchlistResponse)
async def get_watchlist(
    risk_level: str | None = Query(None, description="Filter: CRITICAL, HIGH, or MEDIUM"),
    state: str | None = Query(None, description="Filter by state code"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
) -> WatchlistResponse:
    """Browse all flagged providers, sorted by risk score."""
    db = get_database()
    results, total = db.get_watchlist(
        risk_level=risk_level, state=state,
        limit=limit, offset=offset,
    )

    providers = [
        ProviderSummary(
            npi=r["npi"],
            provider_name=r.get("provider_name", ""),
            state=r.get("state", ""),
            specialty=r.get("taxonomy_desc", ""),
            risk_score=r.get("risk_score", 0),
            risk_level=r.get("risk_level", "MINIMAL"),
            stat_flag_count=r.get("stat_flag_count", 0),
            total_paid=r.get("total_paid", 0),
        )
        for r in results
    ]

    return WatchlistResponse(total=total, offset=offset, limit=limit, providers=providers)
