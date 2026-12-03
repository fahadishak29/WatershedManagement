# Model 2 — Watershed Multi-Hazard Risk Scoring Engine V4

The `ml/watershed_risk/` module implements **Model 2**, the multi-hazard environmental risk scoring and anomaly detection engine of JalDrishti. It synthesizes digital terrain models, soil physical properties, stream drainage density, 10-year monthly precipitation records (2015–2025), MODIS NDVI vegetation vigor time-series, and Model 1 LULC class fractions into monthly composite risk profiles for all 66 SLUSI micro-watersheds of Shiggaon Taluk.

---

## 1. Module Purpose & Responsibilities

- **Multi-Hazard Environmental Risk Scoring:** Computes monthly composite risk scores (0–100 scale) capturing Water Stress, Flash Flood/Runoff Hazard, and Ecosystem/Anthropogenic Pressure.
- **Unsupervised Anomaly Detection:** Applies a Scikit-Learn `IsolationForest` across 26 environmental variables to identify abnormal hydrological and climatic departures.
- **Conservation Intervention Matrix:** Automatically maps risk severity profiles into localized soil and water conservation engineering interventions (check-dams, farm ponds, percolation tanks, contour bunds).
- **Edge Telemetry Blending:** Integrates live rainfall, soil saturation, water level, and turbidity streams from IoT field nodes into real-time hazard adjustments.
- **Temporal Anti-Leakage Split:** Partitions 10 years of monthly data strictly along time boundaries (training $\le 2023$, holdout validation $\ge 2024$).

---

## 2. Mathematical Formulation & Architecture

The production **Risk Engine V4** (`scripts/21_risk_engine_v4.py`) uses a two-stage hybrid formulation combining percentile-ranked composite indices with an unsupervised machine learning residual adjustment:

```
Multi-Source Raw Features (26 variables)
  │
  ├─► Terrain & Hydrology  (Slope, DEM elevation, drainage density)
  ├─► Soil Physical Matrix (Clay %, sand %, silt %, depth)
  ├─► Climate Time-Series  (Monthly rainfall, max daily rain, rainy days)
  ├─► Satellite Indices    (MODIS NDVI, rolling rainfall anomalies)
  └─► Model 1 LULC Ratios  (Forest %, agriculture %, built-up %, barren %)
        │
        ▼
Percentile Ranking (rank(pct=True) × 100 within seasonal cohort)
        │
        ├─► 1. Water Stress Score (WS)
        ├─► 2. Flood Risk Score (FR)
        └─► 3. Ecosystem Risk Score (ER)
        │
        ▼
Base Risk Formulation (0–100 scale)
Base Risk = 0.40 × WS + 0.35 × FR + 0.25 × ER
        │
        ▼
Unsupervised Isolation Forest ML Anomaly Engine (26 features)
ML Adjustment = ((anomaly_score - 50) / 50) × 7.0   (bounded ±7.0 points)
        │
        ▼
Final Risk Score = clip(Base Risk + ML Adjustment, 0, 100)
```

### Component Formulas

#### 1. Water Stress Score ($WS$)
Evaluates meteorological drought, soil moisture deficit, and vegetative stress:
$$WS = 0.40 \times (100 - P_{\text{rain}}) + 0.30 \times (100 - P_{\text{NDVI}}) + 0.30 \times (100 - P_{\text{rain\_anomaly}})$$
*Where $P_x$ represents the percentile rank of variable $x$.*

#### 2. Flood Risk Score ($FR$)
Evaluates storm runoff accumulation and flash flood potential:
$$FR = 0.30 \times P_{\text{max\_daily\_rain}} + 0.25 \times P_{\text{daily\_anomaly}} + 0.15 \times P_{\text{rainy\_days}} + 0.20 \times P_{\text{slope}} + 0.10 \times P_{\text{drainage\_density}}$$

#### 3. Ecosystem Pressure Score ($ER$)
Evaluates vegetative degradation, agricultural expansion, and impervious settlement pressure:
$$ER = 0.30 \times P_{\text{builtup}} + 0.25 \times P_{\text{agriculture}} + 0.20 \times (100 - P_{\text{forest}}) + 0.25 \times (100 - P_{\text{NDVI}})$$

#### 4. Live Edge Telemetry Adjustment
When physical IoT sensors transmit readings, the live engine applies an immediate perturbation:
$$\text{IoT Disturbance} = 0.35 \times I_{\text{rain\_anomaly}} + 0.30 \times I_{\text{soil\_saturation}} + 0.20 \times I_{\text{water\_level}} + 0.15 \times I_{\text{turbidity}}$$
$$\text{Live Risk} = \text{clip}(\text{Final Risk} + \text{IoT Disturbance} \times 15.0, 0, 100)$$

---

## 3. Risk Threshold Categorization

Risk scores map to four operational decision categories:

| Score Range | Category | Recommended Action |
| :---: | :---: | :--- |
| **$< 40$** | **LOW** | Routine conservation monitoring; seasonal maintenance of water harvesting structures. |
| **$40 - 55$** | **MODERATE** | Pre-monsoon desiltation; contour bunding; drought-tolerant crop scheduling. |
| **$55 - 70$** | **HIGH** | Priority engineering interventions: check-dam construction and farm pond excavation. |
| **$\ge 70$** | **CRITICAL** | Immediate structural stabilization, gully plugging, emergency flood/drought alerts. |

---

## 4. Directory Structure

```text
ml/watershed_risk/
├── models/
│   └── model2_live_iot_isolation_forest.joblib  # Trained live IoT anomaly model (4.2 MB)
└── scripts/                       # 25 Sequential pipeline and modeling scripts
    ├── 01_extract_dem_features.py       # Computes mean elevation per MWS from DEM
    ├── 02_extract_slope_features.py     # Derives slope percentiles and mean slope
    ├── 03_extract_hydrology.py          # Computes stream length and drainage density
    ├── 04_extract_soil_features.py      # Extracts clay, sand, silt, and soil depth
    ├── 05_merge_terrain_features.py     # Merges DEM, slope, and soil matrices
    ├── 06_merge_rainfall_ndvi.py        # Assembles CHIRPS rainfall & MODIS NDVI
    ├── 15_integrate_model1.py           # Ingests Model 1 LULC class fractions
    ├── 18_temporal_anomalies_robust.py  # Computes rolling precipitation anomalies
    ├── 21_risk_engine_v4.py             # Core production risk calculation pipeline
    ├── 22_validate_risk_engine_v4.py    # Holdout validation script (2024–2025)
    ├── 23_intervention_engine.py        # Generates conservation recommendations CSV
    ├── 24_iot_risk_engine.py            # Real-time IoT disturbance calculation logic
    └── 25_train_live_ml_model.py        # Fits and exports production Isolation Forest
```

---

## 5. Dependencies

The module runs under Python 3.11/3.12:
```bash
pip install pandas numpy scikit-learn joblib geopandas
```

---

## 6. Execution & Usage Instructions

To regenerate the risk assessment tables and train the production anomaly model:

```bash
source .venv/bin/activate
cd ml/watershed_risk/scripts

# 1. Run the Risk Engine V4 pipeline
python 21_risk_engine_v4.py

# 2. Validate against holdout set
python 22_validate_risk_engine_v4.py

# 3. Generate intervention recommendations matrix
python 23_intervention_engine.py

# 4. Train the real-time IoT Isolation Forest model
python 25_train_live_ml_model.py
```

### Analytical Outputs Created:
- `data/processed/risk_assessment_v4.csv`: Master monthly risk time-series for all 66 micro-watersheds (2015–2025).
- `data/processed/intervention_recommendations_v1.csv`: Micro-watershed intervention matrix (priority, structure type, target coordinates).
- `ml/watershed_risk/models/model2_live_iot_isolation_forest.joblib`: Serialized anomaly detector.

---

## 7. Integration with FastAPI Backend

The backend consumes Model 2 outputs via:
- `Model2Adapter` (`backend/api/adapters/model2_adapter.py`): Ingests `risk_assessment_v4.csv` and the master GeoPackage `Shiggaon_Model2_GIS_Integration_66_SPATIAL_FINAL.gpkg` to serve `/api/v1/watersheds`, `/api/v1/watersheds/{id}`, and historical risk trend charts.
- `LiveIoTInferenceEngine` (`backend/api/adapters/iot_inference_engine.py`): Loads `model2_live_iot_isolation_forest.joblib` and baseline seasonal medians to execute live anomaly scoring on incoming telemetry.

---

## 8. Known Limitations

1. **Relative vs. Absolute Risk:** Risk scores reflect percentile-based relative rankings within the Shiggaon agro-climatic zone. A score of 70 indicates higher relative stress than 70% of historical observations, not an absolute flood volume or drought probability.
2. **Assumed Component Weights:** The baseline risk weights ($0.40 \times \text{Water Stress} + 0.35 \times \text{Flood Risk} + 0.25 \times \text{Ecosystem}$) are based on watershed engineering literature and regional domain expertise; they have not been fine-tuned using longitudinal socio-economic crop yield losses.
3. **Data Integrity Note:** Early legacy iterations of `risk_assessment_v4.csv` contained duplicate header rows from concatenated script runs. The current backend adapter sanitizes repeated headers automatically during loading.
