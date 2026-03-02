"""Generate synthetic data for MedicaidLens development and testing.

Creates 7 parquet files matching the schema consumed by the API:
  - provider_risk_scores.parquet
  - provider_features.parquet
  - provider_timeseries.parquet
  - code_benchmarks.parquet
  - state_aggregates.parquet
  - shap_explanations.parquet
  - provider_info.parquet
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import polars as pl

SEED = 42
N_PROVIDERS = 1000
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

US_STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL",
    "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME",
    "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH",
    "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "PR",
    "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "VI", "WA",
    "WV", "WI", "WY",
]

TAXONOMIES = [
    "Home Health Agency", "Personal Care Agency", "Behavioral Health",
    "Primary Care", "Internal Medicine", "Family Medicine",
    "Pediatrics", "Psychiatry", "Physical Therapy", "Occupational Therapy",
    "Speech Therapy", "Nurse Practitioner", "Dentistry", "Optometry",
    "Podiatry", "Chiropractic", "Radiology", "Cardiology",
    "Orthopedics", "Dermatology",
]

HCPCS_CODES = [
    ("T1019", "Personal care services, per 15 minutes"),
    ("T1020", "Personal care services, per diem"),
    ("99213", "Office visit, established patient, low complexity"),
    ("99214", "Office visit, established patient, moderate complexity"),
    ("99215", "Office visit, established patient, high complexity"),
    ("99203", "Office visit, new patient, low complexity"),
    ("99204", "Office visit, new patient, moderate complexity"),
    ("97110", "Therapeutic procedure, 15 minutes"),
    ("97140", "Manual therapy techniques, 15 minutes"),
    ("97530", "Therapeutic activities, 15 minutes"),
    ("90834", "Psychotherapy, 45 minutes"),
    ("90837", "Psychotherapy, 60 minutes"),
    ("90847", "Family psychotherapy with patient"),
    ("96372", "Therapeutic injection, subcutaneous"),
    ("J3490", "Unclassified drugs"),
    ("E0601", "Continuous airway pressure device"),
    ("A4253", "Blood glucose test strips"),
    ("D0120", "Periodic oral evaluation"),
    ("D0210", "Intraoral complete series x-ray"),
    ("92014", "Ophthalmological exam, established patient"),
    ("99232", "Subsequent hospital care, moderate complexity"),
    ("99233", "Subsequent hospital care, high complexity"),
    ("99291", "Critical care, first 30-74 minutes"),
    ("H0031", "Mental health assessment by non-physician"),
    ("H0032", "Mental health service plan development"),
    ("H2015", "Community support services, 15 minutes"),
    ("H2019", "Therapeutic behavioral services, per 15 minutes"),
    ("S5125", "Attendant care services, per 15 minutes"),
    ("S5130", "Homemaker service, per 15 minutes"),
    ("S5150", "Unskilled respite care, per 15 minutes"),
]

FEATURE_NAMES = [
    "total_paid_all_time", "total_claims_all_time", "total_beneficiaries_all_time",
    "active_months", "unique_hcpcs_codes", "avg_cost_per_claim",
    "avg_claims_per_beneficiary", "avg_paid_per_beneficiary",
    "max_monthly_paid", "min_monthly_paid", "std_monthly_paid",
    "cv_monthly_paid", "trend_slope_paid", "recent_vs_historical_ratio",
    "max_cost_vs_code_median", "primary_code_concentration",
    "code_count_vs_peer_median", "spending_rank_in_state",
    "spending_rank_in_specialty", "peer_zscore_paid",
    "peer_zscore_claims", "peer_zscore_cost_per_claim",
    "months_since_first_active", "yoy_growth_rate",
    "acceleration", "seasonal_amplitude", "weekend_ratio",
    "holiday_ratio", "billing_regularity_score",
    "multi_state_flag", "servicing_billing_mismatch",
    "high_cost_code_ratio", "low_volume_high_cost_flag",
    "beneficiary_overlap_score", "geographic_isolation_score",
    "new_entrant_flag", "oig_excluded_flag", "entity_type_numeric",
]

STAT_FLAG_TYPES = [
    ("SPEND_OUTLIER", "HIGH", "Total payments exceed 3σ above mean"),
    ("VOLUME_OUTLIER", "HIGH", "Total claims exceed 3σ above mean"),
    ("SINGLE_CODE", "HIGH", "Only {n} HCPCS code(s) billed despite high payments"),
    ("STUFFING", "CRITICAL", "Claims per beneficiary ratio exceeds threshold"),
    ("CONSISTENT_BILLING", "MEDIUM", "Coefficient of variation < 0.1 over 12+ months"),
    ("CODE_COST", "HIGH", "Cost/claim exceeds 3× national median"),
    ("SWING", "MEDIUM", "Year-over-year spending change exceeds 200%"),
    ("EXPLOSIVE_GROWTH", "CRITICAL", "Year-over-year growth exceeds 500%"),
    ("INSTANT_VOLUME", "HIGH", "First-year billing exceeds $1M"),
    ("NEW_HIGH", "CRITICAL", "New entrant with anomalously high billing"),
    ("MULTI_RATE", "MEDIUM", "Multiple codes with costs above 90th percentile"),
    ("OIG_EXCLUDED", "CRITICAL", "Provider on OIG exclusion list"),
    ("SERVICING_MISMATCH", "MEDIUM", "Servicing NPI differs from billing NPI"),
]


def _risk_level(score: float) -> str:
    if score >= 90:
        return "CRITICAL"
    elif score >= 70:
        return "HIGH"
    elif score >= 50:
        return "MEDIUM"
    elif score >= 30:
        return "LOW"
    return "MINIMAL"


def generate_provider_info(rng: np.random.Generator) -> pl.DataFrame:
    """Generate provider registry information."""
    npis = [f"{1000000000 + i}" for i in range(N_PROVIDERS)]
    states = rng.choice(US_STATES, size=N_PROVIDERS).tolist()
    entity_types = rng.choice(["Individual", "Organization"], size=N_PROVIDERS, p=[0.6, 0.4])
    taxonomies = rng.choice(TAXONOMIES, size=N_PROVIDERS)

    cities_by_state = {
        "NY": ["New York", "Brooklyn", "Buffalo", "Rochester", "Albany"],
        "CA": ["Los Angeles", "San Francisco", "San Diego", "Sacramento", "Fresno"],
        "TX": ["Houston", "Dallas", "Austin", "San Antonio", "Fort Worth"],
        "FL": ["Miami", "Orlando", "Tampa", "Jacksonville", "Tallahassee"],
    }
    default_cities = ["Springfield", "Riverside", "Franklin", "Clinton", "Georgetown"]
    cities = [rng.choice(cities_by_state.get(s, default_cities)) for s in states]

    names = []
    for i, (etype, taxonomy) in enumerate(zip(entity_types, taxonomies)):
        if etype == "Organization":
            names.append(f"{taxonomy} Services of {cities[i]} LLC")
        else:
            first = rng.choice(["John", "Maria", "David", "Sarah", "James", "Lisa",
                                "Robert", "Jennifer", "Michael", "Patricia"])
            last = rng.choice(["Smith", "Johnson", "Williams", "Brown", "Jones",
                               "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"])
            names.append(f"{first} {last}")

    return pl.DataFrame({
        "npi": npis,
        "provider_name": names,
        "state": states,
        "city": cities,
        "entity_type": entity_types.tolist(),
        "taxonomy_desc": taxonomies.tolist(),
    })


def generate_risk_scores(rng: np.random.Generator, provider_info: pl.DataFrame) -> pl.DataFrame:
    """Generate risk scores with realistic distribution (most low, few critical)."""
    n = len(provider_info)

    # Skewed distribution: mostly low scores
    base_scores = rng.beta(2, 8, size=n) * 100

    # Inject some high-risk providers
    n_critical = int(n * 0.02)
    n_high = int(n * 0.05)
    n_medium = int(n * 0.08)
    critical_idx = rng.choice(n, size=n_critical, replace=False)
    remaining = np.setdiff1d(np.arange(n), critical_idx)
    high_idx = rng.choice(remaining, size=n_high, replace=False)
    remaining = np.setdiff1d(remaining, high_idx)
    medium_idx = rng.choice(remaining, size=n_medium, replace=False)

    base_scores[critical_idx] = rng.uniform(90, 99, size=n_critical)
    base_scores[high_idx] = rng.uniform(70, 89, size=n_high)
    base_scores[medium_idx] = rng.uniform(50, 69, size=n_medium)

    scores = np.round(base_scores, 1)
    levels = [_risk_level(s) for s in scores]

    # Generate stat flag counts correlated with risk
    flag_counts = np.zeros(n, dtype=int)
    flag_counts[scores >= 90] = rng.integers(3, 7, size=(scores >= 90).sum())
    flag_counts[(scores >= 70) & (scores < 90)] = rng.integers(2, 5, size=((scores >= 70) & (scores < 90)).sum())
    flag_counts[(scores >= 50) & (scores < 70)] = rng.integers(1, 3, size=((scores >= 50) & (scores < 70)).sum())
    flag_counts[(scores >= 30) & (scores < 50)] = rng.integers(0, 2, size=((scores >= 30) & (scores < 50)).sum())

    # ML sub-scores
    iso_forest = np.clip(scores / 100 + rng.normal(0, 0.1, n), 0, 1).round(3)
    autoencoder = np.clip(scores / 100 + rng.normal(0, 0.12, n), 0, 1).round(3)
    xgb_prob = np.clip(scores / 100 + rng.normal(0, 0.08, n), 0, 1).round(3)

    # Generate stat_flags as JSON strings
    stat_flags_list = []
    for i in range(n):
        fc = int(flag_counts[i])
        if fc > 0:
            chosen = rng.choice(len(STAT_FLAG_TYPES), size=min(fc, len(STAT_FLAG_TYPES)), replace=False)
            flags = []
            for idx in chosen:
                code, severity, desc = STAT_FLAG_TYPES[idx]
                flags.append({"code": code, "severity": severity, "description": desc})
            stat_flags_list.append(json.dumps(flags))
        else:
            stat_flags_list.append("[]")

    return pl.DataFrame({
        "npi": provider_info["npi"],
        "risk_score": scores.tolist(),
        "risk_level": levels,
        "stat_flags": stat_flags_list,
        "stat_flag_count": flag_counts.tolist(),
        "isolation_forest_score": iso_forest.tolist(),
        "autoencoder_score": autoencoder.tolist(),
        "xgb_probability": xgb_prob.tolist(),
    })


def generate_features(rng: np.random.Generator, provider_info: pl.DataFrame,
                      risk_scores: pl.DataFrame) -> pl.DataFrame:
    """Generate 38-feature matrix for all providers."""
    n = len(provider_info)
    scores = risk_scores["risk_score"].to_numpy()

    data: dict[str, list] = {"npi": provider_info["npi"].to_list()}

    for feat in FEATURE_NAMES:
        if feat == "total_paid_all_time":
            # Correlated with risk score
            base = rng.lognormal(12, 2, n)
            base[scores >= 70] *= rng.uniform(5, 50, (scores >= 70).sum())
            data[feat] = np.round(base, 2).tolist()
        elif feat == "total_claims_all_time":
            paid = np.array(data["total_paid_all_time"])
            data[feat] = np.round(paid / rng.uniform(10, 100, n), 0).astype(int).tolist()
        elif feat == "total_beneficiaries_all_time":
            claims = np.array(data["total_claims_all_time"])
            data[feat] = np.maximum(1, (claims / rng.uniform(2, 20, n)).astype(int)).tolist()
        elif feat == "active_months":
            data[feat] = rng.integers(3, 85, n).tolist()
        elif feat == "unique_hcpcs_codes":
            codes = rng.integers(1, 25, n)
            codes[scores >= 80] = rng.integers(1, 3, (scores >= 80).sum())
            data[feat] = codes.tolist()
        elif feat in ("oig_excluded_flag", "new_entrant_flag", "multi_state_flag",
                       "low_volume_high_cost_flag", "servicing_billing_mismatch"):
            data[feat] = rng.choice([0, 1], size=n, p=[0.95, 0.05]).tolist()
        elif feat == "entity_type_numeric":
            data[feat] = [1 if e == "Individual" else 2
                          for e in provider_info["entity_type"].to_list()]
        elif feat == "primary_code_concentration":
            conc = rng.beta(2, 5, n)
            conc[scores >= 80] = rng.uniform(0.8, 1.0, (scores >= 80).sum())
            data[feat] = np.round(conc, 4).tolist()
        else:
            data[feat] = np.round(rng.lognormal(0, 1, n), 4).tolist()

    return pl.DataFrame(data)


def generate_timeseries(rng: np.random.Generator, provider_info: pl.DataFrame,
                        risk_scores: pl.DataFrame) -> pl.DataFrame:
    """Generate monthly billing time series for all providers."""
    months = [f"2022-{m:02d}" for m in range(1, 13)] + \
             [f"2023-{m:02d}" for m in range(1, 13)] + \
             [f"2024-{m:02d}" for m in range(1, 13)]

    rows = []
    npis = provider_info["npi"].to_list()
    scores = risk_scores["risk_score"].to_numpy()

    for i, npi in enumerate(npis):
        n_months = rng.integers(6, len(months) + 1)
        active = rng.choice(months, size=n_months, replace=False)
        active = sorted(active)

        base_paid = rng.lognormal(8, 1.5)
        if scores[i] >= 70:
            base_paid *= rng.uniform(5, 20)

        for month in active:
            monthly_paid = base_paid * rng.uniform(0.5, 2.0)
            claims = max(1, int(monthly_paid / rng.uniform(10, 200)))
            beneficiaries = max(1, int(claims / rng.uniform(2, 15)))

            is_anomaly = False
            anomaly_type = ""
            if scores[i] >= 70 and rng.random() < 0.15:
                is_anomaly = True
                anomaly_type = str(rng.choice(["spike", "pattern_change", "unusual_volume"]))
                monthly_paid *= rng.uniform(2, 5)

            rows.append({
                "npi": npi,
                "claim_month": month,
                "total_paid": round(monthly_paid, 2),
                "total_claims": claims,
                "total_beneficiaries": beneficiaries,
                "is_anomaly": is_anomaly,
                "anomaly_type": anomaly_type,
            })

    return pl.DataFrame(rows)


def generate_code_benchmarks(rng: np.random.Generator) -> pl.DataFrame:
    """Generate national statistics for procedure codes."""
    rows = []
    for code, desc in HCPCS_CODES:
        total_providers = int(rng.integers(100, 50000))
        total_claims = int(rng.integers(10000, 5000000))
        mean_cost = float(rng.uniform(5, 500))
        total_paid = round(total_claims * mean_cost, 2)

        p10 = round(mean_cost * 0.3, 2)
        p25 = round(mean_cost * 0.5, 2)
        p50 = round(mean_cost * 0.8, 2)
        p75 = round(mean_cost * 1.2, 2)
        p90 = round(mean_cost * 1.8, 2)
        p95 = round(mean_cost * 2.5, 2)
        p99 = round(mean_cost * 4.0, 2)

        rows.append({
            "hcpcs_code": code,
            "description": desc,
            "total_providers": total_providers,
            "total_paid": total_paid,
            "total_claims": total_claims,
            "mean_cost_per_claim": round(mean_cost, 2),
            "p10": p10, "p25": p25, "p50": p50, "p75": p75,
            "p90": p90, "p95": p95, "p99": p99,
        })

    return pl.DataFrame(rows)


def generate_state_aggregates(rng: np.random.Generator,
                               provider_info: pl.DataFrame,
                               risk_scores: pl.DataFrame,
                               features: pl.DataFrame) -> pl.DataFrame:
    """Generate state-level aggregate statistics."""
    joined = provider_info.join(risk_scores, on="npi").join(
        features.select(["npi", "total_paid_all_time", "total_claims_all_time"]), on="npi"
    )

    rows = []
    for state in US_STATES:
        state_data = joined.filter(pl.col("state") == state)
        n_prov = len(state_data)
        if n_prov == 0:
            n_prov = int(rng.integers(50, 500))
            total_paid = float(rng.uniform(1e8, 5e10))
            total_claims = int(total_paid / rng.uniform(50, 200))
            flagged = int(rng.integers(1, max(2, n_prov // 10)))
            critical = int(rng.integers(0, max(1, flagged // 5) + 1))
            high = int(rng.integers(0, max(1, flagged // 3) + 1))
            avg_risk = float(rng.uniform(15, 35))
        else:
            total_paid = float(state_data["total_paid_all_time"].sum())
            total_claims = int(state_data["total_claims_all_time"].sum())
            risk_scores_arr = state_data["risk_score"].to_numpy()
            flagged = int((risk_scores_arr >= 50).sum())
            critical = int((risk_scores_arr >= 90).sum())
            high = int(((risk_scores_arr >= 70) & (risk_scores_arr < 90)).sum())
            avg_risk = float(risk_scores_arr.mean())

        top_codes = json.dumps(rng.choice(
            [c for c, _ in HCPCS_CODES], size=min(5, len(HCPCS_CODES)), replace=False
        ).tolist())

        rows.append({
            "state": state,
            "total_providers": n_prov,
            "total_paid": round(total_paid, 2),
            "total_claims": total_claims,
            "flagged_providers": flagged,
            "critical_count": critical,
            "high_count": high,
            "avg_risk_score": round(avg_risk, 2),
            "top_codes": top_codes,
        })

    return pl.DataFrame(rows)


def generate_shap_explanations(rng: np.random.Generator,
                                risk_scores: pl.DataFrame) -> pl.DataFrame:
    """Generate SHAP explanations for flagged providers (risk >= 50)."""
    flagged = risk_scores.filter(pl.col("risk_score") >= 50)
    npis = flagged["npi"].to_list()
    scores = flagged["risk_score"].to_numpy()

    top_shap_features = [
        "total_paid_all_time", "unique_hcpcs_codes", "max_cost_vs_code_median",
        "primary_code_concentration", "recent_vs_historical_ratio",
        "avg_claims_per_beneficiary", "active_months", "peer_zscore_paid",
        "yoy_growth_rate", "billing_regularity_score",
    ]

    rows = []
    for i, npi in enumerate(npis):
        n_features = 5
        chosen = rng.choice(top_shap_features, size=n_features, replace=False)
        features = []
        for feat in chosen:
            shap_val = rng.uniform(-0.5, 0.5) * (scores[i] / 100)
            direction = "risk" if shap_val > 0 else "protective"
            features.append({
                "feature": feat,
                "value": round(rng.uniform(0, 100), 2),
                "shap": round(shap_val, 3),
                "direction": direction,
            })
        rows.append({
            "npi": npi,
            "top_features": json.dumps(features),
        })

    return pl.DataFrame(rows)


def main():
    """Generate all synthetic data files."""
    print("Generating synthetic data for MedicaidLens...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    # 1. Provider info
    print("  1/7 Provider info...")
    provider_info = generate_provider_info(rng)
    provider_info.write_parquet(OUTPUT_DIR / "provider_info.parquet")

    # 2. Risk scores
    print("  2/7 Risk scores...")
    risk_scores = generate_risk_scores(rng, provider_info)
    risk_scores.write_parquet(OUTPUT_DIR / "provider_risk_scores.parquet")

    # 3. Features
    print("  3/7 Feature matrix...")
    features = generate_features(rng, provider_info, risk_scores)
    features.write_parquet(OUTPUT_DIR / "provider_features.parquet")

    # 4. Timeseries
    print("  4/7 Time series...")
    timeseries = generate_timeseries(rng, provider_info, risk_scores)
    timeseries.write_parquet(OUTPUT_DIR / "provider_timeseries.parquet")

    # 5. Code benchmarks
    print("  5/7 Code benchmarks...")
    code_benchmarks = generate_code_benchmarks(rng)
    code_benchmarks.write_parquet(OUTPUT_DIR / "code_benchmarks.parquet")

    # 6. State aggregates
    print("  6/7 State aggregates...")
    state_aggs = generate_state_aggregates(rng, provider_info, risk_scores, features)
    state_aggs.write_parquet(OUTPUT_DIR / "state_aggregates.parquet")

    # 7. SHAP explanations
    print("  7/7 SHAP explanations...")
    shap = generate_shap_explanations(rng, risk_scores)
    shap.write_parquet(OUTPUT_DIR / "shap_explanations.parquet")

    # Summary
    print(f"\nDone! Generated files in {OUTPUT_DIR}:")
    for f in sorted(OUTPUT_DIR.glob("*.parquet")):
        size_mb = f.stat().st_size / 1024 / 1024
        df = pl.read_parquet(f)
        print(f"  {f.name}: {len(df):,} rows, {len(df.columns)} cols, {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
