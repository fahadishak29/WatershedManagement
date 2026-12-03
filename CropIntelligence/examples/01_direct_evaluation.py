"""
Example 1: Direct Evaluation of Custom Catchment Conditions.

Demonstrates how to evaluate crop suitability directly by supplying
hydrological, soil salinity, rainfall anomaly, and terrain metrics.
"""

from crop_intelligence import CropAdvisor, WatershedConditions

def main():
    advisor = CropAdvisor()

    # Define custom watershed conditions (e.g. moderate drought with low salinity)
    conditions = WatershedConditions(
        water_stress_score=68.5,            # High water stress (0-100)
        flood_risk_score=22.0,             # Low flood risk (0-100)
        rainfall_anomaly_sigma=-1.2,       # Deficit rainfall (-1.2 standard deviations)
        tds_mg_l=620.0,                    # Moderate TDS (mg/L)
        ph=7.3,                            # Neutral-alkaline soil water pH
        slope_mean_deg=5.2,                # Moderate slope (degrees)
        dominant_lulc="Agriculture"
    )

    print("Evaluating custom watershed conditions...")
    advisory = advisor.evaluate_conditions(conditions, identifier="custom_catchment_01", mws_code="MWS_DEMO")

    print("\n--- Catchment Water Summary ---")
    ws = advisory.water_summary
    print(f"Water Stress: {ws.water_stress_score:.1f}/100 ({ws.water_stress_level})")
    print(f"Flood Risk:   {ws.flood_risk_score:.1f}/100 ({ws.flood_risk_level})")
    print(f"Salinity:     {ws.tds_mg_l:.0f} mg/L TDS | pH: {ws.ph:.2f}")
    print(f"Advisory:     {ws.irrigation_advisory}")

    print("\n--- Top 5 Recommended Crops ---")
    for i, crop in enumerate(advisory.recommended_crops[:5], 1):
        print(f"{i}. {crop.crop_name} ({crop.local_name})")
        print(f"   Suitability: {crop.suitability_score:.1f}% [{crop.suitability_tier}]")
        print(f"   Water Demand: {crop.water_requirement_mm} ({crop.water_tier})")
        print(f"   Irrigation:  {crop.recommended_irrigation}")
        print(f"   Rationale:   {crop.water_stress_rationale}\n")

    print("--- Restricted High-Risk Crops ---")
    for c in advisory.caution_crops:
        print(f"⚠️  {c.crop_name} [{c.risk_level}]")
        print(f"   Hazard:      {c.water_deficit_hazard}")
        print(f"   Alternative: {c.alternative_suggestion}\n")

    print("--- Targeted Conservation Protocols ---")
    for p in advisory.conservation_practices:
        print(f"✔ {p}")

if __name__ == "__main__":
    main()
