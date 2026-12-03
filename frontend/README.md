# JalDrishti Web Dashboard Frontend

The frontend subsystem of JalDrishti is a modern, single-page decision-support web application built with **Next.js 16 (App Router)**, **React 19**, **TypeScript**, and **Tailwind CSS**. It delivers high-resolution interactive geospatial mapping, 3D digital elevation visualization, IoT telemetry monitoring, crop suitability advisories, and administrative reports.

---

## 1. Module Purpose & Responsibilities

The frontend provides an intuitive operational interface for district collectors, watershed project directors, agricultural officers, and panchayat-level administrators:

- **Catchment & Watershed Health Dashboards:** Displaying aggregated basin-wide key performance indicators (KPIs) alongside individual diagnostics for each of the 66 micro-watersheds.
- **Interactive 2D Vector GIS:** Integrating Leaflet to render choropleth risk themes, micro-watershed boundaries, stream drainage networks, village locations, and geotagged field observations.
- **3D Digital Elevation Modeling:** Utilizing Three.js to render Copernicus GLO-30 elevation meshes with interactive slope visualization and dynamic flood inundation simulations.
- **Edge Telemetry HUD:** Displaying real-time sensor streams from ESP32 field units, highlighting compound-hazard alerts (Warning, High Alert, Emergency) and Isolation Forest anomaly scores.
- **Agricultural Decision Support:** Presenting rule-based crop suitability advisories for 13 regional Karnataka crops based on soil physical properties and prevailing water stress.
- **Bilingual Accessibility:** Supporting real-time interface switching between English and Kannada ($\text{ಕನ್ನಡ}$).

---

## 2. Communication with Other Modules

The frontend communicates with the FastAPI backend through a typed API client (`lib/api.ts`) designed with offline resilience:

```
                          Next.js App Router (app/page.tsx)
                                          │
                 +------------------------+------------------------+
                 │                        │                        │
                 ▼                        ▼                        ▼
       Leaflet 2D GIS Map         Three.js 3D Viewer      Crop Intelligence
      (components/GisMap.tsx)  (components/Gis3DTerrain.tsx)(components/CropSuggestions.tsx)
                 │                        │                        │
                 +------------------------+------------------------+
                                          │
                                          ▼
                         Bilingual Localization Provider
                            (lib/translations.ts)
                                          │
                                          ▼
                             Typed REST API Client
                                 (lib/api.ts)
                                          │  HTTP Requests (JSON / GeoJSON)
                                          ▼
                            FastAPI Backend Server
                            (http://localhost:8000)
```

- **Resilient Client Architecture:** Every network call in `lib/api.ts` uses the `safeFetch<T>()` wrapper, gracefully returning typed status flags (`available`, `loading`, `unavailable`, `no_data`) so the UI never crashes during backend downtime or missing datasets.
- **Client-Side Spatial Cache:** Authoritative GeoJSON boundaries and downsampled 3D elevation grids (`shiggaon_dem_terrain.json`) are cached in `public/data/` for rapid client rendering without redundant server roundtrips.
- **Token-Driven Styling:** Adheres to a customized natural-palette design system specified in `globals.css` with semantic CSS variables for environmental status (`status-valid`, `status-warning`, `status-critical`).

---

## 3. Directory Structure

```text
frontend/
├── app/                           # Next.js App Router root
│   ├── globals.css                # Tailwind utility definitions & semantic theme tokens
│   ├── layout.tsx                 # Root layout with font imports and metadata
│   └── page.tsx                   # Main dashboard component (~6935 lines)
├── components/                    # Feature & UI component library
│   ├── CropIntelligenceScreen.tsx # Dedicated crop intelligence container
│   ├── CropSuggestions.tsx        # 13-crop agricultural recommendation grid
│   ├── Gis3DTerrain.tsx           # Three.js 3D terrain mesh & flood simulator
│   ├── GisMap.tsx                 # Leaflet 2D vector & choropleth GIS map
│   ├── LanguageSelector.tsx       # English / Kannada language toggle
│   └── ui/                        # Radix UI and Shadcn component primitives
├── lib/                           # Core utilities and data contracts
│   ├── api.ts                     # 17 typed backend API fetcher functions
│   ├── translations.ts            # English & Kannada string localization tables
│   ├── types.ts                   # TypeScript interfaces matching backend schemas
│   └── utils.ts                   # Tailwind class merge helper (clsx + twMerge)
├── public/                        # Public assets and client-side datasets
│   ├── data/                      # Client-side spatial data assets
│   │   ├── shiggaon_dem_terrain.json    # Preprocessed 3D elevation grid (667 KB)
│   │   ├── shiggaon_rivers.geojson      # Vectorized stream drainage network (527 KB)
│   │   └── shiggaon_taluk_boundary.geojson # Taluk boundary polygon (47 KB)
│   ├── icon.svg                   # Platform logo
│   └── placeholder.svg            # UI fallback graphics
├── scripts/                       # Verification & testing scripts
│   ├── test-multilingual-screens.mjs # Translation coverage runner
│   └── verify-translations.mjs       # Localization dictionary validator
├── package.json                   # Dependencies and npm script targets
└── tsconfig.json                  # TypeScript compiler settings
```

---

## 4. Dependencies

The frontend relies on the modern Node.js ecosystem:

- **Framework:** `next` (`16.3.3`), `react` (`19.0.0`), `react-dom` (`19.0.0`)
- **Language & Types:** `typescript` (`5.7.3`), `@types/three` (`0.185.4`), `@types/node` (`24`)
- **Styling:** `tailwindcss` (`4.3.3`), `tailwind-merge` (`3.3.1`), `clsx` (`2.1.1`)
- **Visualization:** `three` (`0.185.1`) for 3D elevation; client-side Leaflet for 2D maps
- **UI & Icons:** `lucide-react` (`1.16.0`), `@base-ui/react` (`1.5.0`), `class-variance-authority` (`0.7.1`)

---

## 5. Configuration Requirements

The frontend configuration is managed via environment variables:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Target URL of the running FastAPI backend server |

To customize for local development or remote server deployment, create `.env.local` in the `frontend/` directory:
```bash
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > frontend/.env.local
```

---

## 6. Setup & Running Instructions

### Step 1: Install Node Dependencies
Ensure Node.js 20+ LTS is active:
```bash
cd frontend
npm install
```

### Step 2: Launch Development Server
```bash
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

### Step 3: Build for Production
```bash
npm run build
npm run start
```

---

## 7. Input & Output Formats

### 1. Ingested API Data Formats
- **Micro-Watershed Profile (`GET /api/v1/watersheds/{id}`):**
  ```json
  {
    "id": "g_mws.240575",
    "MWS": "4D4F2m3",
    "area_km2": 14.85,
    "risk_score": 58.4,
    "risk_category": "HIGH",
    "lulc": { "forest_pct": 24.5, "agriculture_pct": 62.1, "water_pct": 3.2, "builtup_pct": 6.8, "barren_pct": 3.4 },
    "soil": { "texture": "Clayey", "depth_cm": 95.0, "organic_carbon_pct": 0.65 }
  }
  ```
- **Live IoT Telemetry Stream (`GET /api/v1/telemetry/latest`):**
  ```json
  {
    "device_id": "ESP32_SHIGGAON_01",
    "rainfall_mm": 18.5,
    "soil_moisture_pct": 74.2,
    "water_level_m": 1.85,
    "turbidity_ntu": 42.0,
    "compound_alert_level": "WARNING"
  }
  ```

### 2. Client-Side GeoJSON Data Formats
- `public/data/shiggaon_taluk_boundary.geojson`: Standard EPSG:4326 GeoJSON Polygon.
- `public/data/shiggaon_rivers.geojson`: EPSG:4326 GeoJSON MultiLineString with `ORDER_` (Strahler stream orders 1–5).
- `public/data/shiggaon_dem_terrain.json`: Downsampled $120 \times 120$ float array of elevations in meters with geographic bounds.

---

## 8. Testing Instructions

Verify code formatting, type safety, and bilingual localization dictionaries:

```bash
# 1. TypeScript compilation check (zero errors)
npx tsc --noEmit

# 2. Verify complete Kannada-English translation keys
node scripts/verify-translations.mjs

# 3. Test screen coverage across both locales
node scripts/test-multilingual-screens.mjs
```

---

## 9. Known Limitations

1. **Monolithic Primary Component:** The primary dashboard logic resides inside `app/page.tsx` (~6935 lines). While fully functional, future iterations should break this component into modular sub-panels.
2. **Absence of End-to-End Test Runner:** The frontend relies on TypeScript compilation and Node dictionary validation scripts; automated Playwright or Cypress E2E browser tests are reserved for future phases.
