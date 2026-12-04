# PETG printing instructions

All STLs are exported **in print orientation**; don't rotate them. See `print_layout.png`.
Snap tongues are oriented so they flex **in the layer plane** (the strong direction of FDM parts): `frame_arm` and `sensor_holder` are therefore printed on their side/end.

| Item | Value |
|---|---|
| Nozzle / layer | 0.4 mm / 0.20 mm (funnel 0.16 mm optional) |
| Walls | 4 (use 6 on `02_frame_arm` and `04_sensor_holder` – tongues are 2.4 mm = 6 lines) |
| Infill | 25–35 % gyroid/cubic |
| Temperature | nozzle 235–245 °C, bed 70–80 °C (follow the filament label) |
| Cooling | 30–50 %; 100 % with slow speed on bridges |
| Elephant foot | compensate 0.15–0.20 mm – essential for tenon, pocket, seat |
| Brim | 5 mm on `03_funnel` (thin rim ring on the bed); optional on `04_sensor_holder` |
| Z-seam | hidden/back; never on a hook or tongue |

| STL | Orientation | Size (mm) | Filament* | Supports |
|---|---|---|---|---|
| `01_frame_base.stl` | upright, as exported (base plate on the bed) | 180×160×150 | 235 g | none by design (see bridges) |
| `02_frame_arm.stl` | on its side (flat on the 36 mm face) | 156×124×36 | 137 g | none by design (see bridges) |
| `03_funnel.stl` | rim DOWN | 125×125×180 | 50 g | none by design (see bridges) |
| `04_sensor_holder.stl` | on its end (bar face on the bed) | 102×25×58 | 17 g | none by design (see bridges) |

\* estimate. All four fit 220×220×250 mm (checked on the exported STLs).

## Bridges / roofs (computed from the STLs; supports not required but check these)
* `01_frame_base`: 4 foot recesses (cone, roof Ø16 mm at 2 mm height); 3 column windows and the pocket windows have 45° roofs (flat part ≤ 10 mm).
* `02_frame_arm`: bar slot ceiling 8.5 mm; funnel socket is a teardrop (no roof); tongue voids 2 mm. The part is as wide as the tenon, so nothing hangs in the air.
* `03_funnel`: none (cone is 39° from vertical, spout last).
* `04_sensor_holder`: **PCB pocket ceiling ≈ 20.6 mm span** – the largest bridge in the project. If it sags, reduce bridge speed / raise fan before adding support. Transducer holes are teardrops.
* **Alternative one-piece frame**: needs supports under the arm (≈ 841 cm³ of air below overhangs) and they stand on the jar seat – not recommended.

## First prints (fit coupons)
Print `02_frame_arm` (tenon) and `01_frame_base` first: check tenon-in-pocket, hooks clicking into windows, the jar entering the seat (0.5 mm/side + 0.3 mm rib crush). Adjust `clr_press` / `crush`, re-export.

## Material notes
PETG is moderately UV-stable only; use ASA for permanent outdoor use. Printed parts never hold water (only the funnel interior is wetted and drains). Snap hooks are designed for ≈ 0.53 % bending strain (limit used: 2 %); frequent opening of the same joint will fatigue it – keep a spare `04_sensor_holder`.
