"""State endpoints.

GET / — all state summaries
GET /{state} — single state detail
GET /{state}/providers — flagged providers in state
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from api.cache import get_all_states_cached, get_state_summary_cached
from api.database import get_database
from api.models.schemas import ProviderSummary, StateSummary

router = APIRouter()


@router.get("", summary="All state summaries")
async def list_states():
    """All state/territory summaries for map and comparison."""
    db = get_database()
    data = get_all_states_cached(id(db), db)
    return [StateSummary(**d) for d in data]


@router.get("/{state_code}", response_model=StateSummary)
async def get_state(state_code: str) -> StateSummary:
    """Single state detail."""
    db = get_database()
    data = get_state_summary_cached(id(db), db, state_code.upper())
    if data is None:
        raise HTTPException(status_code=404, detail=f"State {state_code} not found")
    return StateSummary(**data)


@router.get("/{state_code}/providers")
async def get_state_providers(
    state_code: str,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """Flagged providers in a state (risk >= 50)."""
    db = get_database()
    results, total = db.get_state_providers(state_code.upper(), limit=limit, offset=offset)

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

    return {"total": total, "offset": offset, "limit": limit, "providers": providers}
