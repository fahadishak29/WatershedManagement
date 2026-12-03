"""
Crop Suitability Engine - Agro-Hydrological Multi-Criteria Evaluation.

Implements a 5-factor calibrated weighted suitability model:
  Composite Score = 0.35 * WaterStressFit
                  + 0.20 * RainfallAnomalyFit
                  + 0.20 * WaterQualityFit (0.65 * TDS_Fit + 0.35 * pH_Fit)
                  + 0.15 * FloodRiskFit
                  + 0.10 * SlopeFit
"""

from typing import List, Dict, Any, Tuple
from .models import (
    WatershedConditions,
    CropRecommendation,
    CropCaution,
    WatershedWaterSummary,
    CropSuitabilityTier,
)
from .catalog import REGIONAL_CROPS, CAUTION_CROP_REGISTRY

class CropSuitabilityEngine:
    """
    Evaluates micro-watershed agro-hydrological conditions against regional crop constraints.
    """

    def __init__(
        self,
        weight_water_stress: float = 0.35,
        weight_rainfall_anomaly: float = 0.20,
        weight_water_quality: float = 0.20,
        weight_flood_risk: float = 0.15,
        weight_slope: float = 0.10,
    ):
        self.w_stress = weight_water_stress
        self.w_rainfall = weight_rainfall_anomaly
        self.w_wq = weight_water_quality
        self.w_flood = weight_flood_risk
        self.w_slope = weight_slope

    def calculate_water_stress_fit(self, crop: Dict[str, Any], water_stress: float) -> float:
        """Evaluates water stress compatibility."""
        opt_min, opt_max = crop["optimal_water_stress"]
        if opt_min <= water_stress <= opt_max:
            return 100.0
        elif water_stress < opt_min:
            diff = opt_min - water_stress
            return max(40.0, 100.0 - (diff * 1.5))
        else:
            diff = water_stress - opt_max
            max_tolerance = crop["max_water_stress"]
            if water_stress > max_tolerance:
                return max(10.0, 40.0 - (water_stress - max_tolerance) * 2.0)
            else:
                return max(30.0, 100.0 - (diff * 2.5))

    def calculate_rainfall_anomaly_fit(self, crop: Dict[str, Any], rainfall_anomaly: float) -> float:
        """Evaluates rainfall anomaly (sigma deviations from long-term median)."""
        tier = crop["water_tier"]
        if tier in ("VERY_LOW", "LOW"):
            return 100.0 if rainfall_anomaly <= 0 else max(60.0, 100.0 - (rainfall_anomaly * 15.0))
        elif tier in ("LOW_MODERATE", "MODERATE"):
            return max(30.0, 100.0 - abs(rainfall_anomaly) * 18.0)
        else:
            return 100.0 if rainfall_anomaly > 0 else max(10.0, 60.0 + (rainfall_anomaly * 25.0))

    def calculate_water_quality_fit(self, crop: Dict[str, Any], tds: float, ph: float) -> float:
        """Evaluates water salinity (TDS) and acidity/alkalinity (pH)."""
        max_tds = crop["max_tds"]
        if tds <= max_tds * 0.7:
            tds_fit = 100.0
        elif tds <= max_tds:
            tds_fit = 80.0
        else:
            tds_fit = max(10.0, 80.0 - ((tds - max_tds) / 10.0))

        ph_min, ph_max = crop["optimal_ph_range"]
        if ph_min <= ph <= ph_max:
            ph_fit = 100.0
        else:
            ph_dist = min(abs(ph - ph_min), abs(ph - ph_max))
            ph_fit = max(30.0, 100.0 - (ph_dist * 35.0))

        return (tds_fit * 0.65) + (ph_fit * 0.35)

    def calculate_flood_risk_fit(self, crop: Dict[str, Any], flood_risk: float, water_stress: float) -> float:
        """Evaluates flood and localized inundation risk."""
        if crop["id"] == "paddy_flood_lowland":
            if flood_risk > 50 and water_stress < 40:
                return 100.0
            elif water_stress > 45:
                return 15.0

        max_flood = crop["max_flood_risk"]
        if flood_risk <= max_flood:
            return 100.0
        else:
            return max(10.0, 100.0 - (flood_risk - max_flood) * 2.8)

    def calculate_slope_fit(self, crop: Dict[str, Any], slope_mean: float) -> float:
        """Evaluates topographical slope compatibility."""
        max_slope = crop["max_slope"]
        if slope_mean <= max_slope:
            return 100.0
        else:
            return max(20.0, 100.0 - (slope_mean - max_slope) * 12.0)

    def get_suitability_tier(self, score: float) -> CropSuitabilityTier:
        """Assigns categorical tier based on score."""
        if score >= 82.0:
            return "OPTIMAL"
        elif score >= 70.0:
            return "HIGHLY_SUITABLE"
        elif score >= 55.0:
            return "MODERATELY_SUITABLE"
        elif score >= 40.0:
            return "CONDITIONAL"
        else:
            return "NOT_RECOMMENDED"

    def synthesize_irrigation_advisory(
        self,
        stress_level: str,
        flood_level: str,
        tds: float,
    ) -> str:
        """Synthesizes high-level irrigation and management advisory."""
        if stress_level in ("CRITICAL", "HIGH"):
            if tds > 900:
                return (
                    "Severe water deficit with elevated TDS salinity. Strictly enforce drip/micro-irrigation "
                    "on salt-tolerant crops. Prohibit flood irrigation and high-water cash crops."
                )
            else:
                return (
                    "Significant catchment moisture deficit. Prioritize low water-footprint millets and pulses. "
                    "Deploy mulching and drip fertigation to conserve remaining ground storage."
                )
        elif flood_level in ("CRITICAL", "HIGH"):
            return (
                "High surface runoff and localized waterlogging risk. Ensure ridge-and-furrow planting, "
                "field drainage channels, and water-tolerant cultivars."
            )
        else:
            return (
                "Balanced watershed moisture regime. Favorable for diversified cropping including Byadgi chilli, "
                "cotton, maize, sunflower, and pulses with standard scheduling."
            )

    def evaluate(self, conditions: WatershedConditions) -> Tuple[
        WatershedWaterSummary,
        List[CropRecommendation],
        List[CropCaution],
        List[str]
    ]:
        """
        Runs the full multi-criteria evaluation for the given conditions across all catalog crops.
        """
        water_stress = conditions.water_stress_score
        flood_risk = conditions.flood_risk_score
        rf_anom = conditions.rainfall_anomaly_sigma if conditions.rainfall_anomaly_sigma is not None else 0.0
        tds = conditions.tds_mg_l
        ph = conditions.ph
        slope = conditions.slope_mean_deg

        # Categorical levels
        if water_stress >= 70:
            stress_level = "CRITICAL"
        elif water_stress >= 55:
            stress_level = "HIGH"
        elif water_stress >= 40:
            stress_level = "MODERATE"
        else:
            stress_level = "LOW"

        if flood_risk >= 70:
            flood_level = "CRITICAL"
        elif flood_risk >= 55:
            flood_level = "HIGH"
        elif flood_risk >= 40:
            flood_level = "MODERATE"
        else:
            flood_level = "LOW"

        irrig_adv = self.synthesize_irrigation_advisory(stress_level, flood_level, tds)

        water_summary = WatershedWaterSummary(
            water_stress_score=water_stress,
            water_stress_level=stress_level,
            flood_risk_score=flood_risk,
            flood_risk_level=flood_level,
            rainfall_mm=conditions.rainfall_mm,
            rainfall_anomaly_sigma=conditions.rainfall_anomaly_sigma,
            wqi=conditions.wqi,
            wqi_category=conditions.wqi_category,
            tds_mg_l=tds,
            ph=ph,
            slope_mean_deg=slope,
            dominant_lulc=conditions.dominant_lulc,
            irrigation_advisory=irrig_adv
        )

        scored_crops: List[CropRecommendation] = []
        for crop in REGIONAL_CROPS:
            stress_fit = self.calculate_water_stress_fit(crop, water_stress)
            rf_fit = self.calculate_rainfall_anomaly_fit(crop, rf_anom)
            wq_fit = self.calculate_water_quality_fit(crop, tds, ph)
            flood_fit = self.calculate_flood_risk_fit(crop, flood_risk, water_stress)
            slope_fit = self.calculate_slope_fit(crop, slope)

            composite = (
                self.w_stress * stress_fit
                + self.w_rainfall * rf_fit
                + self.w_wq * wq_fit
                + self.w_flood * flood_fit
                + self.w_slope * slope_fit
            )
            composite = round(min(100.0, max(0.0, composite)), 1)
            tier = self.get_suitability_tier(composite)

            rationale = crop["stress_rationale_template"].format(
                water_stress=round(water_stress, 1),
                tds=round(tds, 1),
                ph=round(ph, 2),
                flood=round(flood_risk, 1)
            )

            scored_crops.append(
                CropRecommendation(
                    crop_name=crop["crop_name"],
                    local_name=crop["local_name"],
                    category=crop["category"],
                    season=crop["season"],
                    suitability_score=composite,
                    suitability_tier=tier,
                    water_requirement_mm=f"{crop['base_water_min_mm']} - {crop['base_water_max_mm']} mm",
                    water_tier=crop["water_tier"],
                    water_stress_rationale=rationale,
                    recommended_irrigation=crop["recommended_irrigation"],
                    salinity_tolerance=crop["salinity_tolerance"],
                    risk_management_tips=crop["risk_management"],
                    key_advantages=crop["key_advantages"]
                )
            )

        scored_crops.sort(key=lambda c: c.suitability_score, reverse=True)

        # Caution crops
        caution_crops: List[CropCaution] = []
        for caution in CAUTION_CROP_REGISTRY:
            thresh = caution["critical_water_stress_threshold"]
            if water_stress >= thresh:
                hazard_level = "CRITICAL_RISK" if water_stress >= 65 else "HIGH_RISK"
                hazard_msg = (
                    f"Water Stress score is {water_stress}/100, exceeding sustainable threshold "
                    f"({thresh}/100). Requires {caution['water_needed_mm']}."
                )
                caution_crops.append(
                    CropCaution(
                        crop_name=caution["crop_name"],
                        risk_level=hazard_level,
                        water_deficit_hazard=hazard_msg,
                        depletion_impact=caution["depletion_impact"],
                        alternative_suggestion=caution["alternative_suggestion"]
                    )
                )

        # Tailored conservation practices
        conservation_practices = [
            "In-situ soil moisture conservation using Broad Bed and Furrow (BBF) systems",
            "Plastic or organic straw mulching to suppress evaporative loss by up to 35%",
            "Farm pond water harvesting for life-saving supplemental micro-irrigation",
        ]
        if slope > 6.0:
            conservation_practices.append(f"Contour bunding and vegetative barriers across catchment slopes ({slope:.1f}° slope)")
        if tds > 800:
            conservation_practices.append(f"Gypsum application and periodic flushing to counter elevated TDS ({tds:.0f} mg/L)")
        if flood_risk > 50:
            conservation_practices.append("Excavation and desilting of drainage channels to prevent localized inundation")

        return water_summary, scored_crops, caution_crops, conservation_practices
