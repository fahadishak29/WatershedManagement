import pytest
from fastapi.testclient import TestClient
from crop_intelligence.api.app import app

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def test_api_health(client):
    """Verify health endpoint."""
    res = client.get("/api/v1/crops/health/status")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_api_catalog(client):
    """Verify GET /api/v1/crops/catalog."""
    res = client.get("/api/v1/crops/catalog")
    assert res.status_code == 200
    data = res.json()
    assert data["total_crops"] >= 13
    assert len(data["crops"]) >= 13

def test_api_caution(client):
    """Verify GET /api/v1/crops/caution."""
    res = client.get("/api/v1/crops/caution")
    assert res.status_code == 200
    data = res.json()
    assert data["total_caution_crops"] >= 3

def test_api_evaluate_post(client):
    """Verify POST /api/v1/crops/evaluate with custom payload."""
    payload = {
        "water_stress_score": 62.0,
        "flood_risk_score": 25.0,
        "rainfall_anomaly_sigma": -0.8,
        "tds_mg_l": 550.0,
        "ph": 7.3,
        "slope_mean_deg": 4.2
    }
    res = client.post("/api/v1/crops/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["water_summary"]["water_stress_score"] == 62.0
    assert len(data["recommended_crops"]) >= 13

def test_api_get_watershed_by_mws(client):
    """Verify GET /api/v1/crops/{mws_id} for golden catchment."""
    res = client.get("/api/v1/crops/4D4F2m3")
    assert res.status_code == 200
    data = res.json()
    assert data["MWS"] == "4D4F2m3"
    assert data["id"] == "g_mws.240575"
    assert len(data["recommended_crops"]) >= 13

def test_api_get_unknown_watershed_404(client):
    """Verify 404 for unknown micro-watershed."""
    res = client.get("/api/v1/crops/unknown_catchment_9999")
    assert res.status_code == 404
