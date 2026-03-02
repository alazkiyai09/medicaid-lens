"""Pydantic response schemas for the MedicaidLens API."""

from __future__ import annotations

from pydantic import BaseModel, Field


# ── Building blocks ─────────────────────────────────────────────


class StatFlag(BaseModel):
    """A single statistical flag."""
    code: str
    severity: str
    description: str


class ShapFeature(BaseModel):
    """A single SHAP feature contribution."""
    feature: str
    value: float = 0.0
    shap: float = 0.0
    direction: str = "risk"


class MLScores(BaseModel):
    """Sub-scores from each ML model."""
    isolation_forest: float = 0.0
    autoencoder: float = 0.0
    xgb_probability: float = 0.0


class TimelinePoint(BaseModel):
    """One monthly data point in a provider's billing timeline."""
    month: str
    total_paid: float
    total_claims: int
    total_beneficiaries: int
    is_anomaly: bool = False
    anomaly_type: str | None = None


# ── Provider schemas ────────────────────────────────────────────


class ProviderSummary(BaseModel):
    """Compact provider info for search / watchlist results."""
    npi: str
    provider_name: str = ""
    state: str = ""
    specialty: str = ""
    risk_score: float = 0.0
    risk_level: str = "MINIMAL"
    stat_flag_count: int = 0
    total_paid: float = 0.0


class ProviderRiskProfile(BaseModel):
    """Full risk profile for a single provider (the detail page)."""
    npi: str
    provider_name: str = ""
    state: str = ""
    city: str = ""
    entity_type: str = ""
    taxonomy: str = ""
    risk_score: float = 0.0
    risk_level: str = "MINIMAL"
    total_paid: float = 0.0
    total_claims: int = 0
    active_months: int = 0
    unique_hcpcs_codes: int = 0
    avg_cost_per_claim: float = 0.0
    stat_flags: list[StatFlag] = Field(default_factory=list)
    stat_flag_count: int = 0
    ml_scores: MLScores = Field(default_factory=MLScores)
    shap_top_features: list[ShapFeature] = Field(default_factory=list)
    narrative: str = ""


class ProviderTimeline(BaseModel):
    """Monthly billing time series for a provider."""
    npi: str
    timeline: list[TimelinePoint]


class ProviderCodeBreakdown(BaseModel):
    """A single HCPCS code used by a provider."""
    hcpcs_code: str
    description: str = ""
    total_claims: int = 0
    total_paid: float = 0.0
    pct_of_total: float = 0.0


# ── Code schemas ────────────────────────────────────────────────


class CodeStats(BaseModel):
    """National statistics for a single HCPCS code."""
    hcpcs_code: str
    description: str = ""
    total_providers: int = 0
    total_paid: float = 0.0
    total_claims: int = 0
    mean_cost_per_claim: float = 0.0
    p10: float = 0.0
    p25: float = 0.0
    p50: float = 0.0
    p75: float = 0.0
    p90: float = 0.0
    p95: float = 0.0
    p99: float = 0.0


class CodeDistribution(BaseModel):
    """Percentile distribution for a code's cost per claim."""
    hcpcs_code: str
    percentiles: dict[str, float] = Field(default_factory=dict)


class CodeTopProvider(BaseModel):
    """A top provider for a specific code."""
    npi: str
    provider_name: str = ""
    state: str = ""
    total_paid: float = 0.0
    total_claims: int = 0
    risk_score: float = 0.0


# ── State schemas ───────────────────────────────────────────────


class StateSummary(BaseModel):
    """State-level aggregate statistics."""
    state: str
    total_providers: int = 0
    total_paid: float = 0.0
    total_claims: int = 0
    flagged_providers: int = 0
    critical_count: int = 0
    high_count: int = 0
    avg_risk_score: float = 0.0
    top_codes: list[str] = Field(default_factory=list)


# ── Overview / stats schemas ────────────────────────────────────


class OverviewStats(BaseModel):
    """National summary statistics."""
    total_providers: int = 0
    total_paid: float = 0.0
    total_claims: int = 0
    flagged_providers: int = 0
    critical_providers: int = 0
    high_providers: int = 0
    medium_providers: int = 0


class YearlySpending(BaseModel):
    """Spending breakdown for a single year."""
    year: str
    total_paid: float = 0.0
    total_claims: int = 0
    total_providers: int = 0


# ── Paginated responses ────────────────────────────────────────


class SearchResponse(BaseModel):
    """Paginated search results."""
    total: int
    offset: int
    limit: int
    providers: list[ProviderSummary]


class WatchlistResponse(BaseModel):
    """Watchlist of flagged providers."""
    total: int
    offset: int = 0
    limit: int = 100
    providers: list[ProviderSummary]
