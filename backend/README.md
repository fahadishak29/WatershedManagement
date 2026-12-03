# JalDrishti Backend API

The backend subsystem of JalDrishti is a high-performance, asynchronous REST API built with **FastAPI** and **Python 3.11/3.12**. It serves as the analytical middleware connecting geospatial datasets, machine learning inference engines, IoT telemetry streams, and database stores to the Next.js frontend.

---

## 1. Module Purpose & Responsibilities

The backend delivers data-driven decision support across the 66 micro-watersheds of Shiggaon Taluk:

- **Lifecycle Model Management:** Loading and caching GIS vector layers, feature matrices, and trained machine learning artifacts into memory on server startup for sub-millisecond route response.
- **Micro-Watershed Routing:** Exposing unified profiles that merge administrative metadata, hydrological codes, Model 1 LULC class distributions, and Model 2 multi-hazard risk scores.
- **Live IoT Ingestion & Inference:** Ingesting sensor telemetry from field nodes via REST, executing real-time Isolation Forest anomaly detection, computing compound-event hazard levels, and persisting state.
- **Geocoded Photo Evidence:** Exposing endpoints to ingest, validate, and retrieve geotagged field survey photos linked to micro-watersheds and satellite classifications.
- **Water Quality & Crop Intelligence:** Serving calculated Water Quality Index (WQI) ratings and evaluating regional crop suitability rules against micro-watershed water stress and soil parameters.
- **Reporting & Data Export:** Generating basin-level executive summaries, catchment profiles, and downloadable CSV/JSON exports for district administration.

---

## 2. Architecture & Communication with Other Modules

The backend strictly implements the **Adapter Pattern** to achieve clean separation of concerns between raw I/O and HTTP delivery:

```
FastAPI Router Layer (backend/api/routes/)
  ├── watersheds.py   (/api/v1/watersheds)
  ├── telemetry.py    (/api/v1/telemetry)
  ├── evidence.py     (/api/v1/field-observations)
  ├── gis.py          (/api/v1/gis)
  ├── water_quality.py(/api/v1/water-quality)
  ├── reports.py      (/api/v1/reports)
  ├── crops.py        (/api/v1/crops)
  └── database.py     (/api/v1/database)
           │
           ▼
Domain Adapters Layer (backend/api/adapters/)
  ├── GISAdapter            (GeoPackage vector parsing & GeoJSON reprojection)
  ├── Model1Adapter         (Sentinel-2 LULC zonal statistics & class shares)
  ├── Model2Adapter         (Composite risk matrices & monthly historical trends)
  ├── LiveIoTInferenceEngine(Real-time Isolation Forest ML anomaly scoring)
  ├── GeoCodedAdapter       (EXIF coordinate validation & STRtree spatial join)
  ├── WaterQualityAdapter   (Weighted Arithmetic WQI & deterministic simulation)
  ├── CropAdvisorAdapter    (Rule-based suitability matrix for 13 regional crops)
  └── ReportsAdapter        (In-memory multi-adapter synthesis & tabular export)
           │
           ▼
Underlying Data Storage (GeoPackage, CSV, Joblib, SQLite / PostgreSQL)
```

### Key Architectural Safeguards
1. **Dynamic Root Anchoring:** Paths to datasets, frontend assets, and model weights are resolved using dynamic repository root discovery rather than brittle static directory depth traversals (`.parents[N]`).
2. **In-Memory Lifespan Caching:** Heavy GeoPackage and CSV feature matrices are loaded once during `lifespan(app)` startup and attached to `app.state.adapters`.
3. **Decoupled Database Operation:** The API operates seamlessly from flat-file GeoPackages and CSVs without requiring a live PostgreSQL instance. When PostgreSQL/PostGIS is available, database sync endpoints enable bidirectional replication.

---

## 3. Directory Structure

```text
backend/
├── api/
│   ├── adapters/                  # Domain-specific data and ML adapters
│   │   ├── crop_advisor_adapter.py# 13-crop agricultural suitability engine
│   │   ├── geocoded_adapter.py    # Geotagged observation pipeline bridge
│   │   ├── gis_adapter.py         # GeoPackage reader & EPSG:4326 GeoJSON emitter
│   │   ├── iot_inference_engine.py# Real-time IoT anomaly & disturbance engine
│   │   ├── model1_adapter.py      # LULC zonal stats and confidence reader
│   │   ├── model2_adapter.py      # Risk scoring engine v4 interface
│   │   ├── reports_adapter.py     # Basin-wide synthesis & CSV formatter
│   │   └── water_quality_adapter.py# WQI calculator & simulation provider
│   ├── routes/                    # FastAPI route modules
│   │   ├── crops.py               # Crop advisory catalog and MWS recommendations
│   │   ├── database.py            # PostGIS database health, sync, and summaries
│   │   ├── evidence.py            # Field photo observation upload & querying
│   │   ├── gis.py                 # Vector boundary and study area endpoints
│   │   ├── reports.py             # Basin and per-watershed diagnostic reports
│   │   ├── telemetry.py           # Real-time IoT ingestion & simulation
│   │   ├── water_quality.py       # Water Quality Index summaries and profiles
│   │   └── watersheds.py          # Master micro-watershed profiles & lists
│   ├── main.py                    # Application factory, lifespan, CORS, route mounts
│   └── schemas.py                 # Pydantic v2 schemas and request/response models
├── database/                      # Relational / Spatial Database Management
│   ├── config.py                  # Database connection settings & .env parser
│   ├── init_db.py                 # PostGIS schema and table creation
│   ├── models.py                  # 5 SQLAlchemy models (MicroWatershed, RiskHistory, etc.)
│   ├── session.py                 # Engine creation and sessionmaker factory
│   └── sync.py                    # Sync utility transferring GPKG data to PostGIS
├── models/                        # Serialized ML Model Artifacts
│   └── model2_live_iot_isolation_forest.joblib  # Trained live IoT anomaly model
├── tests/                         # Backend Pytest Test Suites (7 test modules)
└── db                             # Symbolic link pointing to backend/database
```

---

## 4. Dependencies

The backend requires Python 3.11 or 3.12 with standard geospatial C-libraries (`gdal`, `geos`, `proj`):

```bash
pip install fastapi uvicorn pydantic pydantic-settings
pip install geopandas rasterio shapely pyogrio
pip install numpy pandas scikit-learn joblib
pip install sqlalchemy geoalchemy2 psycopg2-binary
pip install pytest httpx
```

---

## 5. Configuration Requirements

The backend reads configuration settings from the root `.env` file via `backend/database/config.py`:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `POSTGRES_USER` | `postgres` | Database username |
| `POSTGRES_PASSWORD` | `postgres` | Database password |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_DB` | `jaldrishti` | Database name |
| `DATABASE_URL` | *(None)* | Direct URI overriding individual parameters |
| `DB_POOL_SIZE` | `10` | SQLAlchemy connection pool size |
| `DB_MAX_OVERFLOW` | `20` | Maximum overflow connections |
| `DB_AUTO_SYNC_ON_STARTUP` | `false` | When true, synchronizes GPKG data to PostGIS on startup |

*Note: If no PostgreSQL database is running, the backend seamlessly falls back to flat-file GeoPackage and CSV data sources.*

---

## 6. Setup & Running Instructions

### Launching the Development Server
From the repository root with virtual environment activated:
```bash
source .venv/bin/activate
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Accessing Interactive Documentation
- OpenAPI / Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc UI: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- Health Check: [http://localhost:8000/api/v1/database/health/db](http://localhost:8000/api/v1/database/health/db)

---

## 7. API Route Reference

| Method | Endpoint | Description | Key Query / Body Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/watersheds` | List all 66 micro-watersheds with summary scores | `?risk_category=HIGH&dominant_lulc=Agriculture` |
| `GET` | `/api/v1/watersheds/{id}` | Detailed profile for a specific MWS | Path `id`: e.g., `g_mws.240575` or `4D4F2m3` |
| `GET` | `/api/v1/watersheds/basin/summary` | Aggregate catchment-wide KPIs and statistics | None |
| `POST` | `/api/v1/telemetry` | Ingest live IoT sensor reading from hardware | Body: `IoTReading` JSON payload |
| `POST` | `/api/v1/telemetry/infer` | Dry-run live anomaly inference without saving | Body: `IoTReading` JSON payload |
| `GET` | `/api/v1/telemetry/latest` | Retrieve current buffer of live IoT readings | None |
| `GET` | `/api/v1/gis/mws-boundaries` | GeoJSON polygon feature collection of all 66 MWS | None (EPSG:4326 GeoJSON) |
| `GET` | `/api/v1/gis/study-area` | GeoJSON boundary of Shiggaon Taluk | None (EPSG:4326 GeoJSON) |
| `GET` | `/api/v1/water-quality/summary` | Catchment-wide WQI distribution summary | None |
| `GET` | `/api/v1/water-quality/{id}` | Specific WQI readings and parameter breakdown | Path `id`: e.g., `g_mws.240575` |
| `GET` | `/api/v1/crops/{id}` | Crop recommendations for a micro-watershed | Path `id`: e.g., `g_mws.240575` |
| `GET` | `/api/v1/crops/catalog` | Complete catalog of 13 regional crops and rules | None |
| `GET` | `/api/v1/reports/basin` | Synthesized decision-support report for basin | None |
| `GET` | `/api/v1/reports/basin/csv` | Downloadable CSV format of basin report | None |
| `GET` | `/api/v1/reports/mws/{id}` | In-depth diagnostic report for an MWS | Path `id`: e.g., `g_mws.240575` |
| `GET` | `/api/v1/field-observations` | List verified geocoded field observations | `?mws_id=g_mws.240575` |
| `POST`| `/api/v1/field-observations/upload`| Upload geotagged JPEG images for pipeline processing | Multipart form with image files |
| `GET` | `/api/v1/database/health/db` | Database connection status and pool health | None |

---

## 8. Input & Output Formats

### Canonical MWS Identifier Contract
All endpoints respect the two-tier identity contract:
```json
{
  "id": "g_mws.240575",
  "MWS": "4D4F2m3",
  "area_km2": 14.85,
  "risk_score": 58.4,
  "risk_category": "HIGH"
}
```

### Telemetry Ingestion Payload (`POST /api/v1/telemetry`)
```json
{
  "device_id": "ESP32_NODE_01",
  "mws_id": "g_mws.240575",
  "rainfall_mm": 42.5,
  "soil_moisture_pct": 82.0,
  "water_level_m": 2.45,
  "turbidity_ntu": 185.0,
  "ph": 6.8,
  "temperature_c": 26.5
}
```

### Telemetry Response Payload
```json
{
  "status": "success",
  "timestamp": "2026-11-20T10:15:00Z",
  "live_risk_score": 73.2,
  "live_risk_category": "CRITICAL",
  "ml_anomaly_score": 88.5,
  "compound_alert_level": "HIGH ALERT",
  "signals": ["extreme_rainfall", "soil_saturation"]
}
```

---

## 9. Testing Instructions

Run the backend test suite verifying adapters, routing, IoT scoring, and database models:

```bash
source .venv/bin/activate
PYTHONPATH=. pytest backend/tests -v
```

### Test Scope:
- `test_adapters_and_api.py`: Validates instantiation of all 8 adapters, confirms API endpoints return HTTP 200 with valid Pydantic schemas, and verifies the canonical MWS ID mapping.
- `test_live_iot_telemetry.py`: Exercises `LiveIoTInferenceEngine`, validating rainfall Z-score calculations, disturbance weighting, Isolation Forest anomaly scoring, and compound alert escalation.
- `test_crop_advisor.py`: Verifies crop suitability constraints against soil and water stress variables across all 13 crops.
- `test_database.py`: Tests SQLite fallback schema creation, spatial multi-polygon serialization, and record synchronization.

---

## 10. Known Limitations

1. **CORS In Development:** Wildcard `"*"` is currently enabled in `main.py` for local frontend development. For production deployments, specify allowed domain origins.
2. **Authentication:** Endpoints currently operate without authentication tokens. API keys or JWT tokens should be implemented before exposing to public networks.
3. **Simulated Water Quality Fallback:** Water quality parameters default to deterministic simulation when live physical hardware telemetry is unavailable.
