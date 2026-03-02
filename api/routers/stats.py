"""National statistics endpoints.

GET /overview — national summary
GET /yearly — yearly spending breakdown
"""

from __future__ import annotations

from fastapi import APIRouter

from api.cache import get_overview_cached, get_yearly_spending_cached
from api.database import get_database
from api.models.schemas import OverviewStats, YearlySpending

router = APIRouter()


@router.get("/overview", response_model=OverviewStats)
async def get_overview() -> OverviewStats:
    """National summary statistics."""
    db = get_database()
    data = get_overview_cached(id(db), db)
    return OverviewStats(**data)


@router.get("/yearly")
async def get_yearly_spending():
    """Yearly spending breakdown."""
    db = get_database()
    data = get_yearly_spending_cached(id(db), db)
    return [YearlySpending(**d) for d in data]
