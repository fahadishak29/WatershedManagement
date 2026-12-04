# Rainfall calibration  (corrected formula)

## Formula
Rain depth R over the funnel gives a water volume R·A_f; in the jar that volume raises the level by Δh = R·A_f / A_r. Therefore

```
A_f = π (funnel_d/2)²          = π (120/2)²   = 11309.7 mm²
A_r = π (reservoir_id/2)²      = π (101/2)²  = 8011.8 mm²
Δh  = D_empty − D_now           (sensor distances, mm; the water surface rises → distance falls)
Rainfall (mm) = (A_r / A_f) · Δh = 0.7084 · Δh          ⇔   Δh = 1.4116 · Rainfall
```
(The factor is **smaller than 1**: the funnel is wider than the jar, so 1 mm of rain raises the water level by 1.41 mm. The inverted form A_f/A_r = 1.4116 that appeared in revision 1 was wrong.)

**Check:** 100 mL → R = 100 000 mm³ / 11309.7 mm² = **8.84 mm**; level rise = 100 000 / 8011.8 = 12.48 mm; 0.7084 × 12.48 = 8.84 mm ✔ (automatic assertion in `tools/validate.py`).

| Volume poured into the funnel (mL) | Rainfall (mm) | Expected level rise (mm) | Sensor distance decreases by (mm) |
|---|---|---|---|
| 50 | 4.42 | 6.24 | 6.24 |
| 100 | 8.84 | 12.48 | 12.48 |
| 200 | 17.68 | 24.96 | 24.96 |
| 300 | 26.53 | 37.44 | 37.44 |
| 400 | 35.37 | 49.93 | 49.93 |
| 500 | 44.21 | 62.41 | 62.41 |

(The last two columns are equal; Rainfall = 0.7084 × level rise.) Measure your own jar **inside** diameter (4 positions) and the funnel diameter at the top edge of the lip; put them into `res_id`/`funnel_d` or directly in the firmware.

## Step by step
1. Level the station, empty dry jar in the seat.
2. **D_empty**: ≥ 50 readings, median (nominal ≈ 125 mm at detent 1).
3. **Temperature compensation**: `v = 331.3 + 0.606·T(°C)` m/s, `distance = v·t_echo/2`. 10 °C error ≈ 1.8 % ≈ 2.3 mm at 125 mm.
4. **Volume calibration**: pour 100 mL into the **funnel** (measuring cylinder), wait 30 s, median distance; repeat to 400 mL. Fit `Δh_measured = k · Δh_expected` with expected 12.48 mm per 100 mL; use `k` to correct the factor: **R = 0.7084 · Δh / k**.
5. Readback check: 100 mL must read 8.84 mm ± 0.5 mm.

## Sensor limits
* **Minimum distance**: datasheet 20 mm; trust readings only beyond ≈ 50 mm → empty the jar before the level reaches the limit:

| Detent | Face z (mm) | D_empty (mm) | Max usable level (mm) | Max rain (mm) = 0.7084·level | Max volume (mL) |
|---|---|---|---|---|---|
| 1 | 137 | 125 | 75 | 53 | 601 |
| 2 | 142 | 130 | 80 | 57 | 641 |
| 3 | 147 | 135 | 85 | 60 | 681 |
| 4 | 152 | 140 | 90 | 64 | 721 |
| 5 | 157 | 145 | 95 | 67 | 761 |
| 6 | 162 | 150 | 100 | 71 | 801 |

* **Resolution**: module spec ±3 mm (0.3 cm resolution) ⇒ a single 3 mm level error is **2.13 mm of rain** (0.7084 × 3). Use the median of 20–30 pings per minute; achievable repeatability must be measured (`SENSOR_POSITIONING.md` §4).
* **Capacity**: 500 mL = **44.2 mm of rain** (level 62 mm); usable range by the 50 mm rule is the table above. Empty after heavy events.
* **Emptying detection**: a sudden *increase* of the distance by > 5 mm = jar emptied/removed → set a new D_empty, keep the accumulated rainfall.
* **Evaporation / ripples / foam**: wait 20–30 s after rain stops; evaporation ≈ 1–3 mm/day of level in sun (estimate).
* **Wall echoes**: the geometry keeps the useful beam off the wall at the nominal detent (study), but verify on the bench.

## Firmware sketch (corrected; UNTESTED – not compiled here)
```cpp
const float A_F = 11309.7f;            // mm^2, funnel  (pi*(120/2)^2)
const float A_R = 8011.8f;             // mm^2, jar inside (pi*(101/2)^2)
const float RAIN_PER_MM_LEVEL = A_R / A_F;   // = 0.7084   Rainfall = (A_r / A_f) * delta_h
float readMM(float tempC) { /* median of 25 pings, v = 331.3 + 0.606*tempC m/s, distance = v*t/2 */ }

float D_empty = 0, D_prev = 0, rain_mm = 0;
void update(float D_now) {
  float dh = D_prev - D_now;                          // level rise since last sample (mm)
  if (dh > 1.0f) rain_mm += RAIN_PER_MM_LEVEL * dh;   // ignore < 1 mm noise
  if (D_now - D_prev > 5.0f) D_empty = D_now;         // jar emptied: new baseline, keep rain_mm
  D_prev = D_now;
}
// 100 mL poured into the funnel -> dh = 12.48 mm -> rain_mm += 8.84
```
