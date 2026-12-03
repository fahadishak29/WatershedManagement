import pytest
from crop_intelligence.catalog import (
    REGIONAL_CROPS,
    CAUTION_CROP_REGISTRY,
    get_crop_catalog,
    get_crop_by_id,
)

def test_crop_catalog_minimum_crops():
    """Verify catalog has all 13 essential Karnataka Zone 8 regional crops."""
    assert len(REGIONAL_CROPS) >= 13
    assert len(get_crop_catalog()) == len(REGIONAL_CROPS)

def test_essential_crops_present():
    """Verify presence of signature crops: Byadgi Chilli, Sorghum, Bajra, Ragi, Cotton, etc."""
    crop_ids = {c["id"] for c in REGIONAL_CROPS}
    required = {
        "byadgi_chilli",
        "sorghum_jowar",
        "pearl_millet_bajra",
        "finger_millet_ragi",
        "chickpea_bengalgram",
        "pigeonpea_tur",
        "cotton_bt",
        "maize_corn",
        "groundnut_peanut",
        "soybean",
        "sunflower_oilseed",
        "pomegranate_horticulture",
        "paddy_flood_lowland",
    }
    for r in required:
        assert r in crop_ids, f"Required crop '{r}' missing from catalog"

def test_byadgi_chilli_gi_tag():
    """Verify Byadgi chilli contains GI tag credentials for Haveri district."""
    chilli = get_crop_by_id("byadgi_chilli")
    assert chilli is not None
    assert "GI Tag" in chilli["local_name"]
    assert any("GI-tagged" in adv for adv in chilli["key_advantages"])

def test_crop_catalog_schema_validity():
    """Verify every crop entry has all required fields and valid ranges."""
    for c in REGIONAL_CROPS:
        assert c["base_water_min_mm"] > 0
        assert c["base_water_max_mm"] >= c["base_water_min_mm"]
        assert 0 <= c["min_water_stress"] <= 100
        assert 0 <= c["max_water_stress"] <= 100
        assert c["optimal_water_stress"][0] <= c["optimal_water_stress"][1]
        assert c["optimal_ph_range"][0] <= c["optimal_ph_range"][1]
        assert c["max_tds"] > 0
        assert c["max_slope"] > 0
        assert len(c["key_advantages"]) >= 2
        assert "{water_stress}" in c["stress_rationale_template"]

def test_caution_crops_registry():
    """Verify caution crop registry has high water-depleting crops with threshold triggers."""
    assert len(CAUTION_CROP_REGISTRY) >= 3
    names = [c["crop_name"] for c in CAUTION_CROP_REGISTRY]
    assert any("Sugarcane" in n for n in names)
    assert any("Paddy" in n for n in names)
    assert any("Banana" in n for n in names)
    for c in CAUTION_CROP_REGISTRY:
        assert c["critical_water_stress_threshold"] > 0
        assert len(c["alternative_suggestion"]) > 0
