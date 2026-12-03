"""
JalDrishti Crop Intelligence API Routes.
Integrates the regional agro-hydrological crop recommendation engine,
evaluating 13 regional crops + 3 restricted caution crops against
water stress, rainfall anomalies, water quality (pH/TDS), flood risk, and terrain slope.
Supports multilingual localization (English, Kannada, Hindi) and crop-by-crop comparisons.
"""

from fastapi import APIRouter, HTTPException, Request, Query
from typing import List, Dict, Any, Optional

from ..schemas import WatershedCropAdvisory, CropRecommendation
from ..adapters.crop_advisor_adapter import REGIONAL_CROPS, CAUTION_CROP_REGISTRY

router = APIRouter(prefix="/crops", tags=["Crop Intelligence"])

@router.get("/catalog")
def get_crop_catalog(
    lang: Optional[str] = Query("en", description="Language code: 'en', 'kn', 'hi'")
):
    """
    Returns the authoritative regional crop catalog for the Shiggaon / Haveri basin,
    detailing water requirements, drought resistance, salinity tolerances, and GI credentials.
    """
    return {
        "region": "Shiggaon Taluk, Haveri District (Karnataka Agro-Climatic Zone 8)",
        "language": lang,
        "total_crops": len(REGIONAL_CROPS),
        "crops": REGIONAL_CROPS
    }

@router.get("/caution")
def get_caution_crops():
    """
    Returns the registry of restricted high-water intensive crops and stress threshold triggers.
    """
    return {
        "total_caution_crops": len(CAUTION_CROP_REGISTRY),
        "caution_crops": CAUTION_CROP_REGISTRY
    }

@router.get("/compare")
def compare_crops(
    crop_ids: str = Query(..., description="Comma-separated list of crop IDs (e.g. 'byadgi_chilli,sorghum_jowar')")
) -> Dict[str, Any]:
    """
    Compares two or more crops side-by-side across water demand, stress tolerance,
    salinity thresholds, optimal pH, and slope requirements.
    """
    requested_ids = [c.strip().lower() for c in crop_ids.split(",") if c.strip()]
    catalog_by_id = {c["id"]: c for c in REGIONAL_CROPS}

    found_crops = []
    for cid in requested_ids:
        if cid in catalog_by_id:
            c = catalog_by_id[cid]
            found_crops.append({
                "id": c["id"],
                "crop_name": c["crop_name"],
                "local_name": c["local_name"],
                "category": c["category"],
                "season": c["season"],
                "water_footprint_mm": f"{c['base_water_min_mm']} - {c['base_water_max_mm']} mm",
                "water_tier": c["water_tier"],
                "tolerable_water_stress_range": f"{c['min_water_stress']} - {c['max_water_stress']}",
                "salinity_tolerance": c["salinity_tolerance"],
                "max_tds_mg_l": c["max_tds"],
                "optimal_ph": f"{c['optimal_ph_range'][0]} - {c['optimal_ph_range'][1]}",
                "max_slope_deg": c["max_slope"],
                "recommended_irrigation": c["recommended_irrigation"],
                "advantages": c["key_advantages"],
            })

    if not found_crops:
        raise HTTPException(
            status_code=404,
            detail=f"None of the requested crops {requested_ids} were found in the catalog."
        )

    return {
        "comparison_count": len(found_crops),
        "comparison": found_crops
    }

@router.get("/{mws_identifier}", response_model=WatershedCropAdvisory)
def get_watershed_crop_suggestions(
    mws_identifier: str,
    request: Request,
    lang: Optional[str] = Query("en", description="Language: 'en', 'kn' (Kannada), 'hi' (Hindi)")
):
    """
    Returns calibrated crop recommendations, water condition assessment, caution crops,
    and conservation practices for a micro-watershed (by canonical ID or display code).
    """
    adapter = request.app.state.adapters.get("crop_advisor")
    if not adapter:
        raise HTTPException(status_code=500, detail="Crop advisor adapter not initialized")

    advisory = adapter.get_crop_advisory(mws_identifier)
    if not advisory:
        raise HTTPException(
            status_code=404,
            detail=f"Micro-watershed '{mws_identifier}' not found in official catalog"
        )
    return advisory
