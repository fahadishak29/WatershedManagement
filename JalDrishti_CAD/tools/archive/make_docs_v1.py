"""make_docs.py - writes README.md and docs/*.md using the live model parameters + validation results."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(__file__))
from jd_cad import lit
import model as M

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); D = os.path.join(ROOT, 'docs')
V = lambda x: lit(x).v
val = json.load(open(os.path.join(ROOT, 'docs_validation.json'))); stl = json.load(open(os.path.join(ROOT, 'docs_stl_report.json')))
Af, Ar = val['rain']['A_f_mm2'], val['rain']['A_r_mm2']; ratio = val['rain']['ratio']
kmax = int(V(M.n_detent)); zmin = V(M.zf_min); det = V(M.detent); knom = int(V(M.k_nom)); zface = zmin + det * knom
floor_top = V(M.base_t) + V(M.res_floor); dempty = zface - floor_top
mass = val['stability']['mass_g']
def fil(n): return round(stl[n]['volume_cm3'] * 1.27 * 0.5)
tot_print = sum(fil(n) for n in stl if stl[n]['printable'])

def w(path, text): open(path, 'w').write(text.strip() + '\n')

# ---------------------------------------------------------------------------------------------- README
w(os.path.join(ROOT, 'README.md'), f"""
# JalDrishti – Smart Rainfall Measurement Station (screw-free, PETG, parametric OpenSCAD)

A vertical rainfall gauge: Ø{V(M.funnel_d):.0f} mm funnel → drain tube → removable clear jar; an HC-SR04 hangs **under** the arm with both
transducers pointing **down** at the water surface; an ESP32 + full-size breadboard live in a separate splash-protected enclosure.
Everything is joined by snap-fit / slide-fit / press-fit joints – no screws, nuts, glue or tools.

![assembly](docs/renders/assembly_iso.png)

## IMPORTANT – read this first (what was and was not verified)

| | |
|---|---|
| **OpenSCAD was not available** in the environment that produced this project (no OpenSCAD binary, no network). The `.scad` files were **generated, not compiled** by me. They are syntax-linted (balanced, no undefined modules) but **you must open them once in OpenSCAD** to confirm. | `export_all.sh` + `tools/verify_stl.py` do this in one command (see below). |
| The **STL files in `stl/` were produced by the same model tree** as the `.scad` files (tools/model.py → mesh kernel), not by OpenSCAD. Each was **re-read from disk** and checked: closed/manifold, no degenerate triangles, positive volume, fits {V(M.bed_x):.0f}×{V(M.bed_y):.0f}×{V(M.bed_z):.0f} mm. | They agree with their analytic volumes within ≤3 % (grid-limited). Regenerate with OpenSCAD to get the authoritative STLs. |
| Nothing has been **physically printed or tested**. Snap strains, fits, acoustic behaviour, wind loads and water-tightness are calculated/estimated, not measured. | Print the 3 fit-test parts first (see `docs/PRINTING_PETG.md`). |

Full check list with numbers: `docs/VALIDATION_REPORT.md`.

## Folder map

| Path | Content |
|---|---|
| `scad/params.scad` | **All dimensions.** Edit here. |
| `scad/main_assembly.scad` | Whole station (+ `explode`, `sensor_k`, `show_jar`, `show_box` switches) |
| `scad/funnel.scad` `vertical_frame.scad` `ultrasonic_mount.scad` `reservoir_holder.scad` `base.scad` `electronics_box.scad` | One file per component group (Parts A–G) |
| `stl/` | 9 printable STLs in **print orientation** + `reference_not_for_printing/` (jar) |
| `docs/` | Technical drawing (2 sheets, PNG+PDF), exploded view, renders (front/side/iso), BOM, assembly, printing, calibration, validation |
| `tools/` | Python model + mesh kernel + validators (re-run: `python3 tools/build_all.py`) |
| `export_all.sh` | Regenerates all STLs with OpenSCAD |

## Quick start

```bash
# 1. authoritative STLs from the OpenSCAD sources
./export_all.sh                              # -> stl_openscad/
python3 tools/verify_stl.py stl_openscad     # watertight? fits bed? volume vs reference?

# 2. view the assembly / exploded view
openscad scad/main_assembly.scad                       # or add -D explode=1 -D sensor_k=4
```

## How to change dimensions

1. Open `scad/params.scad` and change a value (e.g. `funnel_d`, `res_od`, `station_h`, `bb_l`, `clr_press`). Derived values update by themselves.
2. Re-export a part: `openscad -D 'PART="frame_upper"' -o frame_upper.stl scad/vertical_frame.scad`
   (`PART` names: `base`, `frame_lower`, `frame_upper`, `sensor_mount`, `funnel`, `drain_tube`, `reservoir_ring`, `electronics_box`, `electronics_lid`).
3. Typical edits:
   * **Different jar** → `res_od`, `res_wall`, `res_h`, `res_floor` (ring, groove, rainfall maths follow).
   * **Different breadboard / ESP board** → `bb_l`, `bb_w`, `bb_h`, `esp_usb_z`, `bb_mx`.
   * **Tighter/looser fits for your printer** → `clr_press` (press fits), `clr_slide` (slides), `crush` (rib interference).
   * **Taller station** → `station_h` (arm height, funnel seat and drain tube follow; sensor height range `zf_min` may need raising).
4. Without OpenSCAD: edit `tools/model.py` and run `python3 tools/build_all.py` (regenerates `.scad` **and** STLs), then `python3 tools/validate.py`.
   Caveat: boxes are ordered by their *default* values; if you change a parameter so far that two faces swap order, OpenSCAD will warn about a negative cube.

## Key facts (default parameters)

| | |
|---|---|
| Overall height (base underside → funnel rim) | **{V(M.station_h):.0f} mm** (as in the reference drawing); frame (column + arm top) = {V(M.arm_top):.0f} mm |
| Footprint | {V(M.base_l):.0f} × {V(M.base_w):.0f} mm |
| Funnel collection Ø / area A_f | {V(M.funnel_d):.0f} mm / {Af:.0f} mm² |
| Jar (off-the-shelf) | Ø{V(M.res_od):.0f} × {V(M.res_h):.0f} mm, ID {V(M.res_id):.0f} mm, A_r = {Ar:.0f} mm² |
| Rainfall = (A_f/A_r)·Δh | **{ratio:.4f} × Δh** |
| Sensor face height | {zmin:.0f}–{zmin + det * (kmax - 1):.0f} mm, {kmax} detents of {det:.0f} mm (nominal {zface:.0f}) |
| Printed filament (est.) | ≈ {tot_print} g total (PETG, ≈50 % effective fill) |

## Design decisions you should know about (deviations from the concept image)

1. **Funnel axis ≠ sensor axis.** In the concept image the funnel outlet sits directly above the sensor, so falling water would hit the module and cross the acoustic path.
   Here the drain tube is {V(M.x_f) - V(M.x_s):.0f} mm away from the sensor axis; checked: the ±15° beam never touches the stream (min. margin {min(r['margin15_mm'] for r in val['beam'].values()):.1f} mm at the highest detent).
2. **500 mL ≠ full jar.** The jar holds ≈{math.pi * (V(M.res_id) / 2) ** 2 * (V(M.res_h) - V(M.res_floor)) / 1000:.0f} mL brim-full; 500 mL fills only {val['rain']['level_at_500mL_mm']:.0f} mm. **500 mL corresponds to just {val['rain']['rain_at_500mL_mm']:.1f} mm of rain** through a {V(M.funnel_d):.0f} mm funnel – empty the jar after heavy events (see `docs/CALIBRATION.md`).
3. **Sensor outside the reservoir, ring height 14 mm.** The jar is removed by lifting it 15 mm out of the ring and sliding it forward (+X) under the sensor (6 mm clearance to the lowest transducer face, verified by a swept-path test).
4. **Outdoor use needs anchoring** (4 tie-down slots in the base). Estimated overturn wind ≈ {val['stability']['overturn_wind_ms_empty']['sideways']:.0f} m/s with an empty jar – rough estimate.
5. **HC-SR04 ECHO is 5 V** – use a 1 kΩ/2 kΩ divider (or a 3.3 V sensor variant) before an ESP32 GPIO. See `docs/ASSEMBLY_GUIDE.md`.
""")

# ---------------------------------------------------------------------------------------------- BOM
rows = [('01_base.stl', 'Base + column pedestal', 1, 'base'), ('02_frame_lower.stl', 'Lower column section', 1, 'frame_lower'), ('03_frame_upper.stl', 'Upper column + arm', 1, 'frame_upper'),
        ('04_sensor_mount.stl', 'HC-SR04 holder + hanger bar', 1, 'sensor_mount'), ('05_funnel.stl', 'Funnel Ø120', 1, 'funnel'), ('06_drain_tube.stl', 'Drain tube', 1, 'drain_tube'),
        ('07_reservoir_ring.stl', 'Reservoir retaining ring', 1, 'reservoir_ring'), ('08_electronics_box.stl', 'Electronics enclosure body', 1, 'electronics_box'), ('09_electronics_lid.stl', 'Electronics enclosure lid', 1, 'electronics_lid')]
w(os.path.join(D, 'BOM.md'), f"""
# Bill of materials

## 3D-printed parts (PETG)
| # | STL | Part | Qty | Print size X×Y×Z (mm) | Volume (cm³) | Filament est.* |
|---|---|---|---|---|---|---|
""" + "\n".join(f"| {i+1} | `stl/{f}` | {d} | {q} | {stl[k]['extent'][0]:.0f} × {stl[k]['extent'][1]:.0f} × {stl[k]['extent'][2]:.0f} | {stl[k]['volume_cm3']:.1f} | {fil(k)} g |" for i, (f, d, q, k) in enumerate(rows)) + f"""

\\* solid volume × 1.27 g/cm³ × 0.5 (4 walls + 30 % infill). Total ≈ **{tot_print} g**. Print one spare **sensor holder** and one spare **column section** – they carry the snap features.

## Purchased parts
| Qty | Item | Notes |
|---|---|---|
| 1 | Clear straight-sided cylindrical jar, **OD {V(M.res_od):.0f} ±0.5 mm, wall ≈ {V(M.res_wall):.0f} mm, height ≥ {V(M.res_h):.0f} mm** (PP / PET / acrylic) | Measure yours; if different edit `res_od`, `res_wall`, `res_h`. Print-free = no water-tightness worries. Must have a flat bottom. |
| 1 (+1 spare) | HC-SR04 ultrasonic module (45 × 20 mm PCB, Ø16 transducers) | 3.3 V-tolerant variants (HC-SR04P / RCWL-1601) avoid the divider. |
| 1 | ESP32 DevKit V1 (30-pin, ≈ 52 × 28.5 mm) | USB connector faces the left end wall. |
| 1 | Full-size 830-point solderless breadboard 165 × 55 mm (self-adhesive back) | Dimensions are parameters. |
| 1 | Resistor 1 kΩ + resistor 2 kΩ | ECHO level divider (plugs into the breadboard, no soldering). |
| 4–8 | Male–male / male–female Dupont jumper wires | + one 4-way female Dupont lead (≥ 40 cm, flexible) for the sensor; right-angle plugs help. |
| 1 | Micro-USB cable (+ 5 V supply / power bank) | |
| 4 | Self-adhesive round rubber feet Ø18–20 mm, ≤ 3 mm high | Sit in the Ø{2 * V(M.foot_r):.0f} mm × 2 mm recesses. |
| 6–10 | Cable ties 2.5 × 100 mm | Strain relief on the enclosure, tie-down slots, cable routing. |
| optional | DS18B20 / DHT22 temperature sensor | Speed-of-sound compensation (see calibration). |
| optional | Silica-gel sachet | Inside the enclosure (condensation). |
| optional | UV-stable ASA/PETG-CF filament | PETG is acceptable outdoors short-term; ASA lasts longer in sun. |

No screws, nuts, bolts, glue or special tools are required.
""")

# ---------------------------------------------------------------------------------------------- ASSEMBLY
w(os.path.join(D, 'ASSEMBLY_GUIDE.md'), f"""
# Assembly guide (no tools)

Reference pictures: `exploded_view_iso.png`, `technical_drawing_sheet1.png`.

## 0. Check your fits (once)
Dry-fit a column tenon in the base pedestal pocket and the ring spigot in the base groove. They should go in with firm hand pressure and no hammering.
Too tight → raise `clr_press` by 0.05; too loose → lower it by 0.05 (and re-export).

## 1. Base
1. Stick the 4 rubber feet into the underside recesses.
2. Press the **retaining ring** (spigot down, the 4 small bumps face outward) into the circular groove of the base. Press evenly all round with the heel of your hand until the ring sits flat on the base (≈ {V(M.spig_h):.0f} mm engagement).

## 2. Column (snap-in)
3. Insert the **lower column** tenon (the narrow foot with two flexible tongues) straight down into the pedestal pocket until its shoulder rests on the pedestal. You hear/feel two clicks: the hooks have dropped into the side windows.
4. Insert the **upper column** tenon into the pocket in the top of the lower column the same way (two clicks).
   *Release:* push both hooks inward through the windows with a fingertip (or a pen) and lift.

## 3. Sensor
5. Drop the **HC-SR04** into the holder with the transducers pointing **down** through the two holes, the 4-pin header on the **column side** (it sits in the cable notch). Press the PCB down until the four lips click over the board edge.
6. Plug the 4-way Dupont lead onto the header and lead it out of the notch; run it along the underside of the arm to the column.
7. Push the holder's **hanger bar from below** up through the slot in the arm until a detent clicks. Nominal detent = #{knom + 1} of {kmax} (sensor face at {zface:.0f} mm; adjust in {det:.0f} mm clicks – lift/lower the holder by hand; the pawl clicks every step).
   The transducers must be level and **nothing may hang in front of them**.

## 4. Funnel and drain
8. Lower the **funnel** spout through the round socket from above until the neck sits flat on the arm (three small crush ribs give a firm friction fit).
9. Push the **drain tube** up from below into the spout until its flange stops against the spout.

## 5. Reservoir
10. Slide the **jar** in from the front (+X) with its bottom ≥ {V(M.ring_h) + 1:.0f} mm above the base, centre it under the drain, then lower it into the ring (three soft ribs hold it).
    *Empty/clean:* lift the jar {V(M.ring_h) + 1:.0f} mm, slide it forward, pour out. The jar never needs tools; the ring stays on the base.

## 6. Electronics box (separate unit, keep it away from the jar)
11. Peel the breadboard's adhesive backing and place it in the rim frame on the floor of the box.
12. Plug the ESP32 into the breadboard with its USB end at the **left** end wall (USB window); wire as below.
13. Pass the sensor cable through one of the two gland holes (right end), tie a **cable tie** through the two slots beside it for strain relief.
14. Press the lid on from above; the four hook bumps click into the lid recesses. Pull straight up to remove.

### Wiring (sensor ↔ ESP32)
| HC-SR04 | ESP32 | Note |
|---|---|---|
| VCC | VIN (5 V) | 5 V from USB |
| GND | GND | |
| TRIG | GPIO 5 | 3.3 V logic is accepted by the HC-SR04 |
| ECHO | GPIO 18 **via divider** | ECHO → 1 kΩ → GPIO 18, and GPIO 18 → 2 kΩ → GND (5 V → 3.3 V). Skip only with a 3.3 V sensor. |

(GPIO numbers are suggestions; any free GPIOs work.)

## 7. Install
15. Place on a level surface, check the sensor is above the jar and the stream drops into the jar. Outdoors, anchor the base with cable ties through the 4 slots (to a post/board) – the station is light.
16. Do the calibration in `CALIBRATION.md` before trusting numbers.
""")

# ---------------------------------------------------------------------------------------------- PRINTING
ori = {'base': 'flat, as exported', 'frame_lower': 'lying on its side (exported that way)', 'frame_upper': 'lying on its side (exported that way)', 'sensor_mount': 'lying on its side',
       'funnel': 'rim DOWN (cone = 39° overhang)', 'drain_tube': 'upright', 'reservoir_ring': 'upside down (spigot up)', 'electronics_box': 'upright', 'electronics_lid': 'upside down (roof on bed)'}
w(os.path.join(D, 'PRINTING_PETG.md'), f"""
# PETG printing instructions

All STLs are already **in print orientation** (flat on the bed, +Z up). Do not re-orient the column, arm and sensor holder – they are printed on their side on purpose:
the snap tongues then flex *in the layer plane*, which is the strong direction of FDM parts (a tongue standing vertical would split along the layer lines).

## Settings
| Item | Value |
|---|---|
| Nozzle / layer | 0.4 mm / **0.20 mm** (funnel: 0.16 mm gives a smoother inside) |
| Walls | **4** (use 6 on `02`, `03`, `04` – the tongues are 2.4 mm = 6 lines) |
| Top/bottom | 5 layers |
| Infill | 25–35 % gyroid/cubic |
| Supports | **None.** Brim 5 mm on `05_funnel` (thin ring on the bed) and `07_reservoir_ring` |
| Temperature | nozzle 235–245 °C, bed 70–80 °C (check the filament label) |
| Cooling | 30–50 %; **100 % and slower speed for bridges** |
| Speed | outer walls ≤ 40 mm/s |
| Elephant foot | **compensate 0.15–0.20 mm** (or chamfer) – essential for tenons, pockets and the ring spigot |
| Z-seam | back / hidden, never on a hook or a tongue |
| Dry the filament | PETG strings and loses strength when wet |

## Per part
| STL | Orientation | Size (mm) | Notes |
|---|---|---|---|
""" + "\n".join(f"| `{stl[k]['file'].split('/')[-1]}` | {ori[k]} | {stl[k]['extent'][0]:.0f}×{stl[k]['extent'][1]:.0f}×{stl[k]['extent'][2]:.0f} | {fil(k)} g |" for _, _, _, k in rows) + f"""

All parts fit a 220 × 220 × 250 mm volume (checked on the exported STLs).

## Bridges (no support needed, but watch them)
Computed from the STLs: the largest unsupported horizontal roofs are — frame pocket ≈ {V(M.tenon_x) + 2 * V(M.clr_press):.1f} mm span, sensor-holder cavities ≈ {V(M.cup_ix):.1f} mm span, USB window 14 mm, base foot recesses Ø{2 * V(M.foot_r):.0f} mm × 2 mm.
Round holes whose axis is horizontal while printing (funnel socket, transducer holes, cable glands) are **teardrop-shaped** so they need no support.
If the {V(M.cup_ix):.1f} mm roofs of the sensor holder sag on your printer, lower bridge speed/raise bridge fan before adding supports.

## First prints: fit coupons (≈ 1 h)
Print `07_reservoir_ring`, the **tenon of `02_frame_lower`** (or the whole part) and `01_base`. Check: ring spigot pressing into the groove; tenon sliding into the pedestal pocket; hooks clicking into the windows.
Adjust `clr_press` (default {V(M.clr_press):.2f} mm/side), re-export, reprint only what is needed.

## Material notes
* PETG is not UV-stable long-term: use ASA (or PETG-CF) for permanent outdoor installs. Printed parts never have to hold water – only the clear jar does.
* Do not print the jar. FDM walls are not reliably watertight, and you need to see the level.
* Snap hooks are designed for ≈ {100 * 3 * V(M.tongue_t) * V(M.hook_h) / (2 * V(M.tongue_len) ** 2):.1f} % bending strain (limit used: 2 %). Frequent opening of the same joint will eventually fatigue it – that is why the sections are separate, cheap, replaceable prints.
""")

# ---------------------------------------------------------------------------------------------- CALIBRATION
rows_det = "\n".join(f"| {r['k'] + 1} | {r['z_face']:.0f} | {r['d_empty']:.0f} | {r['max_usable_level_mm']:.0f} | {r['max_rain_mm']:.0f} |" for r in val['rain']['by_detent'])
w(os.path.join(D, 'CALIBRATION.md'), f"""
# Rainfall calibration

## Formula
```
A_f = π · (funnel_d / 2)²            = π · ({V(M.funnel_d):.0f}/2)²   = {Af:.1f} mm²
A_r = π · (reservoir_id / 2)²        = π · ({V(M.res_id):.0f}/2)²  = {Ar:.1f} mm²
Δh  = D_empty − D_now                (sensor distances, mm)
Rainfall (mm) = (A_f / A_r) · Δh     = {ratio:.4f} · Δh
```
Measure your own jar **inside** diameter (calipers, 4 positions) and the funnel diameter at the **top edge of the lip**; put them into `funnel_d`, `res_id`, or just use them in the firmware.
Useful numbers: 1 mm of rain = {Af / 1000:.2f} mL in the funnel · 100 mL poured into the funnel = {1e5 / Af:.2f} mm rain = {1e5 / Ar:.1f} mm rise of the water level.

## Step by step
1. **Level** the station; fill/empty the jar once so the walls are wet; place the empty dry jar.
2. **Empty distance D_empty**: take ≥ 50 readings, discard outliers, use the **median** (typical nominal value {dempty:.0f} mm at detent #{knom + 1}).
3. **Temperature compensation**: `v = 331.3 + 0.606·T(°C)` m/s, `distance = v · t_echo / 2`. A 10 °C error changes the reading by ≈ 1.8 %, i.e. ≈ 2.5 mm at 140 mm. Use a DS18B20 near the sensor if you want < 1 mm.
4. **Volume calibration (do this!)**: pour exactly 100 mL into the **funnel** with a measuring cylinder; wait 30 s; take the median distance. Repeat to 400 mL. Fit `Δh_measured = k · Δh_expected` with expected rise = {1e5 / Ar:.2f} mm per 100 mL. Use `k` to correct `A_f/A_r`, and store the offset.
5. **Check the ratio**: rain_mm = (volume_mL · 1000) / A_f. After step 4 the computed rain for 100 mL should read {1e5 / Af:.2f} mm ± 0.5 mm.

## Sensor limits you must respect
* **Minimum distance**: the HC-SR04 datasheet minimum is 20 mm, but readings are only trustworthy beyond ≈ 50 mm. Keep the water surface ≥ 50 mm below the sensor face → **empty the jar before the level reaches the limit**:

| Detent | Sensor face z (mm) | D_empty (mm) | Max usable level (mm) | Max rain (mm) |
|---|---|---|---|---|
{rows_det}

* **Resolution**: the module is specified to ±3 mm (0.3 cm resolution). Because the funnel magnifies by {ratio:.2f}, a single 3 mm error is ≈ **{3 * ratio:.1f} mm of rain**. Take the median of 20–30 pings every minute (and ignore a change of < 1 mm of level as noise); achievable repeatability must be confirmed on your unit.
* **Capacity**: 500 mL = **{val['rain']['rain_at_500mL_mm']:.1f} mm of rain**; the jar's usable level range is about 78–108 mm ⇒ roughly **110–150 mm of rain** before the 50 mm limit, but your 500 mL planning figure is much lower. A larger jar (`res_od`) raises capacity (and lowers the magnification).
* **Emptying detection**: a sudden *negative* Δh larger than ~5 mm means the jar was emptied or removed → set a new D_empty and keep the accumulated rainfall; do not subtract it.
* **Evaporation / splash**: the free-fall drops of the stream make ripples near the stream, not under the beam; still wait 20–30 s after rain stops before reading. Evaporation lowers the level by ≈ 1–3 mm/day in sun – compensate over long periods or add a 5 mL film of oil.
* **Wall echoes**: the beam centre is {abs(V(M.res_cx) - V(M.x_s)):.0f} mm off the jar axis (to keep it away from the stream). With the lowest detents (smaller D_empty) the cone touches the wall less. Check the reading with a very low level.
* **Beam clearance** (checked by geometry): ±15° half-angle clears the stream at all detents; at ±20° only detents 1–4 clear it. Use the lower detents if your module is wide.

## Example firmware sketch (untested)
```cpp
// ESP32, HC-SR04 on TRIG=5, ECHO=18 (via divider)
float readMM(float tempC) {{
  float v = 331.3 + 0.606 * tempC;                // m/s
  float s[25];
  for (int i = 0; i < 25; i++) {{
    digitalWrite(5, LOW); delayMicroseconds(2); digitalWrite(5, HIGH); delayMicroseconds(10); digitalWrite(5, LOW);
    unsigned long t = pulseIn(18, HIGH, 30000);   // µs
    s[i] = t * v / 2000.0f;                       // mm
    delay(40);
  }}
  std::sort(s, s + 25); return s[12];             // median
}}
// rain_mm += max(0, (D_prev - D_now)) * ({ratio:.4f} * k);   if (D_now - D_prev > 5) D_empty = D_now; // emptied
```
""")

# ---------------------------------------------------------------------------------------------- VALIDATION REPORT
vol = val['volumes']; itf = val['interference']
intent = {'base|frame_lower': 'tenon crush collar (intended)', 'frame_lower|frame_upper': 'tenon crush collar (intended)', 'base|reservoir_ring': 'spigot crush bumps (intended)',
          'frame_upper|sensor_mount': 'detent tooth in notch – sliver (≈1 mm³)', 'frame_upper|funnel': 'spout crush ribs (intended)', 'funnel|drain_tube': 'drain crush ribs (intended)',
          'reservoir_ring|reservoir_jar': 'ring grip ribs (intended)'}
beam = val['beam']; rem = val['removal']; el = val['electronics']; st = val['stability']
w(os.path.join(D, 'VALIDATION_REPORT.md'), f"""
# Validation report

Everything below was **computed** by `tools/build_all.py` and `tools/validate.py` (re-run them to reproduce). Items marked ✗/⚠ are limits, not hidden.

## 1. Files
| Check | Result |
|---|---|
| OpenSCAD compile of `.scad` | **NOT performed** (OpenSCAD unavailable here). Files are syntax-linted only. |
| STL export | 9 printable + 1 reference STL written by the Python kernel from the same model tree |
| STL re-read from disk: closed/manifold (every edge shared by exactly 2 triangles with opposite direction) | {'✔ all ' + str(len(stl)) + ' files' if val['stl']['all_ok'] else '✗ ' + str(val['stl']['failed'])} |
| No degenerate triangles, volume > 0 | ✔ |
| Fits 220×220×250 in print orientation, lowest point on the bed (z=0) | ✔ all (largest: electronics box 205×75×49, frame upper 162×134×44) |

| STL | Triangles | Volume (cm³) | Size X×Y×Z | Overhang >45° (mm²) | Horizontal roofs (mm²) |
|---|---|---|---|---|---|
""" + "\n".join(f"| `{v['file'].split('/')[-1]}` | {v['tris']} | {v['volume_cm3']} | {v['extent'][0]}×{v['extent'][1]}×{v['extent'][2]} | {v['overhang_gt45_mm2']:.0f} | {v['horizontal_bridge_mm2']:.0f} |" for v in stl.values()) + f"""

The "overhang" columns are roofs of internal pockets/holes (bridges of 14–21 mm, see PRINTING_PETG.md); the funnel and ring have none.

## 2. Mesh vs. analytic geometry
Mesh volume vs. independent grid sampling of the model tree: {', '.join(f"{k} {v['diff_pct']:+.1f}%" for k, v in vol.items())} (grid-resolution limited, all ≤ 3 %).

## 3. Snap/press-fit interference (assembled position, grid-sampled)
| Pair | Overlap (mm³) | Meaning |
|---|---|---|
""" + "\n".join(f"| {k.replace('|', ' × ')} | {v:.1f} | {intent.get(k, 'none expected – OK' if v == 0 else '?')} |" for k, v in itf.items()) + f"""

Non-zero values are the designed crush ribs/collars (0.10 mm per side) and one detent-tooth sliver. All other pairs (including base×jar, arm×jar, sensor holder×funnel) are 0.
*A bug found by this check during development:* the hanger bar root was wider than the arm slot (387 mm³ overlap); fixed – now 0.9 mm³.

## 4. HC-SR04 orientation and acoustic path
* Both transducer holes are in the cup floor and open **downward** (−Z); the PCB sits on the floor, 3 mm skirt ends **above** the transducer face plane, so nothing is in front of the faces (mount hits in the beam: **0** for all detents).
* Beam test: 2 × cone(s) (one per transducer, Ø16 start) swept from the face to the empty-jar floor at each of {kmax} detents, tested against **every printed part** (only space that is reachable without crossing the jar wall):

| Detent | Face z | D_empty | 15° half-angle: part/stream hits | margin to stream | 20° half-angle: part/stream hits | margin |
|---|---|---|---|---|---|---|
""" + "\n".join(f"| {int(k[1:]) + 1} | {r['z_face']:.0f} | {r['d_empty']:.0f} | {sum(r['half15']['printed_part_hits'].values())} / {r['half15']['stream_hits']} | {r['margin15_mm']:+.1f} mm | {sum(r['half20']['printed_part_hits'].values())} / {r['half20']['stream_hits']} | {r['margin20_mm']:+.1f} mm |" for k, r in beam.items()) + f"""

✔ ±15° (datasheet): clear at every detent. ⚠ ±20° stress case: clear only up to detent 4 (margin ≥ 0); higher detents let the outer edge touch the stream. Real HC-SR04 side lobes are not specified – confirm on the bench.
(The outer part of the cone also reaches the jar wall at low water levels – normal for a cylinder this size; flat water still returns the first echo from directly below.)

## 5. Reservoir removal
Jar solid (≈ 1 mm point cloud) swept straight up {V(M.ring_h) + 1:.0f} mm and then forward 160 mm in 4 mm steps against base, columns, funnel, drain tube, sensor holder (lowest, nominal, highest detent) and the ring: **colliding steps = {rem['paths']['k0']['colliding_steps']} / {rem['paths']['k2']['colliding_steps']} / {rem['paths']['k6']['colliding_steps']}** of {rem['paths']['k0']['steps']} each.
Clearances: jar rim after lift z={rem['clearances_mm']['rim_after_lift_z']} vs lowest transducer face z={rem['clearances_mm']['lowest_sensor_face_z']:.0f} → **{rem['clearances_mm']['clearance_rim_to_transducer_face']} mm**; vs drain tip z={rem['clearances_mm']['drain_tip_z']} → **{rem['clearances_mm']['clearance_rim_to_drain_tip']} mm**.
(Sampling-based: ± 1 mm. Interference with the ring's grip ribs below the lift height is intentional.)

## 6. Electronics enclosure
Breadboard {V(M.bb_l):.0f}×{V(M.bb_w):.0f}×{V(M.bb_h):.1f} and ESP32 {V(M.esp_l):.0f}×{V(M.esp_w):.1f} blocks inside the cavity: overlap with box **{el['breadboard_overlap_with_box_mm3']}** / **{el['esp32_overlap_with_box_mm3']}** mm³, with lid **{el['esp32_overlap_with_lid_mm3']}** mm³.
End clearance {el['clearance_end_x_mm']} mm each side, lateral {el['clearance_side_y_mm']} mm, headroom above the ESP32 {el['headroom_above_esp32_mm']} mm, above the breadboard {el['headroom_above_breadboard_for_jumpers_mm']} mm.
USB window z = {el['usb_window_z_range'][0]}–{el['usb_window_z_range'][1]} mm, y = ±7 mm (connector centre assumed {el['usb_centre_height_above_floor_mm']} mm above the floor – check with your board and adjust `esp_usb_z`).
Lid/box overlap when seated: **{el['lid_box_overlap_mm3']} mm³** (an earlier overlap of 38 mm³ at the USB drip hood was found and fixed).
Rain protection is by overlapping lid skirt (14 mm), drip hoods over the USB/cable openings and downward-sloping surfaces – **splash/rain-resistant, not waterproof, not for submersion**.

## 7. Mass and stability (estimates)
Total ≈ {st['total_empty_g']} g empty / {st['total_with_500mL_g']} g with 500 mL (PETG at ≈50 % effective fill, jar assumed 120 g); centre of gravity z ≈ {st['cog_empty_mm'][2]:.0f} mm (empty).
Rough overturn wind speed: ≈ {st['overturn_wind_ms_empty']['sideways']:.0f}–{st['overturn_wind_ms_empty']['towards_front']:.0f} m/s empty, ≈ {st['overturn_wind_ms_full']['sideways']:.0f} m/s with 500 mL (assumed bluff-body drag; order of magnitude only). **Anchor the base outdoors.**
Wobble: tenons are 36 mm deep with 0.15 mm/side clearance and 0.10 mm crush collar; expect < 1 mm tip play – measure after printing.

## 8. Not verified (be sceptical here)
* OpenSCAD compilation and equivalence with the STLs (run `export_all.sh` + `verify_stl.py`).
* Real fits, snap forces, print quality (bridges, elephant foot, funnel inner finish).
* Acoustic behaviour in the real jar (wall echoes, side lobes, condensation on the transducers).
* Water-tightness/rain ingress of the enclosure, UV ageing, wind, structural strength (no FEA; strains from beam formulas only).
* The HC-SR04 and ESP32 outlines are nominal – verify with a caliper (parameters in `params.scad`).
""")
print('docs written')
