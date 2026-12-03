"""
Example 4: Batch Evaluation of Watersheds from JSON or CSV.

Demonstrates batch scoring all catchments and outputting summary statistics.
"""

import json
from crop_intelligence import CropAdvisor

def main():
    advisor = CropAdvisor()
    watersheds = advisor.list_available_watersheds()

    print(f"Batch evaluating {len(watersheds)} micro-watersheds...\n")
    results = []
    for item in watersheds[:10]:  # Evaluate first 10 as demo
        adv = advisor.get_crop_advisory(item["id"])
        if adv:
            top_crop = adv.recommended_crops[0]
            results.append({
                "mws": adv.MWS,
                "id": adv.id,
                "water_stress": adv.water_summary.water_stress_score,
                "top_crop": top_crop.crop_name,
                "score": top_crop.suitability_score,
                "caution_count": len(adv.caution_crops)
            })

    print(f"{'MWS Code':<10} {'Water Stress':<14} {'Top Crop':<32} {'Score':<8} {'Caution':<8}")
    print("-" * 75)
    for r in results:
        print(f"{r['mws']:<10} {r['water_stress']:<14.1f} {r['top_crop']:<32} {r['score']:<8.1f} {r['caution_count']:<8}")

if __name__ == "__main__":
    main()
