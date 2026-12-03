from typing import List, Optional, Tuple, Literal
from datetime import datetime, timezone
from pydantic import BaseModel, Field

CropSuitabilityTier = Literal[
    "OPTIMAL",
    "HIGHLY_SUITABLE",
    "MODERATELY_SUITABLE",
    "CONDITIONAL",
    "NOT_RECOMMENDED"
]

WaterRequirementTier = Literal[
    "VERY_LOW",
    "LOW",
    "LOW_MODERATE",
    "MODERATE",
    "HIGH",
    "VERY_HIGH"
]

class CropCatalogItem(BaseModel):
    id: str = Field(..., description="Unique alphanumeric identifier for the crop")
    crop_name: str = Field(..., description="English common name with cultivar")
    local_name: str = Field(..., description="Local vernacular name (Kannada)")
    category: str = Field(..., description="Agronomic category (e.g. Millets, Cash Crop, Pulses)")
    season: str = Field(..., description="Primary agricultural season (Kharif, Rabi, Summer, Perennial)")
    base_water_min_mm: int = Field(..., description="Minimum seasonal water requirement in mm")
    base_water_max_mm: int = Field(..., description="Maximum seasonal water requirement in mm")
    water_tier: WaterRequirementTier = Field(..., description="Water requirement intensity tier")
    min_water_stress: int = Field(..., description="Minimum water stress threshold for suitability (0-100)")
    max_water_stress: int = Field(..., description="Maximum water stress threshold for suitability (0-100)")
    optimal_water_stress: Tuple[int, int] = Field(..., description="Optimal water stress range (min, max)")
    max_flood_risk: int = Field(..., description="Maximum flood risk tolerated before yield penalty (0-100)")
    optimal_ph_range: Tuple[float, float] = Field(..., description="Optimal soil/water pH range (min, max)")
    max_tds: int = Field(..., description="Maximum Total Dissolved Solids tolerated in mg/L")
    max_slope: float = Field(..., description="Maximum terrain slope angle tolerated in degrees")
    salinity_tolerance: str = Field(..., description="Salinity tolerance classification")
    recommended_irrigation: str = Field(..., description="Recommended irrigation technology/method")
    key_advantages: List[str] = Field(default_factory=list, description="Key agronomic benefits and market strengths")
    risk_management: str = Field(..., description="Key agronomic risk management advice")
    stress_rationale_template: str = Field(..., description="Template string for dynamic rationale")

class CropRecommendation(BaseModel):
    crop_name: str
    local_name: str
    category: str
    season: str
    suitability_score: float = Field(..., ge=0.0, le=100.0, description="Calibrated suitability score (0-100)")
    suitability_tier: CropSuitabilityTier
    water_requirement_mm: str
    water_tier: WaterRequirementTier
    water_stress_rationale: str
    recommended_irrigation: str
    salinity_tolerance: str
    risk_management_tips: str
    key_advantages: List[str]

class CropCaution(BaseModel):
    crop_name: str
    risk_level: Literal["CRITICAL_RISK", "HIGH_RISK", "MODERATE_RISK"]
    water_deficit_hazard: str
    depletion_impact: str
    alternative_suggestion: str

class WatershedConditions(BaseModel):
    """Input hydrological, pedological, and environmental parameters for crop evaluation."""
    water_stress_score: float = Field(..., ge=0.0, le=100.0, description="Catchment water stress index (0-100)")
    flood_risk_score: float = Field(default=30.0, ge=0.0, le=100.0, description="Flood and inundation risk score (0-100)")
    rainfall_mm: Optional[float] = Field(default=None, description="Observed seasonal rainfall in mm")
    rainfall_anomaly_sigma: Optional[float] = Field(default=0.0, description="Rainfall anomaly in standard deviations (-3 to +3)")
    wqi: Optional[float] = Field(default=70.0, ge=0.0, description="Water Quality Index score")
    wqi_category: Optional[str] = Field(default="Good", description="WQI categorical rating")
    tds_mg_l: float = Field(default=450.0, ge=0.0, description="Total Dissolved Solids in mg/L")
    ph: float = Field(default=7.2, ge=0.0, le=14.0, description="Water/soil pH value")
    slope_mean_deg: float = Field(default=4.5, ge=0.0, description="Mean catchment slope in degrees")
    dominant_lulc: str = Field(default="Agriculture", description="Dominant Land Use Land Cover class")

class WatershedWaterSummary(BaseModel):
    water_stress_score: float
    water_stress_level: Literal["LOW", "MODERATE", "HIGH", "CRITICAL"]
    flood_risk_score: float
    flood_risk_level: Literal["LOW", "MODERATE", "HIGH", "CRITICAL"]
    rainfall_mm: Optional[float] = None
    rainfall_anomaly_sigma: Optional[float] = None
    wqi: Optional[float] = None
    wqi_category: Optional[str] = None
    tds_mg_l: Optional[float] = None
    ph: Optional[float] = None
    slope_mean_deg: Optional[float] = None
    dominant_lulc: Optional[str] = None
    irrigation_advisory: str

class WatershedCropAdvisory(BaseModel):
    id: str = Field(..., description="Canonical identifier or watershed code")
    MWS: str = Field(..., description="Display micro-watershed code")
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    water_summary: WatershedWaterSummary
    recommended_crops: List[CropRecommendation]
    caution_crops: List[CropCaution]
    conservation_practices: List[str]
    status: str = "available"
