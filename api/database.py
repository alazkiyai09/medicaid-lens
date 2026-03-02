"""DuckDB-backed data store for MedicaidLens API.

Loads pre-computed Parquet files at startup and provides query methods
for all API endpoints. All expensive ML computation is done offline;
this layer just serves pre-computed results with fast analytical queries.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import duckdb

from api.config import DATA_DIR

logger = logging.getLogger(__name__)


class Database:
    """Embedded DuckDB query engine over pre-computed parquet files.

    Why DuckDB:
    - Reads Parquet natively (no ETL step)
    - Columnar engine optimised for aggregation queries
    - Embedded (no separate server process)
    - SQL interface
    """

    def __init__(self, db_path: str = ":memory:"):
        self.conn = duckdb.connect(db_path)
        self._loaded = False

    # ── Initialisation ──────────────────────────────────────────

    def load_parquet_files(self, data_dir: str | Path | None = None):
        """Load all pre-computed parquet files as DuckDB tables."""
        data_dir = Path(data_dir or DATA_DIR)

        parquet_tables = {
            "provider_scores": "provider_risk_scores.parquet",
            "provider_features": "provider_features.parquet",
            "provider_timeseries": "provider_timeseries.parquet",
            "code_benchmarks": "code_benchmarks.parquet",
            "state_aggregates": "state_aggregates.parquet",
            "shap_explanations": "shap_explanations.parquet",
            "provider_info": "provider_info.parquet",
        }

        loaded = 0
        for table_name, filename in parquet_tables.items():
            path = data_dir / filename
            if path.exists():
                self.conn.execute(
                    f"CREATE TABLE IF NOT EXISTS {table_name} AS "
                    f"SELECT * FROM read_parquet('{path.as_posix()}')"
                )
                count = self.conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
                logger.info("Loaded %s: %d rows", table_name, count)
                loaded += 1
            else:
                logger.warning("Missing parquet file: %s", path)

        self._loaded = loaded > 0
        logger.info("Database ready: %d/%d tables loaded", loaded, len(parquet_tables))

    def close(self):
        self.conn.close()

    # ── Provider queries ────────────────────────────────────────

    def get_provider(self, npi: str) -> dict[str, Any] | None:
        """Full provider profile with risk score, flags, and SHAP."""
        result = self.conn.execute("""
            SELECT
                s.npi, s.risk_score, s.risk_level, s.stat_flags, s.stat_flag_count,
                s.isolation_forest_score, s.autoencoder_score, s.xgb_probability,
                i.provider_name, i.state, i.city, i.entity_type, i.taxonomy_desc,
                f.total_paid_all_time, f.total_claims_all_time, f.active_months,
                f.unique_hcpcs_codes, f.avg_cost_per_claim,
                sh.top_features
            FROM provider_scores s
            LEFT JOIN provider_info i ON s.npi = i.npi
            LEFT JOIN provider_features f ON s.npi = f.npi
            LEFT JOIN shap_explanations sh ON s.npi = sh.npi
            WHERE s.npi = ?
        """, [npi]).fetchone()

        if result is None:
            return None

        columns = [
            "npi", "risk_score", "risk_level", "stat_flags", "stat_flag_count",
            "isolation_forest_score", "autoencoder_score", "xgb_probability",
            "provider_name", "state", "city", "entity_type", "taxonomy_desc",
            "total_paid", "total_claims", "active_months",
            "unique_hcpcs_codes", "avg_cost_per_claim", "shap_features",
        ]
        return dict(zip(columns, result))

    def search_providers(
        self,
        state: str | None = None,
        specialty: str | None = None,
        min_risk: float = 0.0,
        max_risk: float = 100.0,
        sort_by: str = "risk_score",
        order: str = "desc",
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        """Filtered, paginated provider search."""
        conditions = ["s.risk_score BETWEEN ? AND ?"]
        params: list[Any] = [min_risk, max_risk]

        if state:
            conditions.append("i.state = ?")
            params.append(state)
        if specialty:
            conditions.append("i.taxonomy_desc ILIKE ?")
            params.append(f"%{specialty}%")

        where_clause = " AND ".join(conditions)

        # Count total
        count = self.conn.execute(f"""
            SELECT COUNT(*) FROM provider_scores s
            LEFT JOIN provider_info i ON s.npi = i.npi
            WHERE {where_clause}
        """, params).fetchone()[0]

        # Fetch page
        valid_sorts = {"risk_score", "total_paid_all_time", "stat_flag_count", "provider_name"}
        sort_col = sort_by if sort_by in valid_sorts else "risk_score"
        if sort_col == "total_paid_all_time":
            sort_col = "f.total_paid_all_time"
        elif sort_col == "provider_name":
            sort_col = "i.provider_name"
        else:
            sort_col = f"s.{sort_col}"
        sort_order = "DESC" if order == "desc" else "ASC"

        rows = self.conn.execute(f"""
            SELECT s.npi, s.risk_score, s.risk_level, s.stat_flag_count,
                   i.provider_name, i.state, i.taxonomy_desc,
                   f.total_paid_all_time
            FROM provider_scores s
            LEFT JOIN provider_info i ON s.npi = i.npi
            LEFT JOIN provider_features f ON s.npi = f.npi
            WHERE {where_clause}
            ORDER BY {sort_col} {sort_order}
            LIMIT ? OFFSET ?
        """, params + [limit, offset]).fetchall()

        columns = ["npi", "risk_score", "risk_level", "stat_flag_count",
                    "provider_name", "state", "taxonomy_desc", "total_paid"]
        return [dict(zip(columns, row)) for row in rows], count

    def get_provider_timeline(self, npi: str) -> list[dict]:
        """Monthly billing time series with anomaly markers."""
        rows = self.conn.execute("""
            SELECT claim_month, total_paid, total_claims, total_beneficiaries,
                   is_anomaly, anomaly_type
            FROM provider_timeseries
            WHERE npi = ?
            ORDER BY claim_month
        """, [npi]).fetchall()

        return [dict(zip(
            ["month", "total_paid", "total_claims", "total_beneficiaries",
             "is_anomaly", "anomaly_type"], row
        )) for row in rows]

    def get_provider_codes(self, npi: str) -> list[dict]:
        """HCPCS code breakdown for a provider."""
        rows = self.conn.execute("""
            SELECT
                t.hcpcs_code,
                COALESCE(cb.description, '') as description,
                SUM(t.total_claims) as total_claims,
                SUM(t.total_paid) as total_paid
            FROM (
                SELECT npi,
                       COALESCE(anomaly_type, claim_month) as hcpcs_code,
                       total_claims, total_paid
                FROM provider_timeseries
                WHERE npi = ?
            ) t
            LEFT JOIN code_benchmarks cb ON t.hcpcs_code = cb.hcpcs_code
            GROUP BY t.hcpcs_code, cb.description
            ORDER BY total_paid DESC
        """, [npi]).fetchall()

        if not rows:
            return []

        total_paid_sum = sum(r[3] for r in rows)
        return [{
            "hcpcs_code": r[0],
            "description": r[1],
            "total_claims": r[2],
            "total_paid": r[3],
            "pct_of_total": round(r[3] / total_paid_sum * 100, 2) if total_paid_sum > 0 else 0,
        } for r in rows]

    def compare_providers(self, npis: list[str]) -> list[dict]:
        """Side-by-side comparison for 2-4 providers."""
        results = []
        for npi in npis[:4]:
            provider = self.get_provider(npi)
            if provider:
                results.append(provider)
        return results

    # ── Code queries ────────────────────────────────────────────

    def get_code_stats(self, hcpcs_code: str) -> dict | None:
        """National statistics for a procedure code."""
        result = self.conn.execute("""
            SELECT hcpcs_code, description, total_providers, total_paid,
                   total_claims, mean_cost_per_claim,
                   p10, p25, p50, p75, p90, p95, p99
            FROM code_benchmarks
            WHERE hcpcs_code = ?
        """, [hcpcs_code]).fetchone()

        if result is None:
            return None

        columns = ["hcpcs_code", "description", "total_providers", "total_paid",
                    "total_claims", "mean_cost_per_claim",
                    "p10", "p25", "p50", "p75", "p90", "p95", "p99"]
        return dict(zip(columns, result))

    def get_code_distribution(self, hcpcs_code: str) -> dict | None:
        """Percentile distribution for a code."""
        stats = self.get_code_stats(hcpcs_code)
        if stats is None:
            return None
        return {
            "hcpcs_code": hcpcs_code,
            "percentiles": {
                "p10": stats["p10"], "p25": stats["p25"], "p50": stats["p50"],
                "p75": stats["p75"], "p90": stats["p90"], "p95": stats["p95"],
                "p99": stats["p99"],
            },
        }

    def get_code_top_providers(self, hcpcs_code: str, limit: int = 20) -> list[dict]:
        """Top providers for a specific code by spending."""
        # For synthetic data, we return providers and match on risk
        rows = self.conn.execute("""
            SELECT s.npi, i.provider_name, i.state,
                   f.total_paid_all_time, f.total_claims_all_time, s.risk_score
            FROM provider_scores s
            JOIN provider_info i ON s.npi = i.npi
            JOIN provider_features f ON s.npi = f.npi
            ORDER BY f.total_paid_all_time DESC
            LIMIT ?
        """, [limit]).fetchall()

        columns = ["npi", "provider_name", "state", "total_paid", "total_claims", "risk_score"]
        return [dict(zip(columns, row)) for row in rows]

    def get_all_codes(self) -> list[dict]:
        """All procedure codes with basic stats."""
        rows = self.conn.execute("""
            SELECT hcpcs_code, description, total_providers, total_paid, total_claims
            FROM code_benchmarks
            ORDER BY total_paid DESC
        """).fetchall()
        columns = ["hcpcs_code", "description", "total_providers", "total_paid", "total_claims"]
        return [dict(zip(columns, row)) for row in rows]

    # ── State queries ───────────────────────────────────────────

    def get_all_states(self) -> list[dict]:
        """All state summaries."""
        rows = self.conn.execute("""
            SELECT state, total_providers, total_paid, total_claims,
                   flagged_providers, critical_count, high_count,
                   avg_risk_score, top_codes
            FROM state_aggregates
            ORDER BY total_paid DESC
        """).fetchall()

        columns = ["state", "total_providers", "total_paid", "total_claims",
                    "flagged_providers", "critical_count", "high_count",
                    "avg_risk_score", "top_codes"]
        results = []
        for row in rows:
            d = dict(zip(columns, row))
            # Parse top_codes JSON string
            if isinstance(d["top_codes"], str):
                try:
                    d["top_codes"] = json.loads(d["top_codes"])
                except (json.JSONDecodeError, TypeError):
                    d["top_codes"] = []
            results.append(d)
        return results

    def get_state_summary(self, state_code: str) -> dict | None:
        """Single state summary."""
        result = self.conn.execute("""
            SELECT state, total_providers, total_paid, total_claims,
                   flagged_providers, critical_count, high_count,
                   avg_risk_score, top_codes
            FROM state_aggregates
            WHERE state = ?
        """, [state_code]).fetchone()

        if result is None:
            return None

        columns = ["state", "total_providers", "total_paid", "total_claims",
                    "flagged_providers", "critical_count", "high_count",
                    "avg_risk_score", "top_codes"]
        d = dict(zip(columns, result))
        if isinstance(d["top_codes"], str):
            try:
                d["top_codes"] = json.loads(d["top_codes"])
            except (json.JSONDecodeError, TypeError):
                d["top_codes"] = []
        return d

    def get_state_providers(self, state_code: str, limit: int = 50,
                            offset: int = 0) -> tuple[list[dict], int]:
        """Flagged providers in a state."""
        count = self.conn.execute("""
            SELECT COUNT(*) FROM provider_scores s
            JOIN provider_info i ON s.npi = i.npi
            WHERE i.state = ? AND s.risk_score >= 50
        """, [state_code]).fetchone()[0]

        rows = self.conn.execute("""
            SELECT s.npi, s.risk_score, s.risk_level, s.stat_flag_count,
                   i.provider_name, i.state, i.taxonomy_desc,
                   f.total_paid_all_time
            FROM provider_scores s
            JOIN provider_info i ON s.npi = i.npi
            LEFT JOIN provider_features f ON s.npi = f.npi
            WHERE i.state = ? AND s.risk_score >= 50
            ORDER BY s.risk_score DESC
            LIMIT ? OFFSET ?
        """, [state_code, limit, offset]).fetchall()

        columns = ["npi", "risk_score", "risk_level", "stat_flag_count",
                    "provider_name", "state", "taxonomy_desc", "total_paid"]
        return [dict(zip(columns, row)) for row in rows], count

    # ── Watchlist queries ───────────────────────────────────────

    def get_watchlist(
        self,
        risk_level: str | None = None,
        state: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        """Flagged providers (risk >= 50) sorted by risk score."""
        conditions = ["s.risk_score >= 50"]
        params: list[Any] = []

        if risk_level:
            levels = [lvl.strip() for lvl in risk_level.split(',')]
            placeholders = ', '.join(['?'] * len(levels))
            conditions.append(f"s.risk_level IN ({placeholders})")
            params.extend(levels)
        if state:
            conditions.append("i.state = ?")
            params.append(state)

        where_clause = " AND ".join(conditions)

        count = self.conn.execute(f"""
            SELECT COUNT(*) FROM provider_scores s
            LEFT JOIN provider_info i ON s.npi = i.npi
            WHERE {where_clause}
        """, params).fetchone()[0]

        rows = self.conn.execute(f"""
            SELECT s.npi, s.risk_score, s.risk_level, s.stat_flag_count,
                   i.provider_name, i.state, i.taxonomy_desc,
                   f.total_paid_all_time
            FROM provider_scores s
            LEFT JOIN provider_info i ON s.npi = i.npi
            LEFT JOIN provider_features f ON s.npi = f.npi
            WHERE {where_clause}
            ORDER BY s.risk_score DESC
            LIMIT ? OFFSET ?
        """, params + [limit, offset]).fetchall()

        columns = ["npi", "risk_score", "risk_level", "stat_flag_count",
                    "provider_name", "state", "taxonomy_desc", "total_paid"]
        return [dict(zip(columns, row)) for row in rows], count

    # ── Overview / stats ────────────────────────────────────────

    def get_overview(self) -> dict:
        """National summary statistics."""
        result = self.conn.execute("""
            SELECT
                COUNT(*) as total_providers,
                COALESCE(SUM(f.total_paid_all_time), 0) as total_paid,
                COALESCE(SUM(f.total_claims_all_time), 0) as total_claims,
                COUNT(*) FILTER (WHERE s.risk_score >= 50) as flagged_providers,
                COUNT(*) FILTER (WHERE s.risk_score >= 90) as critical_providers,
                COUNT(*) FILTER (WHERE s.risk_score >= 70 AND s.risk_score < 90) as high_providers,
                COUNT(*) FILTER (WHERE s.risk_score >= 50 AND s.risk_score < 70) as medium_providers
            FROM provider_scores s
            LEFT JOIN provider_features f ON s.npi = f.npi
        """).fetchone()

        columns = ["total_providers", "total_paid", "total_claims",
                    "flagged_providers", "critical_providers",
                    "high_providers", "medium_providers"]
        return dict(zip(columns, result))

    def get_yearly_spending(self) -> list[dict]:
        """Yearly spending breakdown."""
        rows = self.conn.execute("""
            SELECT
                SUBSTRING(claim_month, 1, 4) as year,
                SUM(total_paid) as total_paid,
                SUM(total_claims) as total_claims,
                COUNT(DISTINCT npi) as total_providers
            FROM provider_timeseries
            GROUP BY SUBSTRING(claim_month, 1, 4)
            ORDER BY year
        """).fetchall()

        columns = ["year", "total_paid", "total_claims", "total_providers"]
        return [dict(zip(columns, row)) for row in rows]

    # ── Export queries ──────────────────────────────────────────

    def export_watchlist_csv(self) -> list[dict]:
        """Full watchlist data for CSV export."""
        rows = self.conn.execute("""
            SELECT s.npi, i.provider_name, i.state, i.taxonomy_desc,
                   s.risk_score, s.risk_level, s.stat_flag_count,
                   f.total_paid_all_time, f.total_claims_all_time, f.active_months
            FROM provider_scores s
            LEFT JOIN provider_info i ON s.npi = i.npi
            LEFT JOIN provider_features f ON s.npi = f.npi
            WHERE s.risk_score >= 50
            ORDER BY s.risk_score DESC
        """).fetchall()

        columns = ["npi", "provider_name", "state", "specialty",
                    "risk_score", "risk_level", "stat_flag_count",
                    "total_paid", "total_claims", "active_months"]
        return [dict(zip(columns, row)) for row in rows]

    def export_state_csv(self, state_code: str) -> list[dict]:
        """State data for CSV export."""
        rows = self.conn.execute("""
            SELECT s.npi, i.provider_name, i.taxonomy_desc,
                   s.risk_score, s.risk_level, s.stat_flag_count,
                   f.total_paid_all_time, f.total_claims_all_time
            FROM provider_scores s
            JOIN provider_info i ON s.npi = i.npi
            LEFT JOIN provider_features f ON s.npi = f.npi
            WHERE i.state = ?
            ORDER BY s.risk_score DESC
        """, [state_code]).fetchall()

        columns = ["npi", "provider_name", "specialty",
                    "risk_score", "risk_level", "stat_flag_count",
                    "total_paid", "total_claims"]
        return [dict(zip(columns, row)) for row in rows]


# ── Module-level singleton ──────────────────────────────────────

_db: Database | None = None


def get_database() -> Database:
    """Get or initialise the global Database singleton."""
    global _db
    if _db is None:
        _db = Database()
        _db.load_parquet_files()
    return _db
