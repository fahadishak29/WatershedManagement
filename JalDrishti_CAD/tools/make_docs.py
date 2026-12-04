"""make_docs.py (v2) - writes README.md and docs/*.md from the live model parameters + validation results."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(__file__))
from jd_cad import lit
import model as M
import sensor_study as S

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); D = os.path.join(ROOT, 'docs')
V = lambda x: lit(x).v
val = json.load(open(os.path.join(ROOT, 'docs_validation.json'))); stl = json.load(open(os.path.join(ROOT, 'docs_stl_report.json'))); aud = json.load(open(os.path.join(ROOT, 'docs_audit.json')))
Af = val['rain']['A_f_mm2']; Ar = val['rain']['A_r_mm2']; K = val['rain']['rain_per_mm_level']; KI = val['rain']['level_per_mm_rain']
kmax = int(V(M.n_detent)); zmin = V(M.zf_min); det = V(M.detent); zface = V(M.zf0); floor_top = V(M.base_t) + V(M.res_floor); dempty = zface - floor_top
PR = ['frame_base', 'frame_arm', 'funnel', 'sensor_holder']
def fil(n): return round(stl[n]['volume_cm3'] * 1.27 * 0.5)
tot_fil = sum(fil(n) for n in PR)
def w(path, text): open(path, 'w').write(text.strip() + '\n')
sn = {n: stl[n] for n in PR}
beam = val['beam']; rem = val['removal']; snap = val['snap']; itf = val['interference']; stab = val['stability']; sup = val['support']; box = val['box']; vol = val['volumes']
# sensor study numbers for the comparison (v1 vs v2)
fz = floor_top
v1 = {a: S.evaluate('v1', -22, 0, 'y', (42, 0), 138.0, a) for a in (10, 15, 20)}
v2 = {a: S.evaluate('v2', 0, 0, 'x', (V(M.e_o), 0), dempty, a) for a in (10, 15, 20)}
ec = rem['clearances_mm']

# ================================================================================================ README
w(os.path.join(ROOT, 'README.md'), f"""
# JalDrishti – Smart Rainfall Measurement Station — revision 2 (editable OpenSCAD + STL)

Ø{V(M.funnel_d):.0f} mm funnel with integrated drain → removable clear jar; HC-SR04 hangs **under** the arm, both transducers pointing **down**, on the jar axis;
ESP32 + full-size breadboard live in a **purchased** plastic box. Snap-fit / slide-fit / press-fit only – no screws, nuts, glue or tools.

![assembly](docs/renders/assembly_iso.png)

## Status — read this first

| Item | Status |
|---|---|
| **OpenSCAD compile / export** | **NOT done by me – OpenSCAD is not installed in my environment (no binary, no network).** The `.scad` files are generated + syntax-linted, **not compiled**. Run `./export_all.sh` once (it compiles every file, exports every STL and verifies them). In revision 1 your OpenSCAD run showed 8 of 9 STLs clean, which is evidence that the generator's OpenSCAD output is sound, but revision 2 has new geometry that nobody has compiled yet. |
| **STLs in `stl/`** | Produced by my Python kernel from the same model tree. Re-read from disk: closed/manifold, no degenerate triangles, fit {V(M.bed_x):.0f}×{V(M.bed_y):.0f}×{V(M.bed_z):.0f} mm. **They are not OpenSCAD exports.** |
| **Sensor-holder non-manifold bug (rev. 1)** | Root cause found by analysis (not reproduced – needs OpenSCAD): two faces that were *designed* to be coplanar differed by **1.8×10⁻¹⁵ mm** in OpenSCAD's exact arithmetic (hanger-bar face vs cup face). My kernel welds vertices closer than 3 µm, so it hid the sliver. Fixed by construction (overlap instead of coincidence) and guarded by `tools/exact_audit.py` — see `docs/CHANGELOG_v2.md`. |
| **Rainfall formula** | Corrected: **Rainfall = (A_r / A_f) × Δh = {K:.4f} × Δh** everywhere (docs, tables, firmware sketch, drawings, self-check in `validate.py`: 100 mL → {val['rain']['rain_for_100mL_mm']:.2f} mm). |
| **Physical testing** | **None.** No print, fit, snap-force, acoustic, water-tightness or wind test has been performed. All such numbers are calculations/estimates and are labelled so. |

## What changed in revision 2

| | Revision 1 | **Revision 2** |
|---|---|---|
| Printed parts | 9 | **4**: `frame_base`, `frame_arm`, `funnel`, `sensor_holder` |
| Base / ring / lower column | 3 separate parts | **one part** (base + integral reservoir seat + lower column) |
| Funnel / drain tube | 2 parts | **one part** (integrated drain) |
| Electronics enclosure | printed box + lid | **purchased** plastic box (reference model only, min. inside {V(M.pb_in_l):.0f}×{V(M.pb_in_w):.0f}×{V(M.pb_in_h):.0f} mm) |
| Sensor position | 22 mm off the jar axis | **on the jar axis**; transducer line along the arm; drain {V(M.e_o):.0f} mm off-axis on the arm centre line |
| Rainfall factor | (inverted) | **{K:.4f}** |

## Why the frame is two sections, not one
The one-piece frame **does fit the build volume** (180×160×238 mm, upright) — it is included as `stl/alternative/ALT_frame_onepiece_SUPPORTS_REQUIRED.stl`.
But the {V(M.arm_t):.0f} mm-thick arm overhangs ≈ 100 mm with nothing under it: an upright print needs about **{sup['frame_onepiece']['support_air_volume_cm3']:.0f} cm³ of support** (upper bound, air below overhangs) compared with {sup['frame_base']['support_air_volume_cm3']:.0f} cm³ for the base section,
and the supports would stand on the jar seat. Lying on its side the one-piece frame needs 180×238 mm of bed (> 220). So the minimum support-free split is **2 sections**: `frame_base` (upright) + `frame_arm` (on its side), joined by one snap-in tenon.
If you prefer one print and accept supports, use the alternative STL.

## Quick start
```bash
./export_all.sh                                   # compile all .scad, export + verify all STLs with OpenSCAD  (stl_openscad/)
python3 tools/verify_stl.py stl_openscad          # re-run the manifold / build-volume check any time
python3 tools/exact_audit.py                      # OpenSCAD-style exact coplanarity audit (run after changing ANY parameter)
openscad scad/main_assembly.scad                  # assembly;  -D explode=1  -D sensor_k=3
```

## Folder map
| Path | Content |
|---|---|
| `scad/params.scad` | **All dimensions** – edit here |
| `scad/main_assembly.scad` | whole station (`explode`, `sensor_k`, `show_jar`, `show_pcb`, `show_box`) |
| `scad/vertical_frame.scad` | `frame_base`, `frame_arm`, ALT `frame_onepiece` (+ `_print` modules) |
| `scad/funnel.scad` · `ultrasonic_mount.scad` | funnel with integrated drain · HC-SR04 holder (+ module outline) |
| `scad/electronics_box.scad` · `reservoir_reference.scad` | **reference only** – purchased box, clear jar |
| `stl/` | 4 printable STLs (print orientation) · `alternative/` · `reference_not_for_printing/` |
| `docs/` | drawings (2 sheets, PNG+PDF), exploded view, renders, BOM, assembly, printing, calibration, sensor positioning, validation, changelog |
| `tools/` | model + mesh kernel + validators; `archive/` = rev. 1 |

Part names for export: `-D 'PART="frame_base"' -o x.stl scad/vertical_frame.scad` (`frame_base`, `frame_arm`, `frame_onepiece`), `funnel.scad` (`funnel`), `ultrasonic_mount.scad` (`sensor_holder`).

## Changing dimensions
Edit `scad/params.scad` (derived values follow). Typical edits: `res_od/res_wall/res_h` (different jar), `funnel_d`, `e_o` (drain offset), `zf_min/n_detent` (sensor height range), `clr_press/clr_slide/crush` (fits).
**After any parameter change run `python3 tools/exact_audit.py`**: it replays OpenSCAD's exact positioning and flags faces that are almost – but not exactly – coplanar (the rev. 1 failure class). Without OpenSCAD you can regenerate everything with `python3 tools/build_all.py` (it runs the audit as a gate).
Boxes are ordered by their *default* values; if a parameter change swaps two faces, OpenSCAD warns about a negative cube.

## Key facts (default parameters)
| | |
|---|---|
| Overall height / footprint | **{V(M.station_h):.0f} mm** (base underside → funnel rim) · {V(M.base_l):.0f} × {V(M.base_w):.0f} mm |
| A_f / A_r | {Af:.0f} mm² (Ø{V(M.funnel_d):.0f}) / {Ar:.0f} mm² (jar ID {V(M.res_id):.0f}) |
| **Rainfall** | **R = (A_r/A_f)·Δh = {K:.4f}·Δh**;  1 mm rain = {KI:.3f} mm level rise;  100 mL in the funnel = {val['rain']['rain_for_100mL_mm']:.2f} mm rain |
| Capacity | 500 mL ⇔ **{val['rain']['rain_at_500mL_mm']:.1f} mm of rain** ({val['rain']['level_at_500mL_mm']:.0f} mm of water level) |
| Sensor face height | {zmin:.0f}–{zmin + det * (kmax - 1):.0f} mm, {kmax} detents of {det:.0f} mm (nominal {zface:.0f}); empty-jar distance at nominal ≈ {dempty:.0f} mm |
| Jar removal | lift {V(M.jar_lift):.0f} mm out of the seat, slide forward; {ec['clearance_rim_to_lowest_transducer_face']:.0f} mm clearance to the lowest transducer face (swept-path check) |
| Printed filament (est., 50 % effective fill) | ≈ {tot_fil} g for the 4 parts |
""")

# ================================================================================================ CHANGELOG / review response
w(os.path.join(D, 'CHANGELOG_v2.md'), f"""
# Revision 2 – response to the engineering review

## 1 · Fewer printed components
| Requirement | Result |
|---|---|
| Integrated funnel + outlet | `funnel`: one revolved body, Ø{V(M.funnel_d):.0f} rim → neck → Ø{2 * V(M.spout_r):.0f} spout (in the arm socket) → Ø{2 * V(M.tube_r):.1f} drain tube, bore Ø{2 * V(M.bore_r):.1f}, tip at z={V(M.tip_z):.0f}. Prints rim-down, {stl['funnel']['extent'][2]:.0f} mm tall, no supports. |
| Main frame with integrated base + reservoir seating | `frame_base`: base plate + **integral {V(M.ring_h):.0f} mm seat** (3 soft grip ribs, lead-in chamfer) + lower column. |
| Frame as one piece if it fits | It fits the volume but needs ≈{sup['frame_onepiece']['support_air_volume_cm3']:.0f} cm³ of support under the arm ⇒ minimum support-free split = **2 sections** (base+column / arm), one snap-in tenon. One-piece alternative supplied. |
| Purchased electronics box | Yes. Reference model + minimum inside size {V(M.pb_in_l):.0f}×{V(M.pb_in_w):.0f}×{V(M.pb_in_h):.0f} mm (see `BOM.md`). No printed enclosure. |
| No unnecessary brackets/adapters | Removed: separate ring, drain tube, lower column, pedestal, printed box + lid. 9 → 4 printed parts. |

## 2 · Rainfall formula
You were right: with R the rain depth over the funnel, the water volume is R·A_f, which fills the jar to Δh = R·A_f/A_r, so **R = (A_r/A_f)·Δh = {K:.4f}·Δh**.
Revision 1 used A_f/A_r (= {KI:.4f}) because the original brief wrote it that way; I should have flagged it, and my own calibration text (100 mL → 8.84 mm) already contradicted the formula in the firmware sketch.
Corrected in: `README`, `CALIBRATION.md` (tables, examples, firmware), drawings (title block), `validate.py` (assertion: {K:.4f} × {val['rain']['level_rise_for_100mL_mm']:.2f} mm = {val['rain']['self_check_100mL_rain_from_formula_mm']:.3f} mm = 100 mL / A_f). The inverted factor now only appears in the changelog and as "level rise per mm of rain".

## 3 · `04_sensor_mount.stl` not watertight (36 bad edges)
* **I cannot re-export with OpenSCAD here** (not installed). So the OpenSCAD export of the *new* holder is **unverified by me**; the Python-generated STL is verified watertight, which – as this bug shows – is **not sufficient**.
* **Root cause (analysis, not reproduction):** OpenSCAD (CGAL) positions geometry with exact rational arithmetic on the emitted doubles. In rev. 1 the hanger bar's −x face (`x_bar − bar_t/2`) and the cup's +x face (`x_s + cup_ox/2`) were *meant* to be the same plane but were computed through different floating-point paths and differ by 1.776×10⁻¹⁵ mm. OpenSCAD keeps that as a real micron-scale sliver, which exports as degenerate triangles ⇒ bad edges. My kernel welds vertices closer than 3 µm, so my own check passed. Only the sensor mount contained such a pair (found by `tools/exact_audit.py` run on rev. 1), matching your result (8 of 9 clean).
* **Fix:** the bar now overlaps the cup end wall by {V(M.bar_embed):.1f} mm (no shared plane); the same rule is used everywhere (`ovl` = {V(M.ovl):.1f} mm). A new audit **gate** in `build_all.py` fails the build if any two axis-aligned planes are within 10⁻⁴ mm of each other but not identical. **Result: 0 near-coincident pairs in all {len(aud)} model parts.**
* The audit found a *second*, similar problem while I was changing the pawl (two cutter faces 4×10⁻¹⁶ mm apart – identical by luck at the old dimension). Fixed by overshoot; this shows why the audit must be re-run after any parameter change.
* A separate mesh check also caught a real touching-edge defect in rev. 2 development (a window apex exactly on the pocket floor plane) – fixed.
* Caveat: the audit covers axis-aligned planes only (not slanted/curved faces). It is a strong proxy, **not** a substitute for compiling in OpenSCAD.

## 4 · Ultrasonic positioning
See `SENSOR_POSITIONING.md`. Summary: your doubt about the 22 mm offset was justified. With the beam modelled as two ±15° cones, the region where both overlap (the only place an echo can come from) touches the jar wall from **{v1[15]['wall_depth']:.0f} mm depth in v1 ({v1[15]['wall_frac_pct']}% of the measuring range)**; v1's own check only tested the water stream and missed this.
v2: sensor on the jar axis, transducer line along the arm, drain tube {V(M.e_o):.0f} mm away on the arm axis, lowest sensor position only {ec['clearance_rim_to_lowest_transducer_face']:.0f} mm above the lifted jar rim (shorter acoustic path). Geometric result: no wall contact at ±10°/±15°; stream clearance ≥ {min(r['a15']['stream_gap_lens'] for r in beam.values()):.1f} mm at ±15° (all detents). **This is geometry, not a guarantee of real accuracy** – bench protocol included.

## 5 · Preserved
Ø120 funnel · transparent removable jar · vertical support · downward-facing HC-SR04 · PETG · tool-free snap/slide/press fits · separate electronics box · ESP32 + 830-point breadboard compatibility.

## 6 · Validation checklist
| # | Required | Status |
|---|---|---|
| 1 | Compile all OpenSCAD files | **NOT DONE (no OpenSCAD here).** `export_all.sh` step 1 does it. Files are linted only. |
| 2 | Export all STLs with OpenSCAD | **NOT DONE.** `export_all.sh` step 2. The shipped STLs are Python-kernel exports of the same model. |
| 3 | STLs watertight/manifold | **Done for the shipped STLs** (re-read from disk, 4 printed + alternative + references). **Pending for the OpenSCAD exports** – `verify_stl.py` runs automatically in `export_all.sh`. |
| 4 | Printer build volume | Done: {', '.join(f"{n} {stl[n]['extent'][0]:.0f}×{stl[n]['extent'][1]:.0f}×{stl[n]['extent'][2]:.0f}" for n in PR)} (limit {V(M.bed_x):.0f}×{V(M.bed_y):.0f}×{V(M.bed_z):.0f}). |
| 5 | Snap-fit interfaces | Geometry/interference done; strains & forces are **calculations** (see `VALIDATION_REPORT.md`). |
| 6 | Sensor orientation + reservoir clearance | Done (geometric): transducer holes open −Z; swept-path jar removal 0 collisions; {ec['clearance_rim_to_lowest_transducer_face']:.0f} mm / {ec['clearance_rim_to_drain_tip']:.0f} mm clearances. |
| 7 | Rainfall calculation corrected | Done + automatic self-check. |
| 8 | Renders + technical drawings regenerated | Done (assembly, exploded, front/side/iso, 2 drawing sheets, print layout, sensor layout figure). |
| 9 | README + assembly instructions | Done. |
""")

# ================================================================================================ SENSOR POSITIONING
def row(a, lab, r):
    return f"| {lab} | ±{a}° | {r['wall_depth'] if r['wall_depth'] else 'never'} | {r['wall_frac_pct']} % | {r['stream_gap_lens']:+.1f} mm |"
w(os.path.join(D, 'SENSOR_POSITIONING.md'), f"""
# Sensor and outlet positioning – study and verification protocol

**Honesty note.** Everything in section 1–2 is a *geometric* model (two idealised cones). Real HC-SR04 modules have side lobes, differing beam widths, and the water surface moves. A passing geometric margin does **not** prove accurate readings. Section 4 is a bench protocol to find out.

## 1 · What the beam model says
Model: transmitter and receiver cones (Ø{V(M.us_xdcr_d):.0f} mm transducers, {V(M.us_xdcr_pitch):.0f} mm apart, half-angle α). An echo needs a reflecting point inside **both** cones (the *lens*, long axis perpendicular to the transducer line). `docs/sensor_layout_comparison.png` shows the lens at the empty-jar depth.

| Layout | α | lens touches jar wall from depth | % of measuring range (50 mm … empty) | min. clearance lens ↔ falling water |
|---|---|---|---|---|
""" + "\n".join(row(a, 'v1: sensor 22 mm off-axis, line ∥ Y, drain 42 mm', v1[a]) for a in (10, 15, 20)) + "\n" + "\n".join(row(a, f'**v2: sensor on jar axis, line ∥ X, drain {V(M.e_o):.0f} mm**', v2[a]) for a in (10, 15, 20)) + f"""

**Reading:** v1 was clearly worse – at the datasheet-like ±15° the useful beam already hit the wall over more than half of the measuring range. Moving the sensor to the jar axis removes wall contact up to ±15° (at ±20° only the last few mm above the floor).
Turning the module so the transducer line runs along the arm matters: the lens is *longest perpendicular to the line*, so with the line along X the lens is short toward the drain (X) and long toward the empty side walls (Y), where there is room. With the line along Y (variant B in the study) the lens would reach the stream at ±15°.

## 2 · Outlet position
Drain tube {V(M.e_o):.0f} mm from the axis on the arm centre line (arm width stays {V(M.arm_w):.0f} mm, no outrigger). Water column radius {V(M.bore_r):.2f} mm ⇒ its edge is {V(M.res_id) / 2 - V(M.e_o) - V(M.bore_r):.1f} mm from the jar wall (tolerance of the jar position in the seat is ±0.5 mm).
Tested alternatives (`tools/sensor_study.py`): 34 mm (more beam clearance lost), 42 mm (stream edge < 4 mm from the wall – risk of hitting the rim/wall in wind); {V(M.e_o):.0f} mm is the compromise. It is the parameter `e_o`.

Stream clearance to the lens (min over the whole fall, geometric):

| detent | face z | empty distance | ±10° | ±15° | ±20° (stress) | printed part in the cone | wall touched (±20°) from |
|---|---|---|---|---|---|---|---|
""" + "\n".join(f"| {int(k[1:]) + 1} | {r['z_face']:.0f} | {r['d_empty']:.0f} | {r['a10']['stream_gap_lens']:+.1f} | {r['a15']['stream_gap_lens']:+.1f} | {r['a20']['stream_gap_lens']:+.1f} | {sum(r['a15']['printed_part_hits'].values())} | {r['a20']['wall_touch_depth']} |" for k, r in beam.items()) + f"""

Use **detent 1** (lowest, shortest path) unless you must clear something; higher detents trade stream clearance for nothing. At ±20° the cones clip the stream near the surface at every detent – if your module's real beam is that wide, move `e_o` outward (≤ 42) or use a 3.3 V narrow-beam variant.

## 3 · Removability
* Jar: lift {V(M.jar_lift):.0f} mm out of the seat and slide forward; swept-path test ⇒ {rem['k0']['colliding_steps']}/{rem['k3']['colliding_steps']}/{rem['k5']['colliding_steps']} colliding steps of {rem['k0']['steps']} (detents 1/4/6). Lifted rim ↔ lowest transducer face: {ec['clearance_rim_to_lowest_transducer_face']:.0f} mm; ↔ drain tip: {ec['clearance_rim_to_drain_tip']:.0f} mm.
* Sensor: pull the holder down out of the arm slot (detent releases at ≈ {snap['sensor_detent_pawl']['withdrawal_force_N']} N calculated), or lift the PCB out of the cup (two tongues).

## 4 · Bench verification protocol (to be performed – not yet done)
Log 50 readings per condition (median and standard deviation). Suggested acceptance (adjust to your needs): median error ≤ 1 mm of level, σ ≤ 0.5 mm.
1. **Reference**: ruler / calipers on the level in the jar at 5 levels from 60 mm down to 50 mm below the face.
2. **Stream off vs. on**: drip 5 mL/s into the funnel; compare medians at the same level. Difference > 1 mm ⇒ the stream or its ripples disturb the reading.
3. **Wall echo**: with a dry jar and with levels at 20 / 50 / 80 mm, move a flat card around the jar mouth; a reading that changes without changing the level means the wall/rim is being heard. Repeat with the jar rotated.
4. **Side lobes**: measure the same level with the lowest vs highest detent; large differences point to lobes/wall.
5. **Mitigations if tests fail (in this order):** lower detent; shorter jar (`res_h` 90 reduces the empty distance by 20 mm); first-echo + median + outlier rejection in firmware; temperature compensation; larger `e_o`; an absorbent (foam) liner strip on the upper inner wall (not designed or tested here).
6. **Condensation / droplets on the transducers** and **foam/bubbles** from the falling stream cannot be assessed geometrically.
""")

# ================================================================================================ BOM
rows = [('01_frame_base.stl', 'Base + integral reservoir seat + lower column', 'frame_base'), ('02_frame_arm.stl', 'Column cap + horizontal arm', 'frame_arm'), ('03_funnel.stl', 'Funnel Ø120 with integrated drain tube', 'funnel'), ('04_sensor_holder.stl', 'HC-SR04 holder with hanger bar', 'sensor_holder')]
w(os.path.join(D, 'BOM.md'), f"""
# Bill of materials

## 3D-printed parts (PETG) – 4 parts
| # | STL | Part | Print size X×Y×Z (mm) | Volume (cm³) | Filament est.* |
|---|---|---|---|---|---|
""" + "\n".join(f"| {i + 1} | `stl/{f}` | {d} | {sn[k]['extent'][0]:.0f} × {sn[k]['extent'][1]:.0f} × {sn[k]['extent'][2]:.0f} | {sn[k]['volume_cm3']:.1f} | {fil(k)} g |" for i, (f, d, k) in enumerate(rows)) + f"""

\\* solid volume × 1.27 g/cm³ × 0.5 (4 walls + 30 % infill) – an estimate. Total ≈ **{tot_fil} g**. Optional: `stl/alternative/ALT_frame_onepiece_SUPPORTS_REQUIRED.stl` replaces parts 01 + 02 (supports required; not recommended).
Print one spare `04_sensor_holder` (it carries the snap features).

## Purchased parts
| Qty | Item | Notes |
|---|---|---|
| 1 | Clear straight-sided cylindrical jar, **OD {V(M.res_od):.0f} ±0.5 mm, wall ≈ {V(M.res_wall):.0f} mm, height ≥ {V(M.res_h):.0f} mm**, flat bottom | Measure yours; edit `res_od`, `res_wall`, `res_h`, `res_floor` if different. |
| 1 (+1 spare) | HC-SR04 module (45 × 20 mm PCB, Ø16 transducers) | 3.3 V variants (HC-SR04P) avoid the ECHO divider. |
| 1 | ESP32 DevKit V1 (30-pin, ≈ {V(M.esp_l):.0f} × {V(M.esp_w):.1f} mm) | |
| 1 | Full-size 830-point breadboard {V(M.bb_l):.0f} × {V(M.bb_w):.0f} mm | self-adhesive back |
| **1** | **Plastic electronics box (ABS/PC, gasketed lid), inside ≥ {box['min_recommended_inside_mm'][0]} × {box['min_recommended_inside_mm'][1]} × {box['min_recommended_inside_mm'][2]} mm** (reference model uses {V(M.pb_in_l):.0f} × {V(M.pb_in_w):.0f} × {V(M.pb_in_h):.0f}) | Choose by inside size and a gasketed lid. IP rating is the manufacturer's claim for the empty box – **not verified here**. |
| 2 | Cable glands (PG9/PG11 or M16/M20 to match the box) | one for the sensor cable, one for the USB cable (or a panel-mount USB extension). Drill the box yourself. |
| 1 | 1 kΩ + 1 kΩ + 1 kΩ (or 1 kΩ + 2 kΩ) resistors | ECHO level divider (plugs into the breadboard) |
| 6–8 | Dupont jumper wires + one 4-way female lead (≥ 40 cm, flexible) | |
| 1 | Micro-USB cable + 5 V supply | |
| 4 | Self-adhesive rubber feet Ø{2 * V(M.foot_r) - 2:.0f}–{2 * V(M.foot_r):.0f} mm, ≤ 3 mm | sit in the recesses under the base |
| 6–10 | Cable ties 2.5 × 100 mm | strain relief, tie-down slots, cable routing |
| optional | DS18B20 temperature sensor; silica-gel sachet; ASA filament for permanent outdoor use | |

No screws, nuts, bolts, glue or special tools are needed for the station. (The purchased box usually has its own lid screws.)
""")

# ================================================================================================ ASSEMBLY
w(os.path.join(D, 'ASSEMBLY_GUIDE.md'), f"""
# Assembly guide (tool-free)

Reference: `exploded_view_iso.png`, `technical_drawing_sheet1.png`.   *Nothing here has been physically tried – expect to adjust `clr_press` after your first fit test.*

## 0 · Fit check
Dry-fit the `frame_arm` tenon in the `frame_base` pocket. Firm hand pressure, no hammering. Too tight → `clr_press` +0.05; too loose → −0.05; re-export.

## 1 · Frame
1. Stick the 4 rubber feet in the recesses under the base.
2. Push the **`frame_arm` tenon** (the narrow foot with two tongues) straight down into the pocket in the top of the column until its shoulder rests on the column. Two clicks = the hooks sit in the side windows. *Release:* push both hooks inward through the windows (a pen works) and lift.

## 2 · Funnel
3. Lower the **funnel** from above: the drain tube goes down through the round socket in the arm; the neck sits flat on the arm top. Three small crush ribs give a friction fit. Nothing else is needed – the drain is part of the funnel.

## 3 · Sensor
4. Put the HC-SR04 into the holder **transducers down** through the two holes, **header towards the −Y side** (the cable notch). Slide the board under the two rigid lips on the −Y wall, then press the +Y edge down until the two flexing tongues click over it.
5. Plug the 4-way lead onto the header; take it out through the notch.
6. Push the holder's **bar up from below** through the arm slot until a detent clicks. Nominal = detent 1 (face z = {zmin:.0f} mm, lowest). Each further click raises the sensor {det:.0f} mm (up to {zmin + det * (kmax - 1):.0f}). The transducers must stay unobstructed and level.

## 4 · Reservoir
7. Slide the **jar** in from the front at least {V(M.jar_lift):.0f} mm above the base, centre it under the sensor, lower it into the seat (three soft ribs hold it). *To empty:* lift it {V(M.jar_lift):.0f} mm, slide forward, pour. Both the sensor and the drain stay in place.

## 5 · Electronics (purchased box, kept away from the jar)
8. Peel the breadboard's backing and stick it on the box floor; plug the ESP32 in with the USB end towards the end that has {box['end_gap_each_mm']:.0f} mm free.
9. Drill/punch two gland holes (sensor cable, USB cable); fit the glands; tie the cables inside as strain relief. Close the lid on its gasket.

| HC-SR04 | ESP32 | Note |
|---|---|---|
| VCC | VIN (5 V) | |
| GND | GND | |
| TRIG | GPIO 5 | |
| ECHO | GPIO 18 **via divider** | ECHO → 1 kΩ → GPIO 18; GPIO 18 → 2 kΩ → GND (5 V → 3.3 V). Skip only with a 3.3 V module. |

## 6 · Install
10. Level surface; outdoors anchor the base with cable ties through the 4 slots – the station is light ({stab['total_empty_g']} g empty, estimate).
11. Calibrate (`CALIBRATION.md`) and run the bench protocol (`SENSOR_POSITIONING.md` §4) before trusting numbers.
""")

# ================================================================================================ PRINTING
ori = {'frame_base': 'upright, as exported (base plate on the bed)', 'frame_arm': 'on its side (flat on the 36 mm face)', 'funnel': 'rim DOWN', 'sensor_holder': 'on its end (bar face on the bed)'}
w(os.path.join(D, 'PRINTING_PETG.md'), f"""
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
""" + "\n".join(f"| `{stl[k]['file'].split('/')[-1]}` | {ori[k]} | {stl[k]['extent'][0]:.0f}×{stl[k]['extent'][1]:.0f}×{stl[k]['extent'][2]:.0f} | {fil(k)} g | none by design (see bridges) |" for _, _, k in rows) + f"""

\\* estimate. All four fit {V(M.bed_x):.0f}×{V(M.bed_y):.0f}×{V(M.bed_z):.0f} mm (checked on the exported STLs).

## Bridges / roofs (computed from the STLs; supports not required but check these)
* `01_frame_base`: 4 foot recesses (cone, roof Ø{2 * V(M.foot_r) - 4:.0f} mm at 2 mm height); 3 column windows and the pocket windows have 45° roofs (flat part ≤ 10 mm).
* `02_frame_arm`: bar slot ceiling 8.5 mm; funnel socket is a teardrop (no roof); tongue voids 2 mm. The part is as wide as the tenon, so nothing hangs in the air.
* `03_funnel`: none (cone is 39° from vertical, spout last).
* `04_sensor_holder`: **PCB pocket ceiling ≈ {V(M.cup_iy):.1f} mm span** – the largest bridge in the project. If it sags, reduce bridge speed / raise fan before adding support. Transducer holes are teardrops.
* **Alternative one-piece frame**: needs supports under the arm (≈ {sup['frame_onepiece']['support_air_volume_cm3']:.0f} cm³ of air below overhangs) and they stand on the jar seat – not recommended.

## First prints (fit coupons)
Print `02_frame_arm` (tenon) and `01_frame_base` first: check tenon-in-pocket, hooks clicking into windows, the jar entering the seat (0.5 mm/side + 0.3 mm rib crush). Adjust `clr_press` / `crush`, re-export.

## Material notes
PETG is moderately UV-stable only; use ASA for permanent outdoor use. Printed parts never hold water (only the funnel interior is wetted and drains). Snap hooks are designed for ≈ {snap['frame_joint_tenon_hooks']['strain_pct']} % bending strain (limit used: 2 %); frequent opening of the same joint will fatigue it – keep a spare `04_sensor_holder`.
""")

# ================================================================================================ CALIBRATION
vols = (50, 100, 200, 300, 400, 500)
tab = "\n".join(f"| {v} | {v * 1000 / Af:.2f} | {v * 1000 / Ar:.2f} | {v * 1000 / Af / K:.2f} |" for v in vols)
rows_det = "\n".join(f"| {r['k'] + 1} | {r['z_face']:.0f} | {r['d_empty']:.0f} | {r['max_usable_level_mm']:.0f} | {r['max_rain_mm']:.0f} | {r['max_volume_mL']} |" for r in val['rain']['by_detent'])
w(os.path.join(D, 'CALIBRATION.md'), f"""
# Rainfall calibration  (corrected formula)

## Formula
Rain depth R over the funnel gives a water volume R·A_f; in the jar that volume raises the level by Δh = R·A_f / A_r. Therefore

```
A_f = π (funnel_d/2)²          = π ({V(M.funnel_d):.0f}/2)²   = {Af:.1f} mm²
A_r = π (reservoir_id/2)²      = π ({V(M.res_id):.0f}/2)²  = {Ar:.1f} mm²
Δh  = D_empty − D_now           (sensor distances, mm; the water surface rises → distance falls)
Rainfall (mm) = (A_r / A_f) · Δh = {K:.4f} · Δh          ⇔   Δh = {KI:.4f} · Rainfall
```
(The factor is **smaller than 1**: the funnel is wider than the jar, so 1 mm of rain raises the water level by {KI:.2f} mm. The inverted form A_f/A_r = {KI:.4f} that appeared in revision 1 was wrong.)

**Check:** 100 mL → R = 100 000 mm³ / {Af:.1f} mm² = **{val['rain']['rain_for_100mL_mm']:.2f} mm**; level rise = 100 000 / {Ar:.1f} = {val['rain']['level_rise_for_100mL_mm']:.2f} mm; {K:.4f} × {val['rain']['level_rise_for_100mL_mm']:.2f} = {K * val['rain']['level_rise_for_100mL_mm']:.2f} mm ✔ (automatic assertion in `tools/validate.py`).

| Volume poured into the funnel (mL) | Rainfall (mm) | Expected level rise (mm) | Sensor distance decreases by (mm) |
|---|---|---|---|
{tab}

(The last two columns are equal; Rainfall = {K:.4f} × level rise.) Measure your own jar **inside** diameter (4 positions) and the funnel diameter at the top edge of the lip; put them into `res_id`/`funnel_d` or directly in the firmware.

## Step by step
1. Level the station, empty dry jar in the seat.
2. **D_empty**: ≥ 50 readings, median (nominal ≈ {dempty:.0f} mm at detent 1).
3. **Temperature compensation**: `v = 331.3 + 0.606·T(°C)` m/s, `distance = v·t_echo/2`. 10 °C error ≈ 1.8 % ≈ 2.3 mm at 125 mm.
4. **Volume calibration**: pour 100 mL into the **funnel** (measuring cylinder), wait 30 s, median distance; repeat to 400 mL. Fit `Δh_measured = k · Δh_expected` with expected {val['rain']['level_rise_for_100mL_mm']:.2f} mm per 100 mL; use `k` to correct the factor: **R = {K:.4f} · Δh / k**.
5. Readback check: 100 mL must read {val['rain']['rain_for_100mL_mm']:.2f} mm ± 0.5 mm.

## Sensor limits
* **Minimum distance**: datasheet 20 mm; trust readings only beyond ≈ 50 mm → empty the jar before the level reaches the limit:

| Detent | Face z (mm) | D_empty (mm) | Max usable level (mm) | Max rain (mm) = {K:.4f}·level | Max volume (mL) |
|---|---|---|---|---|---|
{rows_det}

* **Resolution**: module spec ±3 mm (0.3 cm resolution) ⇒ a single 3 mm level error is **{val['rain']['rain_per_sensor_3mm_mm']:.2f} mm of rain** ({K:.4f} × 3). Use the median of 20–30 pings per minute; achievable repeatability must be measured (`SENSOR_POSITIONING.md` §4).
* **Capacity**: 500 mL = **{val['rain']['rain_at_500mL_mm']:.1f} mm of rain** (level {val['rain']['level_at_500mL_mm']:.0f} mm); usable range by the 50 mm rule is the table above. Empty after heavy events.
* **Emptying detection**: a sudden *increase* of the distance by > 5 mm = jar emptied/removed → set a new D_empty, keep the accumulated rainfall.
* **Evaporation / ripples / foam**: wait 20–30 s after rain stops; evaporation ≈ 1–3 mm/day of level in sun (estimate).
* **Wall echoes**: the geometry keeps the useful beam off the wall at the nominal detent (study), but verify on the bench.

## Firmware sketch (corrected; UNTESTED – not compiled here)
```cpp
const float A_F = {Af:.1f}f;            // mm^2, funnel  (pi*(120/2)^2)
const float A_R = {Ar:.1f}f;             // mm^2, jar inside (pi*(101/2)^2)
const float RAIN_PER_MM_LEVEL = A_R / A_F;   // = {K:.4f}   Rainfall = (A_r / A_f) * delta_h
float readMM(float tempC) {{ /* median of 25 pings, v = 331.3 + 0.606*tempC m/s, distance = v*t/2 */ }}

float D_empty = 0, D_prev = 0, rain_mm = 0;
void update(float D_now) {{
  float dh = D_prev - D_now;                          // level rise since last sample (mm)
  if (dh > 1.0f) rain_mm += RAIN_PER_MM_LEVEL * dh;   // ignore < 1 mm noise
  if (D_now - D_prev > 5.0f) D_empty = D_now;         // jar emptied: new baseline, keep rain_mm
  D_prev = D_now;
}}
// 100 mL poured into the funnel -> dh = {val['rain']['level_rise_for_100mL_mm']:.2f} mm -> rain_mm += {val['rain']['rain_for_100mL_mm']:.2f}
```
""")

# ================================================================================================ VALIDATION
vi = '\n'.join(f"| {k.replace('|', ' × ')} | {v:.1f} | {'intended crush features' if v > 0 else 'none – OK'} |" for k, v in itf.items() if '|' in k)
w(os.path.join(D, 'VALIDATION_REPORT.md'), f"""
# Validation report (revision 2)

Everything below was computed by `tools/build_all.py` / `tools/validate.py` / `tools/exact_audit.py` (re-run to reproduce). ✗/⚠ marks are limits, not hidden.

## 1 · What was NOT verified
* **OpenSCAD compile and export** (not installed here). The shipped STLs are not OpenSCAD output.
* Real printing, fits, snap forces, acoustic behaviour, water-tightness, wind, UV ageing.
* The HC-SR04 / ESP32 / breadboard outlines are nominal.

## 2 · Files
| STL | Triangles | Volume cm³ | Size X×Y×Z | Watertight (re-read) | Fits {V(M.bed_x):.0f}×{V(M.bed_y):.0f}×{V(M.bed_z):.0f} |
|---|---|---|---|---|---|
""" + "\n".join(f"| `{v['file'].split('/')[-1]}` | {v['tris']} | {v['volume_cm3']} | {v['extent'][0]}×{v['extent'][1]}×{v['extent'][2]} | {'✔' if v['watertight'] else '✗'} | {'✔' if v['fits_bed'] else '✗'} |" for v in stl.values()) + f"""

Manifold test: every directed edge appears exactly once and its reverse exactly once; no degenerate triangles; positive volume. Mesh volume vs independent grid sampling of the model: {', '.join(f"{k} {v['diff_pct']:+.1f}%" for k, v in vol.items())}.

## 3 · Exact-coplanarity audit (the rev. 1 failure class)
Replays OpenSCAD's exact positioning (rational translations of the emitted doubles). Near-coincident but unequal plane pairs (gap < 10⁻⁴ mm): **{', '.join(f"{k} {v['near_coincident_lt_1e4']}" for k, v in val['audit'].items())}**. Thin features (< 0.05 mm): {sum(v['thin_features_lt_0p05'] for v in val['audit'].values())}.
Limits: axis-aligned planes only; slanted/curved faces are not covered.

## 4 · Interference between assembled parts (grid-sampled)
| Pair | Overlap mm³ | Meaning |
|---|---|---|
{vi}

PCB lip engagement over the board edge: {itf['pcb_lip_engagement_mm']} mm. Holder × PCB module overlap 0 (module outline nominal).

## 5 · Snap-fit and press-fit interfaces (calculated)
Assumptions: {snap['assumptions']}.

| Interface | Strain | Deflection force / tongue | Insertion | Withdrawal |
|---|---|---|---|---|
| Frame joint tenon (2 tongues, hook {V(M.hook_h):.1f} mm, lead-in {snap['frame_joint_tenon_hooks']['lead_in_angle_deg']}°, retention 45°) | {snap['frame_joint_tenon_hooks']['strain_pct']} % | {snap['frame_joint_tenon_hooks']['deflection_force_N']} N | {snap['frame_joint_tenon_hooks']['both_tongues_insertion_N']} N (both) | {snap['frame_joint_tenon_hooks']['withdrawal_force_N']} N per tongue |
| PCB retaining tongues (2, lip {V(M.lip_in):.1f}) | {snap['pcb_retaining_lips']['strain_pct']} % | {snap['pcb_retaining_lips']['deflection_force_N']} N | {snap['pcb_retaining_lips']['two_tongues_insertion_N']} N (both) | released by hand (flat retention face) |
| Sensor detent pawl ({V(M.n_detent):.0f} × {V(M.detent):.0f} mm) | {snap['sensor_detent_pawl']['strain_pct']} % | {snap['sensor_detent_pawl']['deflection_force_N']} N | {snap['sensor_detent_pawl']['insertion_force_N']} N | {snap['sensor_detent_pawl']['withdrawal_force_N']} N |

Geometry: hook height {snap['tenon_geometry']['hook_height_z_mm']} mm in a {snap['tenon_geometry']['window_height_mm']} mm window ({snap['tenon_geometry']['window_play_z_mm']} mm play), {snap['tenon_geometry']['deflection_space_mm']} mm deflection space behind each tongue, wall at the window {snap['tenon_geometry']['wall_at_window_mm']} mm.
Friction fits: spout ribs {snap['friction_fits']['funnel_spout_crush_per_side_mm']} mm/side, seat grip ribs {snap['friction_fits']['seat_grip_ribs_interference_mm']} mm on the jar, tenon collar {snap['friction_fits']['tenon_collar_interference_per_side_mm']} mm (one side).
Early rev. 2 designs had a 18.7 N detent and a ~33 N four-tongue PCB snap; both were softened after this table showed them.

## 6 · Sensor orientation and acoustic path (geometric)
Transducer holes are in the cup floor and open towards −Z; the skirt ends {V(M.cup_skirt):.0f} mm *above* the face plane. Both cones tested against the three structural printed parts (only space reachable without crossing the jar wall) – **0 samples inside any part at ±10°, ±15°, ±20° for all {kmax} detents**.
Stream clearance and wall contact: `SENSOR_POSITIONING.md` §2. Minimum stream clearance at ±15°: {min(r['a15']['stream_gap_lens'] for r in beam.values()):+.1f} mm (detent 6) … {max(r['a15']['stream_gap_lens'] for r in beam.values()):+.1f} mm (detent 1); at ±20° it is negative (−3.5 … −4.4 mm): the cone edge clips the stream.

## 7 · Reservoir clearance
Swept path (jar solid, ≈1 mm point cloud; up {V(M.jar_lift) + 0.5:.1f} mm then forward 160 mm, 52 steps) vs `frame_arm`, `funnel`, `sensor_holder` (detents 1/4/6) and `frame_base`: **{rem['k0']['colliding_steps']}/{rem['k3']['colliding_steps']}/{rem['k5']['colliding_steps']} colliding steps**. Jar–seat contact while lifting is intended (grip ribs).
Clearances: lifted rim z={ec['rim_after_lift_z']} → lowest transducer face {ec['clearance_rim_to_lowest_transducer_face']} mm; → drain tip {ec['clearance_rim_to_drain_tip']} mm. Sampling accuracy ±1 mm.

## 8 · Purchased electronics box (reference)
Breadboard {V(M.bb_l):.0f}×{V(M.bb_w):.0f}×{V(M.bb_h):.1f} + ESP32 in a {V(M.pb_in_l):.0f}×{V(M.pb_in_w):.0f}×{V(M.pb_in_h):.0f} mm inside volume: end gaps {box['end_gap_each_mm']} mm, side gaps {box['side_gap_each_mm']} mm, headroom above the ESP32 {box['headroom_above_esp32_mm']} mm. Minimum recommended inside size {box['min_recommended_inside_mm']} mm. Whether a specific product's lid/gland/rain rating suits you is **not** assessed.

## 9 · Mass and stability (estimates)
{stab['assumptions']}. Total ≈ {stab['total_empty_g']} g empty / {stab['total_with_500mL_g']} g with 500 mL; centre of gravity x = {stab['cog_empty_mm'][0]} mm (empty).
Rough overturn wind: ≈ {stab['overturn_wind_ms_empty']['sideways']}–{stab['overturn_wind_ms_empty']['towards_front']} m/s empty, {stab['overturn_wind_ms_full']['sideways']} m/s with 500 mL. **Anchor the base outdoors.**

## 10 · Rainfall
`R = (A_r/A_f)·Δh = {K:.4f}·Δh`; assertion in code: {K:.4f} × {val['rain']['level_rise_for_100mL_mm']:.3f} mm = {val['rain']['self_check_100mL_rain_from_formula_mm']:.3f} mm = 100 mL / A_f ({val['rain']['rain_for_100mL_mm']:.3f} mm).
""")
print('docs written')
