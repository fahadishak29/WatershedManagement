# JalDrishti – Smart Rainfall Measurement Station — revision 2 (editable OpenSCAD + STL)

Ø120 mm funnel with integrated drain → removable clear jar; HC-SR04 hangs **under** the arm, both transducers pointing **down**, on the jar axis;
ESP32 + full-size breadboard live in a **purchased** plastic box. Snap-fit / slide-fit / press-fit only – no screws, nuts, glue or tools.

![assembly](docs/renders/assembly_iso.png)

## Status — read this first

| Item | Status |
|---|---|
| **OpenSCAD compile / export** | **NOT done by me – OpenSCAD is not installed in my environment (no binary, no network).** The `.scad` files are generated + syntax-linted, **not compiled**. Run `./export_all.sh` once (it compiles every file, exports every STL and verifies them). In revision 1 your OpenSCAD run showed 8 of 9 STLs clean, which is evidence that the generator's OpenSCAD output is sound, but revision 2 has new geometry that nobody has compiled yet. |
| **STLs in `stl/`** | Produced by my Python kernel from the same model tree. Re-read from disk: closed/manifold, no degenerate triangles, fit 220×220×250 mm. **They are not OpenSCAD exports.** |
| **Sensor-holder non-manifold bug (rev. 1)** | Root cause found by analysis (not reproduced – needs OpenSCAD): two faces that were *designed* to be coplanar differed by **1.8×10⁻¹⁵ mm** in OpenSCAD's exact arithmetic (hanger-bar face vs cup face). My kernel welds vertices closer than 3 µm, so it hid the sliver. Fixed by construction (overlap instead of coincidence) and guarded by `tools/exact_audit.py` — see `docs/CHANGELOG_v2.md`. |
| **Rainfall formula** | Corrected: **Rainfall = (A_r / A_f) × Δh = 0.7084 × Δh** everywhere (docs, tables, firmware sketch, drawings, self-check in `validate.py`: 100 mL → 8.84 mm). |
| **Physical testing** | **None.** No print, fit, snap-force, acoustic, water-tightness or wind test has been performed. All such numbers are calculations/estimates and are labelled so. |

## What changed in revision 2

| | Revision 1 | **Revision 2** |
|---|---|---|
| Printed parts | 9 | **4**: `frame_base`, `frame_arm`, `funnel`, `sensor_holder` |
| Base / ring / lower column | 3 separate parts | **one part** (base + integral reservoir seat + lower column) |
| Funnel / drain tube | 2 parts | **one part** (integrated drain) |
| Electronics enclosure | printed box + lid | **purchased** plastic box (reference model only, min. inside 200×100×60 mm) |
| Sensor position | 22 mm off the jar axis | **on the jar axis**; transducer line along the arm; drain 40 mm off-axis on the arm centre line |
| Rainfall factor | (inverted) | **0.7084** |

## Why the frame is two sections, not one
The one-piece frame **does fit the build volume** (180×160×238 mm, upright) — it is included as `stl/alternative/ALT_frame_onepiece_SUPPORTS_REQUIRED.stl`.
But the 30 mm-thick arm overhangs ≈ 100 mm with nothing under it: an upright print needs about **841 cm³ of support** (upper bound, air below overhangs) compared with 33 cm³ for the base section,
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
| Overall height / footprint | **320 mm** (base underside → funnel rim) · 180 × 160 mm |
| A_f ; A_r | 11310 mm² (Ø120) / 8012 mm² (jar ID 101) |
| **Rainfall** | **R = (A_r/A_f)·Δh = 0.7084·Δh**;  1 mm rain = 1.412 mm level rise;  100 mL in the funnel = 8.84 mm rain |
| Capacity | 500 mL ⇔ **44.2 mm of rain** (62 mm of water level) |
| Sensor face height | 137–162 mm, 6 detents of 5 mm (nominal 137); empty-jar distance at nominal ≈ 125 mm |
| Jar removal | lift 11 mm out of the seat, slide forward; 7 mm clearance to the lowest transducer face (swept-path check) |
| Printed filament (est., 50 % effective fill) | ≈ 439 g for the 4 parts |
