"""LRU cache wrappers for static queries.

National overview, state summaries, and code benchmarks are computed from
pre-computed data that doesn't change until the next pipeline run. We cache
them aggressively to avoid re-executing the same DuckDB queries.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from api.database import Database


@lru_cache(maxsize=1)
def get_overview_cached(db_id: int, db: Database) -> dict:
    """Cached national overview stats. db_id forces cache invalidation."""
    return db.get_overview()


@lru_cache(maxsize=60)
def get_state_summary_cached(db_id: int, db: Database, state_code: str) -> dict | None:
    return db.get_state_summary(state_code)


@lru_cache(maxsize=200)
def get_code_stats_cached(db_id: int, db: Database, hcpcs_code: str) -> dict | None:
    return db.get_code_stats(hcpcs_code)


@lru_cache(maxsize=1)
def get_yearly_spending_cached(db_id: int, db: Database) -> list[dict]:
    return db.get_yearly_spending()


@lru_cache(maxsize=1)
def get_all_states_cached(db_id: int, db: Database) -> list[dict]:
    return db.get_all_states()


@lru_cache(maxsize=1)
def get_all_codes_cached(db_id: int, db: Database) -> list[dict]:
    return db.get_all_codes()
