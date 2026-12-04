# Bill of materials

## 3D-printed parts (PETG) – 4 parts
| # | STL | Part | Print size X×Y×Z (mm) | Volume (cm³) | Filament est.* |
|---|---|---|---|---|---|
| 1 | `stl/01_frame_base.stl` | Base + integral reservoir seat + lower column | 180 × 160 × 150 | 370.2 | 235 g |
| 2 | `stl/02_frame_arm.stl` | Column cap + horizontal arm | 156 × 124 × 36 | 215.7 | 137 g |
| 3 | `stl/03_funnel.stl` | Funnel Ø120 with integrated drain tube | 125 × 125 × 180 | 78.3 | 50 g |
| 4 | `stl/04_sensor_holder.stl` | HC-SR04 holder with hanger bar | 102 × 25 × 58 | 27.1 | 17 g |

\* solid volume × 1.27 g/cm³ × 0.5 (4 walls + 30 % infill) – an estimate. Total ≈ **439 g**. Optional: `stl/alternative/ALT_frame_onepiece_SUPPORTS_REQUIRED.stl` replaces parts 01 + 02 (supports required; not recommended).
Print one spare `04_sensor_holder` (it carries the snap features).

## Purchased parts
| Qty | Item | Notes |
|---|---|---|
| 1 | Clear straight-sided cylindrical jar, **OD 105 ±0.5 mm, wall ≈ 2 mm, height ≥ 110 mm**, flat bottom | Measure yours; edit `res_od`, `res_wall`, `res_h`, `res_floor` if different. |
| 1 (+1 spare) | HC-SR04 module (45 × 20 mm PCB, Ø16 transducers) | 3.3 V variants (HC-SR04P) avoid the ECHO divider. |
| 1 | ESP32 DevKit V1 (30-pin, ≈ 52 × 28.5 mm) | |
| 1 | Full-size 830-point breadboard 165 × 55 mm | self-adhesive back |
| **1** | **Plastic electronics box (ABS/PC, gasketed lid), inside ≥ 195 × 75 × 52 mm** (reference model uses 200 × 100 × 60) | Choose by inside size and a gasketed lid. IP rating is the manufacturer's claim for the empty box – **not verified here**. |
| 2 | Cable glands (PG9/PG11 or M16/M20 to match the box) | one for the sensor cable, one for the USB cable (or a panel-mount USB extension). Drill the box yourself. |
| 1 | 1 kΩ + 1 kΩ + 1 kΩ (or 1 kΩ + 2 kΩ) resistors | ECHO level divider (plugs into the breadboard) |
| 6–8 | Dupont jumper wires + one 4-way female lead (≥ 40 cm, flexible) | |
| 1 | Micro-USB cable + 5 V supply | |
| 4 | Self-adhesive rubber feet Ø18–20 mm, ≤ 3 mm | sit in the recesses under the base |
| 6–10 | Cable ties 2.5 × 100 mm | strain relief, tie-down slots, cable routing |
| optional | DS18B20 temperature sensor; silica-gel sachet; ASA filament for permanent outdoor use | |

No screws, nuts, bolts, glue or special tools are needed for the station. (The purchased box usually has its own lid screws.)
