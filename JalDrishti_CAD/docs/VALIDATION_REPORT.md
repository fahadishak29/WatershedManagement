# Validation report (revision 2)

Everything below was computed by `tools/build_all.py` / `tools/validate.py` / `tools/exact_audit.py` (re-run to reproduce). ✗/⚠ marks are limits, not hidden.

## 1 · What was NOT verified
* **OpenSCAD compile and export** (not installed here). The shipped STLs are not OpenSCAD output.
* Real printing, fits, snap forces, acoustic behaviour, water-tightness, wind, UV ageing.
* The HC-SR04 / ESP32 / breadboard outlines are nominal.

## 2 · Files
| STL | Triangles | Volume cm³ | Size X×Y×Z | Watertight (re-read) | Fits 220×220×250 |
|---|---|---|---|---|---|
| `01_frame_base.stl` | 9284 | 370.16 | 180.0×160.0×150.0 | ✔ | ✔ |
| `02_frame_arm.stl` | 1570 | 215.72 | 156.0×124.0×36.2 | ✔ | ✔ |
| `03_funnel.stl` | 31306 | 78.34 | 124.8×124.8×180.0 | ✔ | ✔ |
| `04_sensor_holder.stl` | 1934 | 27.14 | 102.0×25.4×57.8 | ✔ | ✔ |
| `ALT_frame_onepiece_SUPPORTS_REQUIRED.stl` | 10308 | 590.33 | 180.0×160.0×238.0 | ✔ | ✔ |
| `ref_reservoir_jar.stl` | 1326 | 95.16 | 105.0×105.0×110.0 | ✔ | ✔ |
| `ref_hc_sr04_module.stl` | 934 | 6.52 | 45.0×20.0×16.6 | ✔ | ✔ |
| `ref_purchased_box.stl` | 52 | 181.18 | 206.0×106.0×66.0 | ✔ | ✔ |

Manifold test: every directed edge appears exactly once and its reverse exactly once; no degenerate triangles; positive volume. Mesh volume vs independent grid sampling of the model: frame_base -0.3%, frame_arm -0.9%, funnel -0.3%, sensor_holder +0.7%, frame_onepiece -2.6%, reservoir_jar +0.5%.

## 3 · Exact-coplanarity audit (the rev. 1 failure class)
Replays OpenSCAD's exact positioning (rational translations of the emitted doubles). Near-coincident but unequal plane pairs (gap < 10⁻⁴ mm): **frame_base 0, frame_arm 0, funnel 0, sensor_holder 0, frame_onepiece 0, reservoir_jar 0, pcb_module 0, purchased_box 0**. Thin features (< 0.05 mm): 0.
Limits: axis-aligned planes only; slanted/curved faces are not covered.

## 4 · Interference between assembled parts (grid-sampled)
| Pair | Overlap mm³ | Meaning |
|---|---|---|
| frame_base × frame_arm | 6.7 | intended crush features |
| frame_base × funnel | 0.0 | none – OK |
| frame_base × sensor_holder | 0.0 | none – OK |
| frame_base × reservoir_jar | 14.2 | intended crush features |
| frame_base × pcb_module | 0.0 | none – OK |
| frame_arm × funnel | 9.4 | intended crush features |
| frame_arm × sensor_holder | 0.0 | none – OK |
| frame_arm × reservoir_jar | 0.0 | none – OK |
| frame_arm × pcb_module | 0.0 | none – OK |
| funnel × sensor_holder | 0.0 | none – OK |
| funnel × pcb_module | 0.0 | none – OK |
| sensor_holder × pcb_module | 0.0 | none – OK |

PCB lip engagement over the board edge: 0.7 mm. Holder × PCB module overlap 0 (module outline nominal).

## 5 · Snap-fit and press-fit interfaces (calculated)
Assumptions: E = 2000 MPa (printed PETG along layers), friction mu = 0.4, tongues modelled as end-loaded cantilevers; indicative only.

| Interface | Strain | Deflection force / tongue | Insertion | Withdrawal |
|---|---|---|---|---|
| Frame joint tenon (2 tongues, hook 0.9 mm, lead-in 12.7°, retention 45°) | 0.53 % | 7.08 N | 9.8 N (both) | 16.5 N per tongue |
| PCB retaining tongues (2, lip 1.0) | 0.93 % | 6.46 N | 12.4 N (both) | released by hand (flat retention face) |
| Sensor detent pawl (6 × 5 mm) | 0.62 % | 7.0 N | 7.9 N | 7.9 N |

Geometry: hook height 6.9 mm in a 7.7 mm window (0.8 mm play), 2.0 mm deflection space behind each tongue, wall at the window 4.85 mm.
Friction fits: spout ribs 0.1 mm/side, seat grip ribs 0.3 mm on the jar, tenon collar 0.1 mm (one side).
Early rev. 2 designs had a 18.7 N detent and a ~33 N four-tongue PCB snap; both were softened after this table showed them.

## 6 · Sensor orientation and acoustic path (geometric)
Transducer holes are in the cup floor and open towards −Z; the skirt ends 3 mm *above* the face plane. Both cones tested against the three structural printed parts (only space reachable without crossing the jar wall) – **0 samples inside any part at ±10°, ±15°, ±20° for all 6 detents**.
Stream clearance and wall contact: `SENSOR_POSITIONING.md` §2. Minimum stream clearance at ±15°: +0.4 mm (detent 6) … +7.9 mm (detent 1); at ±20° it is negative (−3.5 … −4.4 mm): the cone edge clips the stream.

## 7 · Reservoir clearance
Swept path (jar solid, ≈1 mm point cloud; up 11.5 mm then forward 160 mm, 52 steps) vs `frame_arm`, `funnel`, `sensor_holder` (detents 1/4/6) and `frame_base`: **0/0/0 colliding steps**. Jar–seat contact while lifting is intended (grip ribs).
Clearances: lifted rim z=130.0 → lowest transducer face 7.0 mm; → drain tip 10.0 mm. Sampling accuracy ±1 mm.

## 8 · Purchased electronics box (reference)
Breadboard 165×55×9.5 + ESP32 in a 200×100×60 mm inside volume: end gaps 17.5 mm, side gaps 22.5 mm, headroom above the ESP32 34.5 mm. Minimum recommended inside size [195, 75, 52] mm. Whether a specific product's lid/gland/rain rating suits you is **not** assessed.

## 9 · Mass and stability (estimates)
PETG 1.27 g/cm3, effective solid fraction 0.50; jar 120 g assumed; water 500 g; wind: Cd 1.3, A 0.0155 m2, centre of pressure 250 mm (order of magnitude only). Total ≈ 574 g empty / 1074 g with 500 mL; centre of gravity x = -4.1 mm (empty).
Rough overturn wind: ≈ 12.2–13.2 m/s empty, 16.7 m/s with 500 mL. **Anchor the base outdoors.**

## 10 · Rainfall
`R = (A_r/A_f)·Δh = 0.7084·Δh`; assertion in code: 0.7084 × 12.482 mm = 8.842 mm = 100 mL / A_f (8.842 mm).
