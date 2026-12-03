# Model 3 — Water Quality Index (WQI) & Simulation

The `ml/water_quality/` module implements the **Water Quality Index (WQI)** evaluation and simulation subsystem for the Shiggaon Watershed Intelligence System. It provides a standardized chemical scoring engine combining four core water quality parameters into a single composite quality index, coupled with a deterministic seeded simulator for catchment-level decision support.

---

## 1. Module Purpose & Responsibilities

- **Standardized Water Quality Scoring:** Implements the widely recognized **Weighted Arithmetic Water Quality Index** method to evaluate drinking and agricultural water safety.
- **Parameter Validation:** Validates numerical values and physical bounds for four parameters: pH, Total Dissolved Solids (TDS), Turbidity, and Temperature.
- **Deterministic Catchment Simulation:** Supplies reproducible, micro-watershed-specific synthetic water quality readings when physical IoT monitoring nodes are not actively transmitting.
- **Backend API Integration:** Powers `WaterQualityAdapter` in `backend/api/adapters/water_quality_adapter.py`, serving summary WQI ratings and time-series to `/api/v1/water-quality/...`.

---

## 2. The Four Parameters & Reference Standards

The module monitors four core surface and groundwater parameters:

| Parameter | Field | Unit | Ideal ($V_0$) | Standard ($S_i$) | Unit Weight ($W_i$) | Basis / Rationale |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **pH** | `ph` | — | 7.0 | 8.5 | 0.354 | Standard permissible upper limit in Indian drinking-water literature (e.g. BIS 10500). |
| **Total Dissolved Solids** | `tds` | mg/L | 0.0 | 500.0 | 0.006 | Standard desirable threshold for potable groundwater and irrigation salinity. |
| **Turbidity** | `turbidity` | NTU | 0.0 | 5.0 | 0.602 | Standard permissible limit for suspended silt, colloidal matter, and runoff debris. |
| **Temperature** | `temperature` | °C | 25.0 | 30.0 | 0.100 | Assumed regional ambient water temperature deviation baseline. |

> [!NOTE]
> Parameter standards and ideal values are defined in a single source of truth: `src/wqi.py :: PARAMETER_STANDARDS`. They can be calibrated to official local laboratory assays without modifying downstream calculations.

---

## 3. WQI Methodology & Mathematical Formulation

The Weighted Arithmetic Water Quality Index combines parameter deviations from ideal values:

### 1. Quality Rating ($Q_i$)
$$Q_i = \left|\frac{V_i - V_{0,i}}{S_i - V_{0,i}}\right| \times 100$$
- $V_i$: Observed parameter value.
- $V_{0,i}$: Ideal parameter value (7.0 for pH, 0.0 for pollutants).
- $S_i$: Standard permissible threshold.

### 2. Relative Unit Weight ($W_i$)
$$W_i = \frac{K}{S_i}, \quad \text{where } K = \frac{1}{\sum_{i=1}^n (1 / S_i)}$$

### 3. Composite Water Quality Index ($WQI$)
$$WQI = \frac{\sum_{i=1}^n W_i Q_i}{\sum_{i=1}^n W_i}$$

### Quality Rating Categories
Scores map into five standardized quality tiers:

| WQI Range | Quality Category | Operational Interpretation |
| :---: | :--- | :--- |
| **$0 - 25$** | **Excellent** | Pristine water; fully potable; minimal treatment required. |
| **$25 - 50$** | **Good** | Suitable for drinking with conventional filtration; excellent for irrigation. |
| **$50 - 75$** | **Poor** | High mineral or turbidity load; requires treatment before domestic use. |
| **$75 - 100$** | **Very Poor** | Unsuitable for drinking; restricted agricultural use depending on soil drainage. |
| **$> 100$** | **Unsuitable** | Severely contaminated; hazardous for consumption; requires remediation. |

---

## 4. Directory Structure

```text
ml/water_quality/
├── README.md                      # Module documentation
├── requirements.txt               # Dependencies (numpy, pytest)
├── data/
│   └── sample_water_quality.csv   # Example historical observations
├── src/
│   ├── __init__.py                # Package export interface
│   ├── wqi.py                     # WQI calculation, weighting, validation, categorization
│   └── simulator.py               # Deterministic seeded synthetic reading generator
└── tests/
    ├── test_wqi.py                # 11 Unit tests for mathematical index formulas
    └── test_simulator.py          # 9 Unit tests verifying reproducibility and ranges
```

---

## 5. Dependencies & Environment

The core module has zero heavy dependencies and runs under standard Python:
```bash
pip install numpy pytest
```

---

## 6. Usage & Python API

### Calculating WQI from an Observation
```python
from ml.water_quality.src.wqi import evaluate_observation

observation = {
    "id": "g_mws.240575",
    "MWS": "4D4F2m3",
    "ph": 7.4,
    "tds": 380.0,
    "turbidity": 3.8,
    "temperature": 26.2,
    "source": "live"
}

result = evaluate_observation(observation)
print(f"WQI: {result['wqi']:.2f} — Category: {result['quality_category']}")
# Output: WQI: 39.42 — Category: Good
```

### Deterministic Catchment Simulation
```python
from ml.water_quality.src.simulator import generate_readings

# Generates 10 reproducible historical readings for micro-watershed
readings = generate_readings(
    mws_id="g_mws.240575",
    mws_code="4D4F2m3",
    count=10,
    seed=42
)
for r in readings:
    print(r["timestamp"], r["ph"], r["tds"], r["turbidity"], r["source"])
    # Note: r["source"] is always "simulation"
```

---

## 7. Integration with FastAPI Backend

The module is integrated directly into the JalDrishti backend through `backend/api/adapters/water_quality_adapter.py`:

```
   HTTP GET /api/v1/water-quality/{mws_id}
                   │
                   ▼
       WaterQualityAdapter
                   │
        +----------+----------+
        │ (Physical IoT Stream)│ (Offline / No Live Sensor)
        ▼                     ▼
  Extract pH & NTU        Invoke simulator.py
  from Live Telemetry     (Seeded by MWS ID hash)
        │                     │
        +----------+----------+
                   │
                   ▼
             Invoke wqi.py
      (Calculate Composite WQI)
                   │
                   ▼
     Return Typed WaterQualityReading
        (source: "live" | "simulation")
```

---

## 8. Testing Instructions

Run the 20 comprehensive unit tests:
```bash
python -m pytest ml/water_quality/tests -v
```

### Test Coverage:
- `test_wqi.py`: Tests ideal water baseline ($WQI \approx 0$), boundary conditions ($pH=7, 8.5$), extreme values ($WQI > 100$), missing parameter exceptions, and range validation.
- `test_simulator.py`: Confirms deterministic reproducibility (identical seed $\rightarrow$ identical floats), ensures `source == "simulation"`, and verifies physical parameter bounds.

---

## 9. Limitations & Scientific Honesty

> [!WARNING]
> **Data Reality Disclosure:** All water quality metrics displayed in the JalDrishti dashboard are **100% synthetic / simulated** unless a physical hardware sensor node is actively connected and transmitting over serial. Every simulated record explicitly carries `source: "simulation"`. These numbers should never be presented to stakeholders as certified in-situ water laboratory tests.
