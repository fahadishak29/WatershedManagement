"""
Command-Line Interface for Crop Intelligence.

Usage:
  python -m crop_intelligence.cli catalog
  python -m crop_intelligence.cli caution
  python -m crop_intelligence.cli evaluate --water-stress 65 --tds 600 --slope 5.0
  python -m crop_intelligence.cli mws 4D4F2m3
"""

import sys
import argparse
import json
from .advisor import CropAdvisor
from .models import WatershedConditions

def main():
    parser = argparse.ArgumentParser(
        prog="crop-intelligence",
        description="Agro-Hydrological Crop Intelligence & Decision Support CLI"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Command: catalog
    parser_cat = subparsers.add_parser("catalog", help="List all regional crops in catalog")
    parser_cat.add_argument("--json", action="store_true", help="Output raw JSON")

    # Command: caution
    parser_caut = subparsers.add_parser("caution", help="List restricted high-water caution crops")
    parser_caut.add_argument("--json", action="store_true", help="Output raw JSON")

    # Command: evaluate
    parser_eval = subparsers.add_parser("evaluate", help="Directly evaluate suitability for conditions")
    parser_eval.add_argument("--water-stress", type=float, required=True, help="Water stress score (0-100)")
    parser_eval.add_argument("--flood-risk", type=float, default=30.0, help="Flood risk score (0-100)")
    parser_eval.add_argument("--rainfall-anomaly", type=float, default=0.0, help="Rainfall anomaly sigma (-3 to +3)")
    parser_eval.add_argument("--tds", type=float, default=450.0, help="Total Dissolved Solids in mg/L")
    parser_eval.add_argument("--ph", type=float, default=7.2, help="pH level (0-14)")
    parser_eval.add_argument("--slope", type=float, default=4.5, help="Catchment slope in degrees")
    parser_eval.add_argument("--top", type=int, default=5, help="Number of top crops to display")
    parser_eval.add_argument("--json", action="store_true", help="Output raw JSON")

    # Command: mws
    parser_mws = subparsers.add_parser("mws", help="Evaluate benchmark micro-watershed by ID or code")
    parser_mws.add_argument("identifier", type=str, help="Micro-watershed ID (e.g. g_mws.240575) or MWS code (e.g. 4D4F2m3)")
    parser_mws.add_argument("--top", type=int, default=5, help="Number of top crops to display")
    parser_mws.add_argument("--json", action="store_true", help="Output raw JSON")

    # Command: list-mws
    subparsers.add_parser("list-mws", help="List all pre-indexed benchmark micro-watersheds")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    advisor = CropAdvisor()

    if args.command == "catalog":
        crops = advisor.get_catalog()
        if args.json:
            print(json.dumps(crops, indent=2))
        else:
            print(f"\nRegional Crop Catalog ({len(crops)} crops):")
            print("-" * 75)
            for c in crops:
                print(f"• {c['crop_name']} ({c['local_name']})")
                print(f"  Category: {c['category']} | Season: {c['season']} | Water: {c['water_tier']} ({c['base_water_min_mm']}-{c['base_water_max_mm']} mm)")
                print(f"  Max Slope: {c['max_slope']}° | Max TDS: {c['max_tds']} mg/L")
                print()

    elif args.command == "caution":
        caution = advisor.get_caution_crops()
        if args.json:
            print(json.dumps(caution, indent=2))
        else:
            print(f"\nRestricted / Caution Crop Registry ({len(caution)} crops):")
            print("-" * 75)
            for c in caution:
                print(f"⚠️  {c['crop_name']}")
                print(f"   Critical Stress Threshold: {c['critical_water_stress_threshold']}/100")
                print(f"   Water Demand: {c['water_needed_mm']}")
                print(f"   Impact: {c['depletion_impact']}")
                print(f"   Eco Alternative: {c['alternative_suggestion']}")
                print()

    elif args.command == "evaluate":
        cond = WatershedConditions(
            water_stress_score=args.water_stress,
            flood_risk_score=args.flood_risk,
            rainfall_anomaly_sigma=args.rainfall_anomaly,
            tds_mg_l=args.tds,
            ph=args.ph,
            slope_mean_deg=args.slope,
        )
        adv = advisor.evaluate_conditions(cond)
        if args.json:
            print(adv.model_dump_json(indent=2))
        else:
            _print_advisory_cli(adv, top_n=args.top)

    elif args.command == "mws":
        adv = advisor.get_crop_advisory(args.identifier)
        if not adv:
            print(f"Error: Micro-watershed '{args.identifier}' not found in pre-indexed catalog.", file=sys.stderr)
            sys.exit(1)
        if args.json:
            print(adv.model_dump_json(indent=2))
        else:
            _print_advisory_cli(adv, top_n=args.top)

    elif args.command == "list-mws":
        mws_list = advisor.list_available_watersheds()
        print(f"\nPre-Indexed Micro-Watersheds ({len(mws_list)} catchments):")
        print("-" * 50)
        for item in mws_list:
            print(f"• ID: {item['id']:<16} Code: {item['mws_code']}")

def _print_advisory_cli(adv, top_n: int = 5):
    ws = adv.water_summary
    print("\n" + "=" * 75)
    print(f"CROP INTELLIGENCE ADVISORY · {adv.MWS} ({adv.id})")
    print("=" * 75)
    print(f"💧 Water Stress Score: {ws.water_stress_score:.1f}/100 ({ws.water_stress_level})")
    print(f"🌊 Flood Risk Score:   {ws.flood_risk_score:.1f}/100 ({ws.flood_risk_level})")
    print(f"🧪 Salinity (TDS):     {ws.tds_mg_l:.0f} mg/L | pH: {ws.ph:.2f}")
    print(f"⛰️ Mean Slope:         {ws.slope_mean_deg:.1f}°")
    print(f"📢 Irrigation Advisory: {ws.irrigation_advisory}")
    print("-" * 75)
    print(f"Top {top_n} Recommended Crops:")
    for i, c in enumerate(adv.recommended_crops[:top_n], 1):
        print(f"  {i}. {c.crop_name} ({c.local_name})")
        print(f"     Suitability: {c.suitability_score:.1f}% [{c.suitability_tier}] | Water: {c.water_requirement_mm} ({c.water_tier})")
        print(f"     Irrigation:  {c.recommended_irrigation}")
        print(f"     Rationale:   {c.water_stress_rationale}")

    if adv.caution_crops:
        print("-" * 75)
        print(f"⚠️  RESTRICTED / HIGH-RISK CROPS ({len(adv.caution_crops)} flagged):")
        for c in adv.caution_crops:
            print(f"  • {c.crop_name} [{c.risk_level}]")
            print(f"    Hazard:      {c.water_deficit_hazard}")
            print(f"    Alternative: {c.alternative_suggestion}")

    print("-" * 75)
    print("Recommended Conservation Practices:")
    for p in adv.conservation_practices:
        print(f"  ✔ {p}")
    print("=" * 75 + "\n")

if __name__ == "__main__":
    main()
