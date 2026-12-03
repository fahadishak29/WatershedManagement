# Model 1 — Sentinel-2 LULC Classification

The `ml/lulc/` module implements the **Model 1 Land Use and Land Cover (LULC)** classification engine for the Shiggaon Taluk study area in Karnataka, India. It processes multi-spectral satellite imagery to map land cover into 5 canonical classes at 10-meter spatial resolution and aggregates zonal statistics for all 66 SLUSI micro-watersheds.

---

## 1. Module Purpose & Responsibilities

- **High-Resolution Surface Mapping:** Classifies Sentinel-2 Level-2A imagery into 5 distinct environmental classes: Forest, Agriculture, Water, Built-up, and Barren Land.
- **Spectral Feature Extraction:** Combines raw multi-spectral bands with physical vegetation, water, and soil indices (NDVI, NDWI, NDBI, BSI).
- **Leakage-Free Supervised Learning:** Trains a 200-tree Random Forest classifier using 300-meter spatial block splits to eliminate spatial autocorrelation leakage.
- **Hydrological Zonal Aggregation:** Computes class surface area ($\text{km}^2$), percentage coverage, dominant class, and spatial reliability flags across each of the 66 micro-watersheds.
- **Production Asset Delivery:** Emits classified GeoTIFFs, prediction confidence rasters, confusion matrices, and tabular CSVs for backend and GIS consumption.

---

## 2. Methodology & Mathematical Formulation

### Target Land-Cover Classes
| Class ID | Class Label | Description |
| :---: | :--- | :--- |
| `1` | **Forest** | Deciduous, evergreen, semi-evergreen forest canopy and dense scrub woodlands |
| `2` | **Agriculture** | Irrigated cropland, rainfed agricultural fields, fallow farming plots |
| `3` | **Water** | Permanent water bodies, irrigation tanks, check-dam reservoirs, river courses |
| `4` | **Built-up** | Village settlements, towns, roads, paved yards, rural dwellings |
| `5` | **Barren** | Exposed rocky terrain, bare soil, eroded wasteland, dry stream beds |

### Input Bands & Spectral Feature Engineering (9 Features)
Native 10m Sentinel-2 bands (`B02` Blue, `B03` Green, `B04` Red, `B08` Near-Infrared) are combined with 20m `B11` (Shortwave-Infrared, bilinearly resampled to 10m) to derive 4 diagnostic indices:

$$\text{NDVI} = \frac{\text{B08} - \text{B04}}{\text{B08} + \text{B04} + \epsilon} \quad \text{(Vegetation Vigor)}$$

$$\text{NDWI} = \frac{\text{B03} - \text{B08}}{\text{B03} + \text{B08} + \epsilon} \quad \text{(Water Bodies)}$$

$$\text{NDBI} = \frac{\text{B11} - \text{B08}}{\text{B11} + \text{B08} + \epsilon} \quad \text{(Built-up / Impervious)}$$

$$\text{BSI} = \frac{(\text{B11} + \text{B04}) - (\text{B08} + \text{B02})}{(\text{B11} + \text{B04}) + (\text{B08} + \text{B02}) + \epsilon} \quad \text{(Bare Soil)}$$

*A floating-point epsilon ($\epsilon = 10^{-7}$) guarantees numerical safety against zero-division.*

### Spatial Block Anti-Leakage Split
Instead of naïve random pixel partitioning (which produces artificial test scores by placing adjacent, correlated pixels into train and test sets), the study area is partitioned into a uniform **$300\text{ m} \times 300\text{ m}$ spatial block grid**. A fixed 25% of entire spatial blocks are held out deterministically (`random_state=42`), establishing an average 30-pixel physical barrier between training and testing observations.

---

## 3. Architecture & Pipeline Stages

The pipeline executes through 10 deterministic stages orchestrated by `run_pipeline.py`:

```
Stage 1: Load Shiggaon Boundary (EPSG:32643)
   │
Stage 2: Windowed Read & Mosaic of ESA WorldCover 2021 (Tiles N12E075 & N15E075)
   │     • Remap 11 WorldCover classes to 5 target classes
   │     • Exclude ambiguous Shrubland (20) & Grassland (30) from training
   │
Stage 3: Load Sentinel-2 L2A Bands (B02, B03, B04, B08, B11)
   │
Stage 4: Feature Stack Assembly (9 spectral features, float32)
   │
Stage 5: Stratified Block Sampling (15,000 samples: 3,000/class, 300m spatial split)
   │     • 10,988 Train Samples / 4,012 Held-out Test Samples
   │
Stage 6: RandomForestClassifier Training (200 trees, random_state=42)
   │
Stage 7: Model Evaluation (Metrics evaluated against WorldCover pseudo-ground-truth)
   │
Stage 8: Full-Scene Raster Prediction & Confidence Estimation (GeoTIFF)
   │
Stage 9: Quality & Nodata Boundary Validation
   │
Stage 10: Zonal Statistics Computation across 66 SLUSI Micro-Watersheds
```

---

## 4. Directory Structure

```text
ml/lulc/
├── config.yaml                    # Pipeline constants, hyperparameters, paths, band mappings
├── run_pipeline.py                # End-to-end 10-stage execution pipeline
├── requirements.txt               # Module dependencies (rasterio, geopandas, etc.)
├── MODEL1_3_FINALIZATION_REPORT.md# Candidate Model 1.3 multi-temporal evaluation
├── PACKAGE_MANIFEST.md            # File inventory and checksums
├── PROJECT_DATA_MANIFEST.md       # Quick reference production summary
├── data/                          # Input data directory
│   ├── raw/
│   │   ├── sentinel2/             # B02.tif, B03.tif, B04.tif, B08.tif, B11.tif
│   │   ├── study_area/            # shiggaon_boundary.gpkg
│   │   ├── micro_watersheds/      # shiggaon_micro_watersheds.gpkg (66 polygons)
│   │   └── reference_lulc/        # ESA WorldCover tiles (N12E075, N15E075)
│   └── processed/                 # Remapped WorldCover rasters
├── models/                        # Persisted production model weights
│   ├── lulc_random_forest.joblib  # Trained Scikit-Learn Random Forest model (54.3 MB)
│   └── model_metadata.json        # Training parameters, features, and timestamps
├── outputs/                       # Final analytical deliverables
│   ├── lulc_prediction.tif        # 10m Classified GeoTIFF (Classes 1–5, 0=NoData)
│   ├── lulc_confidence.tif        # Per-pixel prediction probability raster
│   ├── lulc_prediction.png        # Colorized preview of classified raster
│   ├── micro_watershed_lulc_statistics.csv # 66 MWS area, %, dominant class, coverage
│   ├── class_statistics.csv       # Basin-wide class area and percentage breakdown
│   ├── classification_report.csv  # Precision, recall, and F1 per class
│   ├── confusion_matrix.png       # 5x5 Normalized confusion matrix graphic
│   ├── metadata.json              # Full provenance record and run metrics
│   └── demo_report.json / .md     # Executive summary report
├── experiments_v2/                # Model 1.3 multi-temporal experiment artifacts
└── src/                           # 12 Pipeline source modules
    ├── config.py                  # YAML configuration reader
    ├── prepare_study_area.py      # Boundary geometry validator
    ├── prepare_reference.py       # Windowed WorldCover mosaic and remapping
    ├── features.py                # Spectral index calculations
    ├── sampling.py                # Spatial block split and stratified sampler
    ├── train.py                   # Random Forest fitting and joblib serialization
    ├── evaluate.py                # Confusion matrix and score computation
    ├── predict.py                 # Full-raster chunked prediction
    ├── validate_output.py         # Nodata and value range checks
    └── zonal_statistics.py        # Micro-watershed intersection and reporting
```

---

## 5. Dependencies & Environment

Model 1 requires Python 3.11/3.12 with GDAL/GEOS support:
```bash
pip install rasterio geopandas shapely scikit-learn numpy pandas pyyaml matplotlib
```

---

## 6. Setup & Execution Instructions

From the project root:
```bash
# 1. Activate environment
source .venv/bin/activate

# 2. Execute the complete pipeline
cd ml/lulc
python run_pipeline.py
```

### Running the Candidate Model 1.3 (Multi-Temporal Variant)
Model 1.3 stacks two cloud-free Sentinel-2 acquisitions (pre-monsoon Date 1 + post-monsoon Date 2) to capture seasonal crop phenology:
```bash
python run_t2_fullscene.py
```

---

## 7. Performance & Verification Metrics

*Evaluated on the held-out spatial test set (4,012 samples across independent 300m blocks):*

| Class | Precision | Recall | F1-Score | Agreement with WorldCover |
| :--- | :---: | :---: | :---: | :--- |
| **Forest** | 0.93 | 0.89 | **0.91** | High canopy contrast in NIR/Red |
| **Agriculture** | 0.72 | 0.77 | **0.75** | Moderate confusion with Built-up/fallow soil |
| **Water** | 0.91 | 0.79 | **0.85** | Strong NDWI separation |
| **Built-up** | 0.76 | 0.76 | **0.76** | Spectral overlap with dry fallow fields |
| **Barren** | 0.70 | 0.81 | **0.76** | Minor confusion with dry seasonal waterbodies |
| **Overall** | — | — | **0.805** | Macro-F1: 0.807, Weighted-F1: 0.807 |

> [!NOTE]
> Candidate **Model 1.3 (T2 Multi-Temporal)** elevates overall accuracy to **86.53%** and Macro-F1 to **86.33%** by resolving single-season Agriculture $\leftrightarrow$ Built-up confusion through temporal NDVI variance.

---

## 8. Integration Interfaces

Model 1 outputs are integrated into the broader platform through `backend/api/adapters/model1_adapter.py`:
- `Model1Adapter.get_mws_stats(mws_id)`: Supplies per-class percentages and dominant LULC to `/api/v1/watersheds/{id}`.
- `Model1Adapter.get_basin_summary()`: Delivers aggregate forest, agriculture, and water coverage to `/api/v1/watersheds/basin/summary`.
- `LULCQuery` in `gis/processing/geo_coded_photos/src/lulc_query.py`: Queries `outputs/lulc_prediction.tif` to ground-truth field photos against satellite predictions.

---

## 9. Testing Instructions

Run the Model 1 unit test suite:
```bash
cd ml/lulc
python -m pytest tests/ -v
```

Tests validate:
- `test_features.py`: Numerical stability of NDVI, NDWI, NDBI, BSI (safe division against zero).
- `test_labels.py`: WorldCover class remapping rules and ambiguous class exclusion.
- `test_output.py`: Raster bounds, spatial projection (EPSG:32643), and pixel range constraints ($[0, 5]$).

---

## 10. Known Limitations

1. **Pseudo-Ground-Truth Reference:** Models are evaluated against ESA WorldCover 2021 reference labels (which possess an independent accuracy ceiling of ~76.7%), not in-situ field survey coordinates.
2. **Built-up & Barren Over-Prediction:** In the single-date model, equal-count stratified sampling coupled with balanced weights slightly over-predicts rare classes (Built-up and Barren) relative to regional prevalence.
3. **Partial Sentinel-2 Scene Coverage:** The provided satellite scene only covers a portion of the broader $966.22\text{ km}^2$ micro-watershed extent. Catchments on the periphery carry a `LOW` or `INSUFFICIENT_DATA` flag in `micro_watershed_lulc_statistics.csv`. Downstream consumers must check the `pct_of_watershed_within_raster_extent` column.
