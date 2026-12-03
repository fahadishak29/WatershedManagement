import pytest
from crop_intelligence.advisor import CropAdvisor
from crop_intelligence.models import WatershedConditions

@pytest.fixture
def advisor():
    return CropAdvisor()

def test_advisor_evaluate_direct_conditions(advisor):
    """Verify evaluating explicit conditions returns complete advisory."""
    cond = WatershedConditions(
        water_stress_score=50.0,
        flood_risk_score=35.0,
        rainfall_anomaly_sigma=0.0,
        tds_mg_l=500.0,
        ph=7.2,
        slope_mean_deg=4.0,
    )
    adv = advisor.evaluate_conditions(cond, identifier="custom_1", mws_code="MWS_C1")
    assert adv.id == "custom_1"
    assert adv.MWS == "MWS_C1"
    assert adv.water_summary.water_stress_score == 50.0
    assert len(adv.recommended_crops) >= 13
    assert len(adv.conservation_practices) >= 2

def test_advisor_benchmark_watershed_lookup(advisor):
    """Verify looking up golden catchment 4D4F2m3 / g_mws.240575."""
    adv_code = advisor.get_crop_advisory("4D4F2m3")
    adv_id = advisor.get_crop_advisory("g_mws.240575")

    assert adv_code is not None
    assert adv_id is not None
    assert adv_code.id == adv_id.id == "g_mws.240575"
    assert adv_code.MWS == adv_id.MWS == "4D4F2m3"
    assert len(adv_code.recommended_crops) >= 13
    assert adv_code.recommended_crops[0].suitability_score >= adv_code.recommended_crops[-1].suitability_score

def test_advisor_unknown_watershed_returns_none(advisor):
    """Verify nonexistent watershed returns None without raising exception."""
    res = advisor.get_crop_advisory("nonexistent_catchment_xyz")
    assert res is None

def test_advisor_list_available_watersheds(advisor):
    """Verify list of available benchmark catchments."""
    mws_list = advisor.list_available_watersheds()
    assert len(mws_list) >= 66
    codes = {item["mws_code"] for item in mws_list}
    assert "4D4F2m3" in codes

def test_custom_data_provider_integration():
    """Verify pluggable custom data provider overrides default cache."""
    def mock_provider(identifier: str):
        if identifier == "test_catchment":
            return WatershedConditions(
                water_stress_score=92.0,
                flood_risk_score=10.0,
                tds_mg_l=900.0,
                ph=7.8,
                slope_mean_deg=6.0,
            )
        return None

    custom_advisor = CropAdvisor(data_provider=mock_provider)
    adv = custom_advisor.get_crop_advisory("test_catchment")
    assert adv is not None
    assert adv.water_summary.water_stress_score == 92.0
    assert adv.water_summary.water_stress_level == "CRITICAL"
