# JalDrishti 3D Visualization Subsystem

The `visualization/` subsystem prepares spatial elevation data for client-side WebGL rendering. It bridges high-resolution digital elevation rasters with browser-based 3D terrain viewers, supporting interactive slope analysis and dynamic flood inundation simulations.

---

## 1. Module Purpose & Responsibilities

- **Digital Elevation Downsampling:** Preprocesses the authoritative 30-meter **Copernicus GLO-30 DEM** into an optimized, lightweight grid suitable for real-time WebGL rendering in Three.js without client lag.
- **Micro-Watershed Hypsometric Statistics:** Derives minimum, maximum, mean elevation, and slope gradient metrics per micro-watershed.
- **Client Asset Generation:** Emits `frontend/public/data/shiggaon_dem_terrain.json` ($667\text{ KB}$), containing the downsampled elevation matrix, geographic bounds, and per-watershed elevation lookups.
- **Dynamic Inundation Modeling:** Provides the data foundation for `frontend/components/Gis3DTerrain.tsx`, enabling users to manipulate an interactive flood water level slider to visualize catchment runoff pathways and low-lying submergence zones.

---

## 2. Communication with Other Modules

```
Copernicus GLO-30 DEM Raster (30m GeoTIFF)
             │
             ▼
visualization/three_d/prepare_3d_terrain_data.py
(bilinear resampling to 120×120 grid & zonal masking)
             │
             ▼
frontend/public/data/shiggaon_dem_terrain.json (Client Asset)
             │
             ▼
Three.js Client Component (frontend/components/Gis3DTerrain.tsx)
             ├── PlaneGeometry with displacement vertices
             ├── Slope-based color shaders
             ├── Vectorized stream drainage overlay
             └── Dynamic semi-transparent flood water plane
```

---

## 3. Directory Structure

```text
visualization/
└── three_d/
    └── prepare_3d_terrain_data.py   # DEM downsampling and JSON generator pipeline
```

---

## 4. Dependencies

The terrain generator requires Python with geospatial raster tools:
```bash
pip install rasterio geopandas numpy pandas shapely
```

---

## 5. Configuration Requirements

- **Target Grid Dimensions:** Default $120 \times 120$ vertices (balances topographic relief against 60 FPS client WebGL performance).
- **Study Area Boundary File:** `gis/datasets/01_STUDY_AREA/Shiggaon_Taluk_Boundary.gpkg`.
- **Source Elevation Raster:** Copernicus GLO-30 DEM (`data/raw/Shiggaon_Taluk_DEM_GLO30/` or `gis/datasets/05_TERRAIN/`).

---

## 6. Execution Instructions

To regenerate the 3D terrain JSON from source GeoTIFFs:
```bash
source .venv/bin/activate
python visualization/three_d/prepare_3d_terrain_data.py
```

### Generated Asset:
- **`frontend/public/data/shiggaon_dem_terrain.json`** ($667\text{ KB}$): Directly consumed by the Next.js frontend on page load.

---

## 7. Input & Output Formats

### 1. Source Raster Input
- Single-band 32-bit floating-point Copernicus GLO-30 GeoTIFF (EPSG:32643).

### 2. Output Data Contract (`shiggaon_dem_terrain.json`)
```json
{
  "bounds": {
    "min_lat": 14.8512,
    "max_lat": 15.1543,
    "min_lng": 75.0512,
    "max_lng": 75.3984
  },
  "grid_size": [120, 120],
  "elevation_range": {
    "min_m": 542.0,
    "max_m": 789.0
  },
  "elevations": [
    [584.2, 585.1, 586.0, "..."],
    ["..."]
  ],
  "mws_stats": {
    "g_mws.240575": {
      "MWS": "4D4F2m3",
      "min_elevation_m": 560.5,
      "max_elevation_m": 612.0,
      "mean_elevation_m": 584.2,
      "mean_slope_deg": 3.45
    }
  }
}
```

---

## 8. Client-Side Features in `Gis3DTerrain.tsx`

1. **Orbit Controls:** Rotate, pan, and tilt around the Shiggaon terrain relief.
2. **Exaggeration Slider:** Adjust vertical elevation exaggeration ($1\times$ to $5\times$) to accentuate subtle micro-watershed drainage divides.
3. **Flood Simulation Slider:** Elevate a simulated water plane from $540\text{ m}$ to $750\text{ m}$ to dynamically observe potential check-dam overflow routes and flood-prone agricultural valleys.
4. **Slope Contours:** Colorizes steep terrain slopes ($>15^\circ$) in warning tones to highlight areas vulnerable to severe soil erosion.

---

## 9. Testing Instructions

Test terrain data generation and simulation algorithms via backend test suites:
```bash
source .venv/bin/activate
PYTHONPATH=. pytest backend/tests/test_3d_terrain_dem.py backend/tests/test_3d_slope_analysis.py backend/tests/test_3d_flood_scenario.py -v
```

---

## 10. Known Limitations

1. **Bilinear Downsampling:** The 3D mesh is downsampled for smooth $60\text{ FPS}$ browser rendering; fine-scale gully features ($<30\text{ m}$) are smoothed out.
2. **Planar Projection Approximation:** The Three.js viewer maps coordinates into a flat Cartesian space; sufficient for local taluk scale ($\sim 30\text{ km} \times 30\text{ km}$), but not intended for continental projections.
