"""
Authoritative Regional Crop Catalog for Shiggaon Taluk / Northern Transition Zone
(Karnataka Agro-Climatic Zone 8).
"""

from typing import List, Dict, Any, Optional

REGIONAL_CROPS: List[Dict[str, Any]] = [
    {
        "id": "byadgi_chilli",
        "crop_name": "Byadgi Chilli",
        "local_name": "ಬ್ಯಾಡಗಿ ಮೆಣಸಿನಕಾಯಿ (GI Tag)",
        "category": "High-Value Cash Crop / Spice",
        "season": "Kharif / Late Kharif",
        "base_water_min_mm": 500,
        "base_water_max_mm": 650,
        "water_tier": "MODERATE",
        "min_water_stress": 10,
        "max_water_stress": 68,
        "optimal_water_stress": (30, 52),
        "max_flood_risk": 55,
        "optimal_ph_range": (6.2, 7.8),
        "max_tds": 850,
        "max_slope": 8.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Drip irrigation with fertigation & plastic mulching",
        "key_advantages": [
            "GI-tagged signature commercial crop of Haveri district with high market price premium",
            "High oleoresin and low pungency suited for food extraction and export",
            "Responds excellently to micro-drip fertigation with 40% water savings"
        ],
        "risk_management": "Use raised beds to prevent damping-off in case of erratic runoff; avoid overhead sprinkler.",
        "stress_rationale_template": "Suited for current catchment moisture ({water_stress}/100 stress); drip irrigation optimizes yield without straining local water budget."
    },
    {
        "id": "sorghum_jowar",
        "crop_name": "Sorghum (Jowar / Maldandi)",
        "local_name": "ಜೋಳ (Maldandi M35-1)",
        "category": "Cereals & Millets",
        "season": "Kharif / Rabi",
        "base_water_min_mm": 350,
        "base_water_max_mm": 450,
        "water_tier": "LOW",
        "min_water_stress": 30,
        "max_water_stress": 90,
        "optimal_water_stress": (50, 75),
        "max_flood_risk": 60,
        "optimal_ph_range": (6.0, 8.5),
        "max_tds": 1250,
        "max_slope": 10.0,
        "salinity_tolerance": "High",
        "recommended_irrigation": "Protective / deficit furrow irrigation at panicle initiation & grain filling",
        "key_advantages": [
            "Extreme drought resilience with deep root system and waxy leaf cuticle",
            "Tolerates saline/high-TDS water where other crops fail",
            "Dual-purpose: essential nutritious food grain + vital drought-season livestock fodder"
        ],
        "risk_management": "Practice broad bed and furrow (BBF) planting to conserve in-situ rainwater; sow early post-monsoon.",
        "stress_rationale_template": "Ideal champion crop for high water stress ({water_stress}/100); thrives under water deficit and tolerates moderate salinity."
    },
    {
        "id": "pearl_millet_bajra",
        "crop_name": "Pearl Millet (Bajra / Sajje)",
        "local_name": "ಸಜ್ಜೆ (Bajra / Sajje)",
        "category": "Cereals & Millets",
        "season": "Kharif / Summer",
        "base_water_min_mm": 250,
        "base_water_max_mm": 350,
        "water_tier": "VERY_LOW",
        "min_water_stress": 45,
        "max_water_stress": 95,
        "optimal_water_stress": (60, 85),
        "max_flood_risk": 45,
        "optimal_ph_range": (6.5, 8.4),
        "max_tds": 1100,
        "max_slope": 12.0,
        "salinity_tolerance": "High",
        "recommended_irrigation": "Rainfed; 1-2 life-saving sprinkler or furrow irrigations during prolonged dry spells",
        "key_advantages": [
            "Lowest water footprint among major food cereals (<300 mm total requirement)",
            "Climate-smart C4 photosynthesis with high temperature tolerance up to 42°C",
            "Short duration (75-85 days), fits tight rain windows"
        ],
        "risk_management": "Avoid waterlogged lowlands; ensure free surface drainage to protect shallow seedbeds.",
        "stress_rationale_template": "Top recommendation under critical water deficit ({water_stress}/100); safeguards farm income with minimal irrigation demand."
    },
    {
        "id": "finger_millet_ragi",
        "crop_name": "Finger Millet (Ragi)",
        "local_name": "ರಾಗಿ (Ragi)",
        "category": "Cereals & Millets",
        "season": "Kharif",
        "base_water_min_mm": 350,
        "base_water_max_mm": 450,
        "water_tier": "LOW",
        "min_water_stress": 25,
        "max_water_stress": 80,
        "optimal_water_stress": (45, 68),
        "max_flood_risk": 65,
        "optimal_ph_range": (5.5, 8.0),
        "max_tds": 950,
        "max_slope": 10.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Rainfed with supplemental furrow irrigation at tillering and flowering",
        "key_advantages": [
            "Rich in calcium, fiber, and micronutrients; steady local market demand",
            "Hardy root system binds topsoil on gentle-to-moderate watershed slopes",
            "Stores for years without chemical treatment, enhancing household food security"
        ],
        "risk_management": "Use line sowing or Guli ragi transplanting method to maximize moisture utilization.",
        "stress_rationale_template": "Robust grain choice for moderate-to-high water stress ({water_stress}/100); low water footprint and highly climate-resilient."
    },
    {
        "id": "chickpea_bengalgram",
        "crop_name": "Chickpea / Bengal Gram (Chana)",
        "local_name": "ಕಡಲೆ (JG-11 / Annigeri-1)",
        "category": "Pulses & Legumes",
        "season": "Rabi (Post-Monsoon)",
        "base_water_min_mm": 250,
        "base_water_max_mm": 350,
        "water_tier": "LOW",
        "min_water_stress": 30,
        "max_water_stress": 82,
        "optimal_water_stress": (48, 70),
        "max_flood_risk": 40,
        "optimal_ph_range": (6.5, 8.2),
        "max_tds": 750,
        "max_slope": 7.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Residual soil moisture; one critical pod-initiation irrigation via micro-sprinkler",
        "key_advantages": [
            "Fixes 40-50 kg atmospheric nitrogen per hectare, naturally restoring soil fertility",
            "Consumes minimal irrigation water by tapping deep residual soil moisture",
            "High protein pulse with guaranteed minimum support price (MSP)"
        ],
        "risk_management": "Strictly avoid waterlogging; seed treatment with Trichoderma against Fusarium wilt.",
        "stress_rationale_template": "Optimal post-monsoon pulse for current water stress ({water_stress}/100); thrives on residual profile moisture."
    },
    {
        "id": "pigeonpea_tur",
        "crop_name": "Pigeonpea / Red Gram (Tur)",
        "local_name": "ತೊಗರಿ (TS-3R / GRG-811)",
        "category": "Pulses & Legumes",
        "season": "Kharif (Long Duration)",
        "base_water_min_mm": 400,
        "base_water_max_mm": 520,
        "water_tier": "LOW_MODERATE",
        "min_water_stress": 25,
        "max_water_stress": 78,
        "optimal_water_stress": (42, 65),
        "max_flood_risk": 50,
        "optimal_ph_range": (6.5, 8.2),
        "max_tds": 800,
        "max_slope": 8.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Protective irrigation at pod formation if terminal drought occurs",
        "key_advantages": [
            "Deep taproot (>2 meters) breaks plow pan and extracts subsoil water",
            "Superb intercropping partner with Jowar or Bajra (1:2 ratio)",
            "Heavy leaf fall provides green manure mulching to soil"
        ],
        "risk_management": "Nip apical buds at 45-50 days to stimulate secondary branching and flowering.",
        "stress_rationale_template": "Deep-rooting pulse perfectly matched for water stress score {water_stress}/100; stabilizes farm revenue during dry spells."
    },
    {
        "id": "cotton_bt",
        "crop_name": "Cotton (Bt / Medium-Long Staple)",
        "local_name": "ಹತ್ತಿ (Cotton)",
        "category": "Commercial Fiber Crop",
        "season": "Kharif",
        "base_water_min_mm": 600,
        "base_water_max_mm": 750,
        "water_tier": "MODERATE",
        "min_water_stress": 15,
        "max_water_stress": 62,
        "optimal_water_stress": (30, 52),
        "max_flood_risk": 55,
        "optimal_ph_range": (6.5, 8.5),
        "max_tds": 1200,
        "max_slope": 6.0,
        "salinity_tolerance": "High",
        "recommended_irrigation": "Alternate furrow irrigation or drip systems with mulching",
        "key_advantages": [
            "High commercial value with ready local ginning infrastructure in Haveri/Ranebennur",
            "Deep taproot tolerates moderate soil salinity and intermittent water deficits",
            "High yield when supported with targeted micro-irrigation at boll formation"
        ],
        "risk_management": "Ensure adequate soil drainage; monitor sucking pests using integrated pest management.",
        "stress_rationale_template": "Sustainable cash crop for watershed stress score {water_stress}/100; strong root architecture withstands moderate dry periods."
    },
    {
        "id": "maize_corn",
        "crop_name": "Maize (Corn / Hybrid)",
        "local_name": "ಮೆಕ್ಕೆಜೋಳ (Hybrid Maize)",
        "category": "Cereals & Feed",
        "season": "Kharif / Rabi",
        "base_water_min_mm": 500,
        "base_water_max_mm": 700,
        "water_tier": "MODERATE",
        "min_water_stress": 10,
        "max_water_stress": 55,
        "optimal_water_stress": (25, 45),
        "max_flood_risk": 58,
        "optimal_ph_range": (6.0, 7.8),
        "max_tds": 850,
        "max_slope": 6.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Furrow irrigation every 10-12 days; ensure moisture at critical tasseling/silking",
        "key_advantages": [
            "Rapid biomass generation with high grain yield per unit area",
            "Huge industrial demand from starch and poultry feed manufacturers",
            "Fits well in crop rotation before Rabi pulses"
        ],
        "risk_management": "Do not allow water stress during tasseling; ridge and furrow planting prevents both drought shock and root rot.",
        "stress_rationale_template": "Viable when water stress is controlled ({water_stress}/100); requires reliable irrigation scheduling during flowering."
    },
    {
        "id": "groundnut_peanut",
        "crop_name": "Groundnut (Peanut)",
        "local_name": "ಕಡಲೆಕಾಯಿ (TMV-2 / GPBD-4)",
        "category": "Oilseeds & Legumes",
        "season": "Kharif / Summer",
        "base_water_min_mm": 450,
        "base_water_max_mm": 580,
        "water_tier": "MODERATE",
        "min_water_stress": 15,
        "max_water_stress": 58,
        "optimal_water_stress": (28, 48),
        "max_flood_risk": 45,
        "optimal_ph_range": (6.0, 7.5),
        "max_tds": 650,
        "max_slope": 5.0,
        "salinity_tolerance": "Low-Moderate",
        "recommended_irrigation": "Sprinkler irrigation at pegging and pod-filling stages",
        "key_advantages": [
            "High-value edible oilseed + nutritious haulm fodder for livestock",
            "Enhances soil structure and fixes atmospheric nitrogen",
            "Rust-resistant varieties available from UAS Dharwad"
        ],
        "risk_management": "Apply gypsum (200 kg/ha) at flowering for pod filling; avoid saline or heavy crusting soils.",
        "stress_rationale_template": "Good fit for moderate moisture regimes ({water_stress}/100 stress); sprinkler irrigation maximizes pod recovery."
    },
    {
        "id": "soybean",
        "crop_name": "Soybean",
        "local_name": "ಸೋಯಾಬೀನ್ (JS-335 / DSb-21)",
        "category": "Oilseeds & Legumes",
        "season": "Kharif",
        "base_water_min_mm": 450,
        "base_water_max_mm": 600,
        "water_tier": "MODERATE",
        "min_water_stress": 15,
        "max_water_stress": 56,
        "optimal_water_stress": (25, 46),
        "max_flood_risk": 50,
        "optimal_ph_range": (6.2, 7.6),
        "max_tds": 750,
        "max_slope": 5.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Supplemental irrigation if dry spell exceeds 15 days during pod fill",
        "key_advantages": [
            "Dual revenue: high oil content (20%) + rich protein meal (40%)",
            "Early maturity (90-95 days) leaves time for a second Rabi crop",
            "Improves physical properties of black soils"
        ],
        "risk_management": "Use broad bed furrow (BBF) to prevent standing water while retaining rainwater.",
        "stress_rationale_template": "Balanced Kharif oilseed for moderate water stress ({water_stress}/100); best when rainfall anomaly is near baseline."
    },
    {
        "id": "sunflower_oilseed",
        "crop_name": "Sunflower (KBSH-41 / RSFH-130)",
        "local_name": "ಸೂರ್ಯಕಾಂತಿ (Sunflower)",
        "category": "Oilseeds & Commercial",
        "season": "Kharif / Rabi / Summer",
        "base_water_min_mm": 350,
        "base_water_max_mm": 500,
        "water_tier": "LOW_MODERATE",
        "min_water_stress": 20,
        "max_water_stress": 75,
        "optimal_water_stress": (35, 60),
        "max_flood_risk": 45,
        "optimal_ph_range": (6.5, 8.2),
        "max_tds": 850,
        "max_slope": 7.0,
        "salinity_tolerance": "Moderate",
        "recommended_irrigation": "Deficit furrow or sprinkler irrigation; critical stages are buttoning and seed development",
        "key_advantages": [
            "Drought-hardy oilseed with deep roots capable of extracting subsoil moisture",
            "High oil content (38-42%) with active local processing markets in Dharwad/Haveri",
            "Flexible photo-insensitive crop suited for both Kharif and post-monsoon Rabi planting"
        ],
        "risk_management": "Protect against moisture stress during capitulum (head) emergence and seed filling.",
        "stress_rationale_template": "Resilient oilseed well-aligned with moderate water stress ({water_stress}/100); low water footprint delivers dependable yields."
    },
    {
        "id": "pomegranate_horticulture",
        "crop_name": "Pomegranate (Bhagwa)",
        "local_name": "ದಾಳಿಂಬೆ (Bhagwa)",
        "category": "Dryland Horticulture",
        "season": "Perennial / Mrig Bahar",
        "base_water_min_mm": 350,
        "base_water_max_mm": 500,
        "water_tier": "LOW_MODERATE",
        "min_water_stress": 20,
        "max_water_stress": 75,
        "optimal_water_stress": (35, 62),
        "max_flood_risk": 40,
        "optimal_ph_range": (6.5, 8.5),
        "max_tds": 1200,
        "max_slope": 12.0,
        "salinity_tolerance": "High",
        "recommended_irrigation": "Precision drip irrigation (10-15 L/day/tree) with fertigation",
        "key_advantages": [
            "Thrives on sloping, gravelly soils and semi-arid micro-climates",
            "High drought and salinity tolerance; handles high-TDS irrigation water",
            "Exceptional economic return per cubic meter of water used"
        ],
        "risk_management": "Bacteriosis management with copper sprays; ensure strict root drainage.",
        "stress_rationale_template": "Premier horticultural choice for sloping terrain with water stress {water_stress}/100; highest economic return per drop of water."
    },
    {
        "id": "paddy_flood_lowland",
        "crop_name": "Paddy / Rice (Wetland / Flood Tolerant)",
        "local_name": "ಭತ್ತ (Swarna-Sub1 / Intan)",
        "category": "Cereals & Lowland Wetland",
        "season": "Kharif (Monsoon)",
        "base_water_min_mm": 1100,
        "base_water_max_mm": 1400,
        "water_tier": "VERY_HIGH",
        "min_water_stress": 0,
        "max_water_stress": 38,
        "optimal_water_stress": (10, 28),
        "max_flood_risk": 95,
        "optimal_ph_range": (5.5, 7.2),
        "max_tds": 600,
        "max_slope": 3.0,
        "salinity_tolerance": "Low-Moderate",
        "recommended_irrigation": "Alternate Wetting and Drying (AWD) or System of Rice Intensification (SRI)",
        "key_advantages": [
            "Utilizes excess streamflow and flood water in drainage valley bottoms",
            "Tolerates temporary submersion with Sub1 gene cultivars",
            "Staple cereal with established local mills"
        ],
        "risk_management": "Transition from continuous flooding to Alternate Wetting & Drying (AWD) to cut water use by 30%.",
        "stress_rationale_template": "Recommended strictly in low-lying valley bottoms with low water stress ({water_stress}/100) or high seasonal runoff."
    },
]

CAUTION_CROP_REGISTRY: List[Dict[str, Any]] = [
    {
        "crop_name": "Sugarcane (ಕಬ್ಬು)",
        "critical_water_stress_threshold": 42.0,
        "water_needed_mm": "1,800 - 2,500 mm/year",
        "depletion_impact": "Severe groundwater depletion, aquifer drawdown, and water table collapse for downstream farmers.",
        "alternative_suggestion": "Replace with Sorghum (Jowar) or Byadgi Chilli with precision drip systems."
    },
    {
        "crop_name": "Paddy under Flood Irrigation (ಸಾಂಪ್ರದಾಯಿಕ ಭತ್ತ)",
        "critical_water_stress_threshold": 45.0,
        "water_needed_mm": "1,200 - 1,500 mm",
        "depletion_impact": "Massive percolation and evaporative water loss under high water stress; rapid reservoir drying.",
        "alternative_suggestion": "Switch to Pearl Millet (Bajra), Maize on raised beds, or pulses."
    },
    {
        "crop_name": "Banana / Cavendish (ಬಾಳೆ)",
        "critical_water_stress_threshold": 48.0,
        "water_needed_mm": "1,500 - 2,200 mm",
        "depletion_impact": "Continuous high transpiration demands deplete farm ponds and shallow borewells rapidly.",
        "alternative_suggestion": "Opt for Pomegranate, Guava, or Tur (Pigeonpea) with drip fertigation."
    }
]

def get_crop_catalog() -> List[Dict[str, Any]]:
    """Returns the complete list of regional crops in the catalog."""
    return REGIONAL_CROPS

def get_crop_by_id(crop_id: str) -> Optional[Dict[str, Any]]:
    """Look up a regional crop by its unique ID."""
    for c in REGIONAL_CROPS:
        if c["id"] == crop_id:
            return c
    return None
