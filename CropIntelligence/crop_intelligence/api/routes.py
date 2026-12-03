from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List, Optional

from ..models import (
    WatershedCropAdvisory,
    WatershedConditions,
    CropRecommendation,
)
from ..catalog import REGIONAL_CROPS, CAUTION_CROP_REGISTRY
from ..advisor import CropAdvisor

router = APIRouter(prefix="/crops", tags=["Crop Intelligence"])

# Shared default advisor singleton
_default_advisor = CropAdvisor()

def get_advisor() -> CropAdvisor:
    return _default_advisor

@router.get("/catalog")
def get_crop_catalog():
    """
    Returns the complete regional crop catalog detailing water requirements,
    optimal stress thresholds, salinity tolerance, and agronomic advantages.
    """
    return {
        "region": "Karnataka Agro-Climatic Zone 8 (Northern Transition Zone)",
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

@router.post("/evaluate", response_model=WatershedCropAdvisory)
def evaluate_custom_conditions(
    conditions: WatershedConditions,
    identifier: Optional[str] = "custom_watershed",
    advisor: CropAdvisor = Depends(get_advisor),
):
    """
    Directly evaluates crop suitability for custom hydrological, soil, and climatic parameters.
    """
    return advisor.evaluate_conditions(conditions, identifier=identifier or "custom", mws_code="CUSTOM")

@router.get("/{mws_identifier}", response_model=WatershedCropAdvisory)
def get_watershed_crop_suggestions(
    mws_identifier: str,
    advisor: CropAdvisor = Depends(get_advisor),
):
    """
    Returns calibrated crop recommendations, water summary, caution crops, and conservation
    practices for a specified micro-watershed (by canonical ID or display code).
    """
    advisory = advisor.get_crop_advisory(mws_identifier)
    if not advisory:
        raise HTTPException(
            status_code=404,
            detail=f"Micro-watershed '{mws_identifier}' not found in catalog"
        )
    return advisory

@router.get("/health/status")
def health_check():
    """Service health check."""
    return {"status": "healthy", "service": "crop-intelligence-microservice"}
