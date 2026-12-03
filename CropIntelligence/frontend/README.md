# Frontend Integration Guide for Crop Intelligence

This directory contains production-ready React / TypeScript components and localization dictionaries for integrating **Crop Intelligence** into any frontend application (Next.js, Vite, Create React App).

---

## 1. Components Overview

### `CropSuggestions.tsx`
- **Purpose:** Embeddable crop advisory card widget.
- **Features:**
  - Filtering by season (`Kharif`, `Rabi`, `Summer`, `All`) and agronomic category (`Millets`, `Cash`, `Pulses`, `Oilseeds`, `Horticulture`).
  - Color-coded suitability tier badges (`OPTIMAL`, `HIGHLY_SUITABLE`, `MODERATELY_SUITABLE`, etc.).
  - Water requirement intensity tags and salinity tolerance metrics.
  - Interactive expandable accordion for agronomic advantages, irrigation method, risk management tips, and catchment fit rationale.
  - Restricted / Caution high-water crops alert section (with water deficit hazards and eco-friendly crop alternatives).
  - Targeted watershed soil & moisture conservation protocols.

### `CropIntelligenceScreen.tsx`
- **Purpose:** Full-page dedicated Crop Intelligence dashboard view.
- **Features:**
  - Catchment selector and breadcrumb navigation.
  - Hydrological Diagnostics overview (Water Stress score, Flood Risk score, TDS Salinity, Slope).
  - Top Recommended Crop champion card.
  - Integration with the `CropSuggestions` component.

---

## 2. Quick Integration in Next.js

```tsx
import React, { useEffect, useState } from 'react'
import { CropSuggestions } from './components/CropSuggestions'
import { WatershedCropAdvisory } from './types'

export default function MyCatchmentPage({ mwsId }: { mwsId: string }) {
  const [advisory, setAdvisory] = useState<WatershedCropAdvisory | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch(`http://localhost:8001/api/v1/crops/${mwsId}`)
      .then((res) => res.json())
      .then((data) => {
        setAdvisory(data)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [mwsId])

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: 24 }}>
      <h1>Micro-Watershed Crop Intelligence</h1>
      <CropSuggestions
        advisory={advisory}
        status={loading ? 'loading' : advisory ? 'available' : 'unavailable'}
        mwsCode={advisory?.MWS}
        mwsId={advisory?.id}
      />
    </div>
  )
}
```

---

## 3. Localization Support

Pre-translated dictionaries are provided in `locales/`:
- `en.json` (English)
- `kn.json` (Kannada - ಕನ್ನಡ)
- `hi.json` (Hindi - हिन्दी)
