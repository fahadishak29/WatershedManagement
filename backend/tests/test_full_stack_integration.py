"""
IVISION Full-Stack Integration Test Suite.
Validates end-to-end integration across all 8 target API modules:
- /api/dashboard
- /api/watersheds
- /api/risk
- /api/interventions
- /api/crops
- /api/iot
- /api/water-quality
- /api/gis
Ensures Model 2 Risk Engine V4 frozen integrity, real crop intelligence evaluation,
clear live vs simulated IoT tagging, and 66-micro-watershed context consistency.
"""

import pytest
from fastapi.testclient import TestClient
from backend.api.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client

class TestSystemHealth:
    def test_root_health_check(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"
        assert data["micro_watersheds_count"] == 66
        assert "Model 2 V4" in data["models"]["model2_risk_engine"]

    def test_api_health_endpoint(self, client):
        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"

    def test_home_status(self, client):
        res = client.get("/")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "online"

class TestDashboardAPI:
    def test_dashboard_overview(self, client):
        res = client.get("/api/dashboard")
        assert res.status_code == 200
        data = res.json()
        assert "overview" in data
        assert data["overview"]["watershed_count"] == 66
        assert data["overview"]["total_area_km2"] > 900
        assert "risk_distribution" in data
        assert "primary_risk_drivers" in data
        assert "iot_network" in data
        assert data["iot_network"]["status"] in ("connected", "simulation")

class TestWatershedsAPI:
    def test_list_66_watersheds(self, client):
        res = client.get("/api/watersheds")
        assert res.status_code == 200
        items = res.json()
        assert len(items) == 66, f"Expected exactly 66 micro-watersheds, got {len(items)}"
        for item in items:
            assert item["id"].startswith("g_mws.")
            assert len(item["MWS"]) >= 4
            assert item["final_risk_score"] is not None

    def test_watershed_profile_lookup_by_id(self, client):
        res = client.get("/api/watersheds/g_mws.240575")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "g_mws.240575"
        assert data["MWS"] == "4D4F2m3"
        assert data["risk"] is not None
        assert data["interventions"] is not None
        assert data["slope_mean"] is not None
        assert data["elevation_mean"] is not None

    def test_watershed_profile_lookup_by_code(self, client):
        res = client.get("/api/watersheds/4D4F2m3")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "g_mws.240575"
        assert data["MWS"] == "4D4F2m3"

    def test_watershed_sub_endpoints(self, client):
        # Risk sub-endpoint
        r_res = client.get("/api/watersheds/g_mws.240575/risk")
        assert r_res.status_code == 200
        assert r_res.json()["final_risk_score"] is not None

        # Interventions sub-endpoint
        i_res = client.get("/api/watersheds/g_mws.240575/interventions")
        assert i_res.status_code == 200
        assert i_res.json()["primary_intervention"] is not None

        # Crops sub-endpoint
        c_res = client.get("/api/watersheds/g_mws.240575/crops")
        assert c_res.status_code == 200
        assert len(c_res.json()["recommended_crops"]) > 0

class TestRiskAPI:
    def test_all_risk_assessments(self, client):
        res = client.get("/api/risk")
        assert res.status_code == 200
        data = res.json()
        assert data["total_watersheds"] == 66
        assert "risk_distribution" in data
        assert "primary_drivers" in data
        assert len(data["watersheds"]) == 66

    def test_risk_filter_by_category(self, client):
        res = client.get("/api/risk?risk_category=CRITICAL")
        assert res.status_code == 200
        data = res.json()
        for item in data["watersheds"]:
            assert item["risk_category"] == "CRITICAL"

    def test_watershed_risk_detail(self, client):
        res = client.get("/api/risk/g_mws.240575")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "g_mws.240575"
        assert data["final_risk_score"] is not None
        assert data["water_stress_score"] is not None
        assert data["flood_risk_score"] is not None
        assert data["ecosystem_risk_score"] is not None
        assert data["base_risk_score"] is not None
        assert data["primary_risk_driver"] is not None

    def test_watershed_risk_trend(self, client):
        res = client.get("/api/risk/g_mws.240575/trend")
        assert res.status_code == 200
        pts = res.json()
        assert len(pts) > 0
        assert "health_index" in pts[0]
        assert "risk_score" in pts[0]

class TestInterventionsAPI:
    def test_all_interventions(self, client):
        res = client.get("/api/interventions")
        assert res.status_code == 200
        data = res.json()
        assert data["total_watersheds"] == 66
        assert "priority_distribution" in data
        assert len(data["interventions"]) == 66

    def test_watershed_intervention_detail(self, client):
        res = client.get("/api/interventions/g_mws.240575")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "g_mws.240575"
        assert data["primary_intervention"] is not None
        assert data["monitoring_focus"] is not None
        assert data["expected_impact"] is not None
        assert "runoff_reduction_est_pct" in data["expected_impact"]

class TestCropIntelligenceAPI:
    def test_crop_catalog(self, client):
        res = client.get("/api/crops/catalog")
        assert res.status_code == 200
        data = res.json()
        assert data["total_crops"] >= 12
        crop_names = [c["crop_name"] for c in data["crops"]]
        assert "Byadgi Chilli" in crop_names
        assert any("Sorghum" in n for n in crop_names)

    def test_caution_crops(self, client):
        res = client.get("/api/crops/caution")
        assert res.status_code == 200
        data = res.json()
        assert data["total_caution_crops"] >= 3
        c_names = [c["crop_name"] for c in data["caution_crops"]]
        assert any("Sugarcane" in n for n in c_names)

    def test_crop_comparison(self, client):
        res = client.get("/api/crops/compare?crop_ids=byadgi_chilli,sorghum_jowar")
        assert res.status_code == 200
        data = res.json()
        assert data["comparison_count"] == 2
        assert len(data["comparison"]) == 2

    def test_watershed_crop_recommendations(self, client):
        res = client.get("/api/crops/g_mws.240575")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "g_mws.240575"
        assert len(data["recommended_crops"]) > 0
        assert "water_summary" in data
        top_crop = data["recommended_crops"][0]
        assert top_crop["suitability_score"] > 0
        assert top_crop["recommended_irrigation"] is not None

class TestIoTAPI:
    def test_latest_telemetry(self, client):
        res = client.get("/api/iot/latest")
        assert res.status_code == 200
        data = res.json()
        assert "soil_moisture_pct" in data or "soil_moisture" in data
        assert "water_level_cm" in data or "water_level" in data
        assert "source" in data
        assert data["source"] in ("live", "simulation")

    def test_iot_status(self, client):
        res = client.get("/api/iot/status")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "operational"
        assert len(data["sensor_suite"]) >= 6

    def test_iot_simulate_endpoint(self, client):
        payload = {
            "id": "g_mws.240575",
            "soil_moisture_pct": 28.5,
            "water_level_cm": 45.0,
            "turbidity_ntu": 12.0,
            "rainfall_mm": 0.0,
            "air_temperature_c": 29.0,
            "ph": 7.4
        }
        res = client.post("/api/iot/simulate", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["source"] == "simulation"
        assert data["connection_status"] == "SIMULATED"
        assert "live_risk_score" in data

    def test_iot_telemetry_live_ingest(self, client):
        payload = {
            "id": "g_mws.240575",
            "soil_moisture_pct": 42.0,
            "water_level_cm": 55.0,
            "turbidity_ntu": 8.0,
            "rainfall_mm": 5.0,
            "air_temperature_c": 26.5,
            "ph": 7.2
        }
        res = client.post("/api/iot/telemetry", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["source"] == "live"
        assert data["connection_status"] == "CONNECTED"

class TestWaterQualityAPI:
    def test_water_quality_summary(self, client):
        res = client.get("/api/water-quality/summary")
        assert res.status_code == 200
        data = res.json()
        assert data["total_monitored_mws"] == 66
        assert 0 <= data["mean_wqi"] <= 100
        assert "category_distribution" in data

    def test_water_quality_mws(self, client):
        res = client.get("/api/water-quality/g_mws.240575")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == "g_mws.240575"
        assert data["wqi"] > 0
        assert data.get("quality_category") is not None

class TestGISAPI:
    def test_mws_boundaries_geojson(self, client):
        res = client.get("/api/gis/mws-boundaries")
        assert res.status_code == 200
        data = res.json()
        assert data["type"] == "FeatureCollection"
        assert len(data["features"]) == 66

    def test_study_area_geojson(self, client):
        res = client.get("/api/gis/study-area")
        assert res.status_code == 200
        data = res.json()
        assert data["type"] == "FeatureCollection"

    def test_streams_geojson(self, client):
        res = client.get("/api/gis/streams")
        assert res.status_code == 200
        data = res.json()
        assert data["type"] == "FeatureCollection"

    def test_layers_catalog(self, client):
        res = client.get("/api/gis/layers")
        assert res.status_code == 200
        data = res.json()
        assert data["total_layers"] >= 4
        assert len(data["layers"]) >= 4

class TestBackwardCompatibilityV1:
    def test_v1_endpoints(self, client):
        v1_paths = [
            "/api/v1/watersheds",
            "/api/v1/watersheds/basin/summary",
            "/api/v1/watersheds/g_mws.240575",
            "/api/v1/gis/mws-boundaries",
            "/api/v1/gis/study-area",
            "/api/v1/water-quality/summary",
            "/api/v1/crops/catalog",
            "/api/v1/crops/g_mws.240575",
            "/api/v1/telemetry/latest",
        ]
        for path in v1_paths:
            res = client.get(path)
            assert res.status_code == 200, f"Expected 200 for {path}, got {res.status_code}"
