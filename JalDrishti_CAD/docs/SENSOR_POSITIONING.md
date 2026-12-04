# Sensor and outlet positioning – study and verification protocol

**Honesty note.** Everything in section 1–2 is a *geometric* model (two idealised cones). Real HC-SR04 modules have side lobes, differing beam widths, and the water surface moves. A passing geometric margin does **not** prove accurate readings. Section 4 is a bench protocol to find out.

## 1 · What the beam model says
Model: transmitter and receiver cones (Ø16 mm transducers, 26 mm apart, half-angle α). An echo needs a reflecting point inside **both** cones (the *lens*, long axis perpendicular to the transducer line). `docs/sensor_layout_comparison.png` shows the lens at the empty-jar depth.

| Layout | α | lens touches jar wall from depth | % of measuring range (50 mm … empty) | min. clearance lens ↔ falling water |
|---|---|---|---|---|
| v1: sensor 22 mm off-axis, line ∥ Y, drain 42 mm | ±10° | 136.0 | 4 % | +29.9 mm |
| v1: sensor 22 mm off-axis, line ∥ Y, drain 42 mm | ±15° | 90.0 | 56 % | +18.0 mm |
| v1: sensor 22 mm off-axis, line ∥ Y, drain 42 mm | ±20° | 66.0 | 82 % | +3.9 mm |
| **v2: sensor on jar axis, line ∥ X, drain 40 mm** | ±10° | never | 0 % | +19.2 mm |
| **v2: sensor on jar axis, line ∥ X, drain 40 mm** | ±15° | never | 0 % | +7.6 mm |
| **v2: sensor on jar axis, line ∥ X, drain 40 mm** | ±20° | 124.0 | 3 % | -2.8 mm |

**Reading:** v1 was clearly worse – at the datasheet-like ±15° the useful beam already hit the wall over more than half of the measuring range. Moving the sensor to the jar axis removes wall contact up to ±15° (at ±20° only the last few mm above the floor).
Turning the module so the transducer line runs along the arm matters: the lens is *longest perpendicular to the line*, so with the line along X the lens is short toward the drain (X) and long toward the empty side walls (Y), where there is room. With the line along Y (variant B in the study) the lens would reach the stream at ±15°.

## 2 · Outlet position
Drain tube 40 mm from the axis on the arm centre line (arm width stays 36 mm, no outrigger). Water column radius 4.75 mm ⇒ its edge is 5.8 mm from the jar wall (tolerance of the jar position in the seat is ±0.5 mm).
Tested alternatives (`tools/sensor_study.py`): 34 mm (more beam clearance lost), 42 mm (stream edge < 4 mm from the wall – risk of hitting the rim/wall in wind); 40 mm is the compromise. It is the parameter `e_o`.

Stream clearance to the lens (min over the whole fall, geometric):

| detent | face z | empty distance | ±10° | ±15° | ±20° (stress) | printed part in the cone | wall touched (±20°) from |
|---|---|---|---|---|---|---|---|
| 1 | 137 | 125 | +19.3 | +7.9 | -3.5 | 0 | None |
| 2 | 142 | 130 | +17.7 | +5.6 | -4.4 | 0 | 126.0 |
| 3 | 147 | 135 | +16.9 | +5.2 | -4.4 | 0 | 126.0 |
| 4 | 152 | 140 | +16.1 | +3.8 | -4.4 | 0 | 126.0 |
| 5 | 157 | 145 | +15.3 | +1.8 | -4.4 | 0 | 126.0 |
| 6 | 162 | 150 | +14.9 | +0.4 | -4.4 | 0 | 126.0 |

Use **detent 1** (lowest, shortest path) unless you must clear something; higher detents trade stream clearance for nothing. At ±20° the cones clip the stream near the surface at every detent – if your module's real beam is that wide, move `e_o` outward (≤ 42) or use a 3.3 V narrow-beam variant.

## 3 · Removability
* Jar: lift 11 mm out of the seat and slide forward; swept-path test ⇒ 0/0/0 colliding steps of 52 (detents 1/4/6). Lifted rim ↔ lowest transducer face: 7 mm; ↔ drain tip: 10 mm.
* Sensor: pull the holder down out of the arm slot (detent releases at ≈ 7.9 N calculated), or lift the PCB out of the cup (two tongues).

## 4 · Bench verification protocol (to be performed – not yet done)
Log 50 readings per condition (median and standard deviation). Suggested acceptance (adjust to your needs): median error ≤ 1 mm of level, σ ≤ 0.5 mm.
1. **Reference**: ruler / calipers on the level in the jar at 5 levels from 60 mm down to 50 mm below the face.
2. **Stream off vs. on**: drip 5 mL/s into the funnel; compare medians at the same level. Difference > 1 mm ⇒ the stream or its ripples disturb the reading.
3. **Wall echo**: with a dry jar and with levels at 20 / 50 / 80 mm, move a flat card around the jar mouth; a reading that changes without changing the level means the wall/rim is being heard. Repeat with the jar rotated.
4. **Side lobes**: measure the same level with the lowest vs highest detent; large differences point to lobes/wall.
5. **Mitigations if tests fail (in this order):** lower detent; shorter jar (`res_h` 90 reduces the empty distance by 20 mm); first-echo + median + outlier rejection in firmware; temperature compensation; larger `e_o`; an absorbent (foam) liner strip on the upper inner wall (not designed or tested here).
6. **Condensation / droplets on the transducers** and **foam/bubbles** from the falling stream cannot be assessed geometrically.
