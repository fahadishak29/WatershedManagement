"""
Example 2: Evaluation by Micro-Watershed Identifier or Code.

Demonstrates looking up pre-indexed benchmark micro-watersheds (e.g. Shiggaon Taluk).
"""

from crop_intelligence import CropAdvisor

def main():
    advisor = CropAdvisor()

    # Look up by display code (e.g. 4D4F2m3) or canonical ID (g_mws.240575)
    mws_code = "4D4F2m3"
    print(f"Looking up advisory for micro-watershed: {mws_code}...")

    advisory = advisor.get_crop_advisory(mws_code)
    if not advisory:
        print(f"Catchment {mws_code} not found.")
        return

    print(f"\nResolved ID: {advisory.id} | Display Code: {advisory.MWS}")
    print(f"Water Stress Score: {advisory.water_summary.water_stress_score:.1f}/100")
    print(f"Top Recommended Crop: {advisory.recommended_crops[0].crop_name} ({advisory.recommended_crops[0].suitability_score:.1f}%)")

if __name__ == "__main__":
    main()
