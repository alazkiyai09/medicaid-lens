"""Provider endpoints.

GET /search — filtered, paginated provider search
GET /compare — side-by-side comparison (2-4 NPIs)
GET /{npi} — full provider risk profile
GET /{npi}/timeline — monthly billing time series
GET /{npi}/codes — HCPCS code breakdown
"""

from __future__ import annotations

import json

from fastapi import APIRouter, HTTPException, Query

from api.database import get_database
from api.models.schemas import (
    MLScores,
    ProviderCodeBreakdown,
    ProviderRiskProfile,
    ProviderSummary,
    ProviderTimeline,
    SearchResponse,
    ShapFeature,
    StatFlag,
    TimelinePoint,
)

router = APIRouter()


def _parse_stat_flags(flags_json: str | None) -> list[StatFlag]:
    """Parse stat_flags JSON string into list of StatFlag."""
    if not flags_json:
        return []
    try:
        flags = json.loads(flags_json) if isinstance(flags_json, str) else flags_json
        return [StatFlag(**f) for f in flags]
    except (json.JSONDecodeError, TypeError):
        return []


def _parse_shap_features(features_json: str | None) -> list[ShapFeature]:
    """Parse SHAP features JSON string."""
    if not features_json:
        return []
    try:
        features = json.loads(features_json) if isinstance(features_json, str) else features_json
        return [ShapFeature(**f) for f in features]
    except (json.JSONDecodeError, TypeError):
        return []


# Search must be BEFORE /{npi} to avoid matching "search" as an NPI
@router.get("/search", response_model=SearchResponse)
async def search_providers(
    state: str | None = Query(None, description="Filter by state (2-letter code)"),
    specialty: str | None = Query(None, description="Filter by specialty (partial match)"),
    min_risk: float = Query(0.0, ge=0, le=100),
    max_risk: float = Query(100.0, ge=0, le=100),
    sort_by: str = Query("risk_score", description="Sort field"),
    order: str = Query("desc", description="Sort order: asc or desc"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> SearchResponse:
    """Search providers with filters."""
    db = get_database()
    results, total = db.search_providers(
        state=state, specialty=specialty,
        min_risk=min_risk, max_risk=max_risk,
        sort_by=sort_by, order=order,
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

    return SearchResponse(total=total, offset=offset, limit=limit, providers=providers)


@router.get("/compare")
async def compare_providers(
    npis: str = Query(..., description="Comma-separated NPIs (2-4)"),
):
    """Side-by-side comparison of 2-4 providers."""
    npi_list = [n.strip() for n in npis.split(",")]
    if len(npi_list) < 2 or len(npi_list) > 4:
        raise HTTPException(status_code=400, detail="Provide 2-4 NPIs separated by commas")

    db = get_database()
    results = db.compare_providers(npi_list)

    profiles = []
    for data in results:
        profiles.append(ProviderRiskProfile(
            npi=data["npi"],
            provider_name=data.get("provider_name", ""),
            state=data.get("state", ""),
            city=data.get("city", ""),
            entity_type=data.get("entity_type", ""),
            taxonomy=data.get("taxonomy_desc", ""),
            risk_score=data.get("risk_score", 0),
            risk_level=data.get("risk_level", "MINIMAL"),
            total_paid=data.get("total_paid", 0),
            total_claims=int(data.get("total_claims", 0) or 0),
            active_months=int(data.get("active_months", 0) or 0),
            unique_hcpcs_codes=int(data.get("unique_hcpcs_codes", 0) or 0),
            avg_cost_per_claim=data.get("avg_cost_per_claim", 0) or 0,
            stat_flags=_parse_stat_flags(data.get("stat_flags")),
            stat_flag_count=int(data.get("stat_flag_count", 0) or 0),
            ml_scores=MLScores(
                isolation_forest=data.get("isolation_forest_score", 0) or 0,
                autoencoder=data.get("autoencoder_score", 0) or 0,
                xgb_probability=data.get("xgb_probability", 0) or 0,
            ),
            shap_top_features=_parse_shap_features(data.get("shap_features")),
        ))

    return profiles


@router.get("/{npi}", response_model=ProviderRiskProfile)
async def get_provider(npi: str) -> ProviderRiskProfile:
    """Full risk profile for a single provider."""
    db = get_database()
    data = db.get_provider(npi)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Provider {npi} not found")

    return ProviderRiskProfile(
        npi=data["npi"],
        provider_name=data.get("provider_name", ""),
        state=data.get("state", ""),
        city=data.get("city", ""),
        entity_type=data.get("entity_type", ""),
        taxonomy=data.get("taxonomy_desc", ""),
        risk_score=data.get("risk_score", 0),
        risk_level=data.get("risk_level", "MINIMAL"),
        total_paid=data.get("total_paid", 0),
        total_claims=int(data.get("total_claims", 0) or 0),
        active_months=int(data.get("active_months", 0) or 0),
        unique_hcpcs_codes=int(data.get("unique_hcpcs_codes", 0) or 0),
        avg_cost_per_claim=data.get("avg_cost_per_claim", 0) or 0,
        stat_flags=_parse_stat_flags(data.get("stat_flags")),
        stat_flag_count=int(data.get("stat_flag_count", 0) or 0),
        ml_scores=MLScores(
            isolation_forest=data.get("isolation_forest_score", 0) or 0,
            autoencoder=data.get("autoencoder_score", 0) or 0,
            xgb_probability=data.get("xgb_probability", 0) or 0,
        ),
        shap_top_features=_parse_shap_features(data.get("shap_features")),
    )


@router.get("/{npi}/timeline", response_model=ProviderTimeline)
async def get_provider_timeline(npi: str) -> ProviderTimeline:
    """Monthly billing time series with anomaly markers."""
    db = get_database()
    data = db.get_provider_timeline(npi)
    if not data:
        raise HTTPException(status_code=404, detail=f"No timeline data for {npi}")

    points = [
        TimelinePoint(
            month=d["month"],
            total_paid=d["total_paid"],
            total_claims=int(d["total_claims"]),
            total_beneficiaries=int(d["total_beneficiaries"]),
            is_anomaly=bool(d.get("is_anomaly", False)),
            anomaly_type=d.get("anomaly_type"),
        )
        for d in data
    ]

    return ProviderTimeline(npi=npi, timeline=points)


@router.get("/{npi}/codes")
async def get_provider_codes(npi: str):
    """HCPCS code breakdown for a provider."""
    db = get_database()
    data = db.get_provider_codes(npi)
    if not data:
        raise HTTPException(status_code=404, detail=f"No code data for {npi}")

    return [ProviderCodeBreakdown(**d) for d in data]
