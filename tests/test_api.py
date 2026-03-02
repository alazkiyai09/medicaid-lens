"""Tests for provider, stats, watchlist, codes, states, and export endpoints."""

from __future__ import annotations


class TestHealthEndpoint:
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestStatsEndpoints:
    def test_overview_returns_200(self, client):
        resp = client.get("/api/v1/stats/overview")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_providers" in data
        assert data["total_providers"] > 0

    def test_yearly_spending(self, client):
        resp = client.get("/api/v1/stats/yearly")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert "year" in data[0]
        assert "total_paid" in data[0]


class TestProviderEndpoints:
    def test_search_returns_200(self, client):
        resp = client.get("/api/v1/providers/search", params={"limit": 10})
        assert resp.status_code == 200
        data = resp.json()
        assert "providers" in data
        assert "total" in data
        assert len(data["providers"]) <= 10

    def test_search_with_state_filter(self, client):
        resp = client.get("/api/v1/providers/search", params={"state": "NY", "limit": 5})
        assert resp.status_code == 200
        data = resp.json()
        for p in data["providers"]:
            assert p["state"] == "NY"

    def test_search_with_risk_filter(self, client):
        resp = client.get("/api/v1/providers/search", params={"min_risk": 70, "max_risk": 100})
        assert resp.status_code == 200
        data = resp.json()
        for p in data["providers"]:
            assert p["risk_score"] >= 70

    def test_provider_detail(self, client):
        # First get a valid NPI from search
        search = client.get("/api/v1/providers/search", params={"limit": 1})
        npis = [p["npi"] for p in search.json()["providers"]]
        if npis:
            resp = client.get(f"/api/v1/providers/{npis[0]}")
            assert resp.status_code == 200
            data = resp.json()
            assert data["npi"] == npis[0]
            assert "risk_score" in data
            assert "risk_level" in data
            assert "ml_scores" in data

    def test_provider_not_found(self, client):
        resp = client.get("/api/v1/providers/INVALID_NPI")
        assert resp.status_code == 404

    def test_provider_timeline(self, client):
        search = client.get("/api/v1/providers/search", params={"limit": 1})
        npis = [p["npi"] for p in search.json()["providers"]]
        if npis:
            resp = client.get(f"/api/v1/providers/{npis[0]}/timeline")
            assert resp.status_code == 200
            data = resp.json()
            assert data["npi"] == npis[0]
            assert isinstance(data["timeline"], list)

    def test_timeline_not_found(self, client):
        resp = client.get("/api/v1/providers/INVALID_NPI/timeline")
        assert resp.status_code == 404

    def test_compare_providers(self, client):
        search = client.get("/api/v1/providers/search", params={"limit": 3})
        npis = [p["npi"] for p in search.json()["providers"]]
        if len(npis) >= 2:
            resp = client.get("/api/v1/providers/compare",
                              params={"npis": f"{npis[0]},{npis[1]}"})
            assert resp.status_code == 200
            data = resp.json()
            assert isinstance(data, list)
            assert len(data) == 2


class TestWatchlistEndpoints:
    def test_watchlist_returns_200(self, client):
        resp = client.get("/api/v1/watchlist")
        assert resp.status_code == 200
        data = resp.json()
        assert "providers" in data
        assert "total" in data

    def test_watchlist_with_risk_level(self, client):
        resp = client.get("/api/v1/watchlist", params={"risk_level": "CRITICAL"})
        assert resp.status_code == 200
        data = resp.json()
        for p in data["providers"]:
            assert p["risk_level"] == "CRITICAL"

    def test_watchlist_with_state(self, client):
        resp = client.get("/api/v1/watchlist", params={"state": "CA"})
        assert resp.status_code == 200


class TestCodeEndpoints:
    def test_list_codes(self, client):
        resp = client.get("/api/v1/codes")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_code_stats(self, client):
        resp = client.get("/api/v1/codes/T1019")
        assert resp.status_code == 200
        data = resp.json()
        assert data["hcpcs_code"] == "T1019"
        assert "total_providers" in data

    def test_code_not_found(self, client):
        resp = client.get("/api/v1/codes/INVALID_CODE")
        assert resp.status_code == 404

    def test_code_distribution(self, client):
        resp = client.get("/api/v1/codes/T1019/distribution")
        assert resp.status_code == 200
        data = resp.json()
        assert "percentiles" in data

    def test_code_top_providers(self, client):
        resp = client.get("/api/v1/codes/T1019/top-providers")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)


class TestStateEndpoints:
    def test_list_states(self, client):
        resp = client.get("/api/v1/states")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_state_detail(self, client):
        resp = client.get("/api/v1/states/NY")
        assert resp.status_code == 200
        data = resp.json()
        assert data["state"] == "NY"

    def test_state_not_found(self, client):
        resp = client.get("/api/v1/states/ZZ")
        assert resp.status_code == 404

    def test_state_providers(self, client):
        resp = client.get("/api/v1/states/NY/providers")
        assert resp.status_code == 200
        data = resp.json()
        assert "providers" in data


class TestExportEndpoints:
    def test_export_watchlist_csv(self, client):
        resp = client.get("/api/v1/export/watchlist.csv")
        assert resp.status_code == 200
        assert "text/csv" in resp.headers["content-type"]
        assert len(resp.content) > 0

    def test_export_state_csv(self, client):
        resp = client.get("/api/v1/export/state/NY.csv")
        assert resp.status_code == 200
        assert "text/csv" in resp.headers["content-type"]


class TestOpenAPIDocs:
    def test_swagger_docs(self, client):
        resp = client.get("/docs")
        assert resp.status_code == 200

    def test_redoc(self, client):
        resp = client.get("/redoc")
        assert resp.status_code == 200
