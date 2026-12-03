import pytest
from crop_intelligence.engine import CropSuitabilityEngine
from crop_intelligence.models import WatershedConditions
from crop_intelligence.catalog import get_crop_by_id

@pytest.fixture
def engine():
    return CropSuitabilityEngine()

def test_suitability_tiers(engine):
    """Verify scoring tier mapping."""
    assert engine.get_suitability_tier(95.0) == "OPTIMAL"
    assert engine.get_suitability_tier(75.0) == "HIGHLY_SUITABLE"
    assert engine.get_suitability_tier(60.0) == "MODERATELY_SUITABLE"
    assert engine.get_suitability_tier(45.0) == "CONDITIONAL"
    assert engine.get_suitability_tier(30.0) == "NOT_RECOMMENDED"

def test_high_water_stress_prefers_millets(engine):
    """Under severe water stress (85/100), drought-hardy millets must outscore water-hungry crops."""
    cond = WatershedConditions(
        water_stress_score=85.0,
        flood_risk_score=15.0,
        rainfall_anomaly_sigma=-1.5,
        tds_mg_l=850.0,
        ph=7.4,
        slope_mean_deg=4.0,
    )
    ws, crops, caution, practices = engine.evaluate(cond)
    
    # Check top 3 crops are millets/drought-hardy
    top_crop_names = [c.crop_name for c in crops[:3]]
    assert any("Millet" in n or "Sorghum" in n for n in top_crop_names)

    # Lowland paddy must be penalized heavily
    paddy = next(c for c in crops if "Paddy" in c.crop_name)
    assert paddy.suitability_tier in ("CONDITIONAL", "NOT_RECOMMENDED")

    # Caution crops must be triggered
    assert len(caution) >= 3

def test_low_stress_flood_prone_lowlands(engine):
    """Under low water stress and high runoff, flood-tolerant cultivars should perform well."""
    cond = WatershedConditions(
        water_stress_score=15.0,
        flood_risk_score=75.0,
        rainfall_anomaly_sigma=1.2,
        tds_mg_l=400.0,
        ph=6.8,
        slope_mean_deg=2.0,
    )
    ws, crops, caution, practices = engine.evaluate(cond)
    
    # Check that flood paddy score is boosted
    paddy = next(c for c in crops if "Paddy" in c.crop_name)
    assert paddy.suitability_score > 60.0

    # No caution crops should be flagged under low water stress
    assert len(caution) == 0

def test_salinity_impact_on_scoring(engine):
    """Elevated TDS should penalize salt-sensitive crops more than salt-tolerant ones."""
    sorghum = get_crop_by_id("sorghum_jowar")  # Max TDS 1250 mg/L
    groundnut = get_crop_by_id("groundnut_peanut")  # Max TDS 650 mg/L

    fit_sorghum = engine.calculate_water_quality_fit(sorghum, tds=950.0, ph=7.2)
    fit_groundnut = engine.calculate_water_quality_fit(groundnut, tds=950.0, ph=7.2)

    assert fit_sorghum > fit_groundnut

def test_slope_penalty(engine):
    """Steep slope must penalize flatland crops (groundnut, paddy) more than pomegranate."""
    pome = get_crop_by_id("pomegranate_horticulture")  # Max slope 12 deg
    gnut = get_crop_by_id("groundnut_peanut")  # Max slope 5 deg

    fit_pome = engine.calculate_slope_fit(pome, slope_mean=9.0)
    fit_gnut = engine.calculate_slope_fit(gnut, slope_mean=9.0)

    assert fit_pome == 100.0
    assert fit_gnut < 60.0
