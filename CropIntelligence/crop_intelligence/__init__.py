"""
Crop Intelligence - Agro-Hydrological Decision Support & Suitability Engine.

A self-contained, domain-calibrated crop intelligence and water conservation advisory
engine designed for watershed management, drought resilience, and precision agriculture.
"""

from .models import (
    CropRecommendation,
    CropCaution,
    WatershedWaterSummary,
    WatershedCropAdvisory,
    WatershedConditions,
    CropSuitabilityTier,
    WaterRequirementTier,
    CropCatalogItem,
)
from .catalog import REGIONAL_CROPS, CAUTION_CROP_REGISTRY, get_crop_catalog, get_crop_by_id
from .engine import CropSuitabilityEngine
from .advisor import CropAdvisor

__version__ = "1.0.0"
__all__ = [
    "CropRecommendation",
    "CropCaution",
    "WatershedWaterSummary",
    "WatershedCropAdvisory",
    "WatershedConditions",
    "CropSuitabilityTier",
    "WaterRequirementTier",
    "CropCatalogItem",
    "REGIONAL_CROPS",
    "CAUTION_CROP_REGISTRY",
    "get_crop_catalog",
    "get_crop_by_id",
    "CropSuitabilityEngine",
    "CropAdvisor",
]
