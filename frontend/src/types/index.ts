/* TypeScript types matching API response schemas */

export interface ProviderSummary {
    npi: string;
    provider_name: string;
    state: string;
    specialty: string;
    risk_score: number;
    risk_level: string;
    stat_flag_count: number;
    total_paid: number;
}

export interface StatFlag {
    code: string;
    severity: string;
    description: string;
}

export interface ShapFeature {
    feature: string;
    value: number;
    shap: number;
    direction: string;
}

export interface MLScores {
    isolation_forest: number;
    autoencoder: number;
    xgb_probability: number;
}

export interface ProviderRiskProfile {
    npi: string;
    provider_name: string;
    state: string;
    city: string;
    entity_type: string;
    taxonomy: string;
    risk_score: number;
    risk_level: string;
    total_paid: number;
    total_claims: number;
    active_months: number;
    unique_hcpcs_codes: number;
    avg_cost_per_claim: number;
    stat_flags: StatFlag[];
    stat_flag_count: number;
    ml_scores: MLScores;
    shap_top_features: ShapFeature[];
    narrative: string;
}

export interface TimelinePoint {
    month: string;
    total_paid: number;
    total_claims: number;
    total_beneficiaries: number;
    is_anomaly: boolean;
    anomaly_type: string | null;
}

export interface ProviderTimeline {
    npi: string;
    timeline: TimelinePoint[];
}

export interface CodeStats {
    hcpcs_code: string;
    description: string;
    total_providers: number;
    total_paid: number;
    total_claims: number;
    mean_cost_per_claim: number;
    p10: number;
    p25: number;
    p50: number;
    p75: number;
    p90: number;
    p95: number;
    p99: number;
}

export interface CodeTopProvider {
    npi: string;
    provider_name: string;
    state: string;
    total_paid: number;
    total_claims: number;
    risk_score: number;
}

export interface StateSummary {
    state: string;
    total_providers: number;
    total_paid: number;
    total_claims: number;
    flagged_providers: number;
    critical_count: number;
    high_count: number;
    avg_risk_score: number;
    top_codes: string[];
}

export interface OverviewStats {
    total_providers: number;
    total_paid: number;
    total_claims: number;
    flagged_providers: number;
    critical_providers: number;
    high_providers: number;
    medium_providers: number;
}

export interface YearlySpending {
    year: string;
    total_paid: number;
    total_claims: number;
    total_providers: number;
}

export interface SearchResponse {
    total: number;
    offset: number;
    limit: number;
    providers: ProviderSummary[];
}

export interface WatchlistResponse {
    total: number;
    offset: number;
    limit: number;
    providers: ProviderSummary[];
}
