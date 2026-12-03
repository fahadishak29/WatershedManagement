# JalDrishti Backend Test Suite

The `backend/tests/` directory contains automated unit and integration tests for the JalDrishti FastAPI backend, domain adapters, database models, real-time IoT inference engines, crop suitability rules, and 3D terrain analytical algorithms.

---

## 1. Test Inventory & Architecture

The test suite consists of 7 specialized test modules:

| Test File | Target Subsystem | Key Verifications | Test Count |
| :--- | :--- | :--- | :---: |
| `test_adapters_and_api.py` | FastAPI Routes & Domain Adapters | In-memory adapter initialization, canonical MWS identity contracts (`id` vs `MWS`), HTTP status codes, Pydantic response schema compliance. | ~35 |
| `test_live_iot_telemetry.py` | `LiveIoTInferenceEngine` | Seasonal baseline retrieval, rainfall Z-score anomalies, 4-signal disturbance formulas, Isolation Forest anomaly scoring, compound alert escalation. | ~25 |
| `test_crop_advisor.py` | `CropAdvisorAdapter` | Rule-based suitability logic across 13 regional Karnataka crops against water stress, soil texture, pH, and electrical conductivity. | ~20 |
| `test_database.py` | SQLAlchemy ORM & PostGIS | Table creation, SQLite fallback schema handling, spatial multi-polygon serialization, MWS record synchronization. | ~15 |
| `test_3d_terrain_dem.py` | 3D Elevation Preprocessing | Downsampling verification, elevation boundary calculations, nodata handling, JSON mesh grid consistency. | ~7 |
| `test_3d_slope_analysis.py` | Topographic Slope Derivatives | Slope calculation algorithms, gradient categorization, critical erosion angle thresholds. | ~6 |
| `test_3d_flood_scenario.py` | Dynamic Flood Inundation | Water plane elevation intersection algorithms, depression filling, low-lying catchment contour identification. | ~6 |

---

## 2. Dependencies & Prerequisites

Tests run using `pytest` and `httpx` (FastAPI TestClient) within the active Python virtual environment:
```bash
pip install pytest httpx
```

---

## 3. Running the Test Suite

From the project root:

```bash
source .venv/bin/activate

# Run all backend tests
python -m pytest backend/tests -v

# Run with concise summary
python -m pytest backend/tests -q

# Run a specific test suite
python -m pytest backend/tests/test_live_iot_telemetry.py -v
```

---

## 4. Current Test Results & Baseline Integrity

In the development environment:
```text
110 passed, 4 failed, 1 skipped in ~9.9s
```

### Explanation of the 4 Failed Tests:
The 4 failures correspond strictly to pre-existing upstream missing binary assets that are omitted from standard Git tracking due to size:
1. `backend/tests/test_3d_flood_scenario.py::test_production_models_and_source_dem_unchanged`: Asserts the presence of the full $2.06\text{ MB}$ raw DEM GeoTIFF `Shiggaon_Taluk_DEM_GLO30.tif`.
2. `backend/tests/test_3d_slope_analysis.py::test_source_dem_and_production_models_untouched`: Same raw DEM file assertion.
3. `backend/tests/test_3d_terrain_dem.py::test_source_dem_untouched`: Same raw DEM file assertion.
4. `backend/tests/test_adapters_and_api.py::test_model1_artifact_unchanged`: Asserts the presence of `model1/models/lulc_random_forest.joblib` at the legacy path.

**Zero test regressions exist in application logic, API routing, database schema, crop recommendations, or IoT inference.**

---

## 5. Writing New Tests

When adding new tests:
1. Import `TestClient` from `fastapi.testclient` and instantiate against `backend.api.main:app`.
2. Use dynamic repository root discovery (`REPO_ROOT`) rather than fixed `.parents[N]` depth traversals.
3. Validate both `id` (e.g., `g_mws.240575`) and `MWS` (e.g., `4D4F2m3`) to maintain the canonical identity contract.
