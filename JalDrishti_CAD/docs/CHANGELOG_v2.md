# Revision 2 – response to the engineering review

## 1 · Fewer printed components
| Requirement | Result |
|---|---|
| Integrated funnel + outlet | `funnel`: one revolved body, Ø120 rim → neck → Ø20 spout (in the arm socket) → Ø14.4 drain tube, bore Ø9.5, tip at z=140. Prints rim-down, 180 mm tall, no supports. |
| Main frame with integrated base + reservoir seating | `frame_base`: base plate + **integral 10 mm seat** (3 soft grip ribs, lead-in chamfer) + lower column. |
| Frame as one piece if it fits | It fits the volume but needs ≈841 cm³ of support under the arm ⇒ minimum support-free split = **2 sections** (base+column / arm), one snap-in tenon. One-piece alternative supplied. |
| Purchased electronics box | Yes. Reference model + minimum inside size 200×100×60 mm (see `BOM.md`). No printed enclosure. |
| No unnecessary brackets/adapters | Removed: separate ring, drain tube, lower column, pedestal, printed box + lid. 9 → 4 printed parts. |

## 2 · Rainfall formula
You were right: with R the rain depth over the funnel, the water volume is R·A_f, which fills the jar to Δh = R·A_f/A_r, so **R = (A_r/A_f)·Δh = 0.7084·Δh**.
Revision 1 used A_f/A_r (= 1.4116) because the original brief wrote it that way; I should have flagged it, and my own calibration text (100 mL → 8.84 mm) already contradicted the formula in the firmware sketch.
Corrected in: `README`, `CALIBRATION.md` (tables, examples, firmware), drawings (title block), `validate.py` (assertion: 0.7084 × 12.48 mm = 8.842 mm = 100 mL / A_f). The inverted factor now only appears in the changelog and as "level rise per mm of rain".

## 3 · `04_sensor_mount.stl` not watertight (36 bad edges)
* **I cannot re-export with OpenSCAD here** (not installed). So the OpenSCAD export of the *new* holder is **unverified by me**; the Python-generated STL is verified watertight, which – as this bug shows – is **not sufficient**.
* **Root cause (analysis, not reproduction):** OpenSCAD (CGAL) positions geometry with exact rational arithmetic on the emitted doubles. In rev. 1 the hanger bar's −x face (`x_bar − bar_t/2`) and the cup's +x face (`x_s + cup_ox/2`) were *meant* to be the same plane but were computed through different floating-point paths and differ by 1.776×10⁻¹⁵ mm. OpenSCAD keeps that as a real micron-scale sliver, which exports as degenerate triangles ⇒ bad edges. My kernel welds vertices closer than 3 µm, so my own check passed. Only the sensor mount contained such a pair (found by `tools/exact_audit.py` run on rev. 1), matching your result (8 of 9 clean).
* **Fix:** the bar now overlaps the cup end wall by 0.6 mm (no shared plane); the same rule is used everywhere (`ovl` = 0.6 mm). A new audit **gate** in `build_all.py` fails the build if any two axis-aligned planes are within 10⁻⁴ mm of each other but not identical. **Result: 0 near-coincident pairs in all 8 model parts.**
* The audit found a *second*, similar problem while I was changing the pawl (two cutter faces 4×10⁻¹⁶ mm apart – identical by luck at the old dimension). Fixed by overshoot; this shows why the audit must be re-run after any parameter change.
* A separate mesh check also caught a real touching-edge defect in rev. 2 development (a window apex exactly on the pocket floor plane) – fixed.
* Caveat: the audit covers axis-aligned planes only (not slanted/curved faces). It is a strong proxy, **not** a substitute for compiling in OpenSCAD.

## 4 · Ultrasonic positioning
See `SENSOR_POSITIONING.md`. Summary: your doubt about the 22 mm offset was justified. With the beam modelled as two ±15° cones, the region where both overlap (the only place an echo can come from) touches the jar wall from **90 mm depth in v1 (56% of the measuring range)**; v1's own check only tested the water stream and missed this.
v2: sensor on the jar axis, transducer line along the arm, drain tube 40 mm away on the arm axis, lowest sensor position only 7 mm above the lifted jar rim (shorter acoustic path). Geometric result: no wall contact at ±10°/±15°; stream clearance ≥ 0.4 mm at ±15° (all detents). **This is geometry, not a guarantee of real accuracy** – bench protocol included.

## 5 · Preserved
Ø120 funnel · transparent removable jar · vertical support · downward-facing HC-SR04 · PETG · tool-free snap/slide/press fits · separate electronics box · ESP32 + 830-point breadboard compatibility.

## 6 · Validation checklist
| # | Required | Status |
|---|---|---|
| 1 | Compile all OpenSCAD files | **NOT DONE (no OpenSCAD here).** `export_all.sh` step 1 does it. Files are linted only. |
| 2 | Export all STLs with OpenSCAD | **NOT DONE.** `export_all.sh` step 2. The shipped STLs are Python-kernel exports of the same model. |
| 3 | STLs watertight/manifold | **Done for the shipped STLs** (re-read from disk, 4 printed + alternative + references). **Pending for the OpenSCAD exports** – `verify_stl.py` runs automatically in `export_all.sh`. |
| 4 | Printer build volume | Done: frame_base 180×160×150, frame_arm 156×124×36, funnel 125×125×180, sensor_holder 102×25×58 (limit 220×220×250). |
| 5 | Snap-fit interfaces | Geometry/interference done; strains & forces are **calculations** (see `VALIDATION_REPORT.md`). |
| 6 | Sensor orientation + reservoir clearance | Done (geometric): transducer holes open −Z; swept-path jar removal 0 collisions; 7 mm / 10 mm clearances. |
| 7 | Rainfall calculation corrected | Done + automatic self-check. |
| 8 | Renders + technical drawings regenerated | Done (assembly, exploded, front/side/iso, 2 drawing sheets, print layout, sensor layout figure). |
| 9 | README + assembly instructions | Done. |
