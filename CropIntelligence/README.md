# Crop Intelligence Module

**Agro-Hydrological Decision Support & Regional Crop Suitability Evaluation Engine**  
*A modular, standalone package for watershed intelligence and sustainable agricultural planning.*

---

## 1. Overview

The **Crop Intelligence Module** evaluates localized micro-watershed hydrology, soil characteristics, terrain constraints, and climatic stress to produce calibrated crop suitability scores and water conservation prescriptions.

Originally developed for the **Shiggaon Taluk Basin** (Haveri District, Karnataka Zone 8 / Northern Transition Zone), this package is designed to be **completely standalone, portable, and easily integrated** into any watershed management or precision agriculture platform.

### Core Capabilities:
- **13 Regional Crops Evaluated:** Calibrated for Karnataka Zone 8, including the GI-tagged **Byadgi Chilli**, drought-resilient millets (**Sorghum/Jowar**, **Bajra**, **Ragi**), pulses (**Chickpea**, **Tur**), cash crops (**Bt Cotton**, **Sunflower**, **Soybean**, **Maize**, **Groundnut**, **Pomegranate**), and lowland flood cultivars (**Wetland Paddy**).
- **Restricted / Caution Crop Registry:** Automatic risk flags for high-water depleting crops (**Sugarcane**, **Traditional Flood Paddy**, **Cavendish Banana**) when watershed moisture stress exceeds sustainable thresholds.
- **5-Factor Multi-Criteria Scoring:** Scientifically balances water stress, rainfall anomaly, TDS salinity & pH, flood/inundation hazard, and terrain slope.
- **Dynamic Actionable Prescriptions:** Synthesizes catchment-level irrigation guidance and tailored soil/moisture conservation practices (contour bunding, broad bed & furrow, mulching, gypsum treatment).
- **Zero-Dependency Standalone Mode:** Comes pre-loaded with baseline environmental features for all **66 Shiggaon micro-watersheds**, plus direct evaluation support for any arbitrary catchment conditions worldwide.

---

## 2. Mathematical Scoring Model

The engine scores candidate crops using a multi-criteria weighted algorithm:

$$\text{Composite Score} = 0.35 \times \text{WaterStressFit} + 0.20 \times \text{RainfallAnomalyFit} + 0.20 \times \text{WaterQualityFit} + 0.15 \times \text{FloodRiskFit} + 0.10 \times \text{SlopeFit}$$

Where:
- $\text{WaterQualityFit} = 0.65 \times \text{TDS\_Fit} + 0.35 \times \text{pH\_Fit}$
- **Suitability Tiers:**
  - **$\ge 82.0\%$**: `OPTIMAL`
  - **$\ge 70.0\%$**: `HIGHLY_SUITABLE`
  - **$\ge 55.0\%$**: `MODERATELY_SUITABLE`
  - **$\ge 40.0\%$**: `CONDITIONAL`
  - **$< 40.0\%$**: `NOT_RECOMMENDED`

---

## 3. Directory Layout

```text
crop_intelligence/
├── README.md                          # Package documentation
├── pyproject.toml                     # Modern Python packaging configuration
├── setup.py                           # Setup script
├── requirements.txt                   # Minimal dependencies (FastAPI, Pydantic)
│
├── crop_intelligence/                 # Core Python Library
│   ├── __init__.py                    # Public API exports
│   ├── catalog.py                     # 13 regional crops & 3 caution crops
│   ├── models.py                      # Pydantic schemas (Advisory, Recommendations, Summary)
│   ├── engine.py                      # 5-factor suitability scoring engine
│   ├── advisor.py                     # CropAdvisor service & data provider integration
│   ├── cli.py                         # CLI tool (catalog, caution, evaluate, mws)
│   │
│   ├── api/                           # Standalone REST API Microservice
│   │   ├── __init__.py
│   │   ├── app.py                     # FastAPI application
│   │   └── routes.py                  # API routes (/catalog, /evaluate, /{mws_id})
│   │
│   └── data/                          # Reference Datasets
│       ├── crops_catalog.json         # JSON catalog of all 13 crops
│       ├── crops_catalog.csv          # CSV tabular catalog
│       ├── caution_crops.json         # Restricted crops registry
│       └── sample_watersheds.json     # Pre-indexed benchmark profiles for 66 catchments
│
├── frontend/                          # React / Next.js Components & Locales
│   ├── README.md                      # Frontend setup guide
│   ├── types.ts                       # TypeScript interfaces
│   ├── components/
│   │   ├── CropSuggestions.tsx        # Card list widget with filters & accordion
│   │   └── CropIntelligenceScreen.tsx # Full dashboard screen
│   └── locales/
│       ├── en.json                    # English strings
│       ├── kn.json                    # Kannada strings
│       └── hi.json                    # Hindi strings
│
├── tests/                             # Automated Test Suite (25/25 passing)
│   ├── test_catalog.py
│   ├── test_engine.py
│   ├── test_advisor.py
│   ├── test_api.py
│   └── test_cli.py
│
└── examples/                          # Ready-to-Run Scripts
    ├── 01_direct_evaluation.py        # Evaluate custom soil/water conditions
    ├── 02_watershed_evaluation.py     # Evaluate by catchment ID
    ├── 03_run_api_server.py           # Launch FastAPI microservice on :8001
    └── 04_batch_evaluate_csv.py       # Batch evaluate all catchments
```

---

## 4. Quickstart Guide

### Installation
```bash
cd crop_intelligence
pip install -e .
```

### 1. Direct Python Evaluation
```python
from crop_intelligence import CropAdvisor, WatershedConditions

advisor = CropAdvisor()

# Evaluate custom watershed parameters
conditions = WatershedConditions(
    water_stress_score=68.0,      # 0 to 100
    flood_risk_score=20.0,       # 0 to 100
    rainfall_anomaly_sigma=-1.1, # standard deviations
    tds_mg_l=600.0,              # Total Dissolved Solids (mg/L)
    ph=7.2,                      # pH
    slope_mean_deg=4.5           # slope angle
)

advisory = advisor.evaluate_conditions(conditions)

print(f"Top Recommended: {advisory.recommended_crops[0].crop_name}")
print(f"Suitability: {advisory.recommended_crops[0].suitability_score}%")
print(f"Irrigation: {advisory.water_summary.irrigation_advisory}")
```

### 2. Micro-Watershed Lookup (Pre-Indexed Benchmark)
```python
# Look up Shiggaon golden catchment 4D4F2m3 / g_mws.240575
advisory = advisor.get_crop_advisory("4D4F2m3")

for crop in advisory.recommended_crops[:3]:
    print(f"• {crop.crop_name}: {crop.suitability_score}% [{crop.suitability_tier}]")
```

### 3. Command-Line Interface (CLI)
```bash
# View regional crop catalog
python -m crop_intelligence.cli catalog

# View caution crops
python -m crop_intelligence.cli caution

# Evaluate custom conditions
python -m crop_intelligence.cli evaluate --water-stress 75 --tds 800 --slope 5.0

# Lookup by watershed ID or code
python -m crop_intelligence.cli mws 4D4F2m3
```

### 4. Running the REST API Microservice
```bash
python examples/03_run_api_server.py
# Or with uvicorn:
uvicorn crop_intelligence.api.app:app --host 0.0.0.0 --port 8001 --reload
```
Interactive OpenAPI Swagger documentation will be available at:
`http://localhost:8001/docs`

---

## 5. Connecting Custom Data Providers

In a new watershed platform, you can plug in your own database, GIS layer, or ML model:

```python
from crop_intelligence import CropAdvisor, WatershedConditions

def my_watershed_database_provider(identifier: str) -> WatershedConditions:
    # Query your database or GIS layer
    row = db.query(identifier)
    return WatershedConditions(
        water_stress_score=row.water_stress,
        flood_risk_score=row.flood_risk,
        rainfall_anomaly_sigma=row.rainfall_anomaly,
        tds_mg_l=row.tds,
        ph=row.ph,
        slope_mean_deg=row.slope,
        dominant_lulc=row.dominant_lulc
    )

advisor = CropAdvisor(data_provider=my_watershed_database_provider)
advisory = advisor.get_crop_advisory("MWS_REGION_99")
```

---

## 6. Running Tests
```bash
pytest tests -v
```
All **25 unit and integration tests** verify:
- Regional catalog completeness, constraints, and GI tags.
- Mathematical scoring weights and multi-criteria tiers.
- High water stress, drought, and flood penalty behaviors.
- Salinity and slope tolerance limits.
- REST API routes, schemas, and error responses.
- CLI execution and outputs.
