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
6. Push the holder's **bar up from below** through the arm slot until a detent clicks. Nominal = detent 1 (face z = 137 mm, lowest). Each further click raises the sensor 5 mm (up to 162). The transducers must stay unobstructed and level.

## 4 · Reservoir
7. Slide the **jar** in from the front at least 11 mm above the base, centre it under the sensor, lower it into the seat (three soft ribs hold it). *To empty:* lift it 11 mm, slide forward, pour. Both the sensor and the drain stay in place.

## 5 · Electronics (purchased box, kept away from the jar)
8. Peel the breadboard's backing and stick it on the box floor; plug the ESP32 in with the USB end towards the end that has 18 mm free.
9. Drill/punch two gland holes (sensor cable, USB cable); fit the glands; tie the cables inside as strain relief. Close the lid on its gasket.

| HC-SR04 | ESP32 | Note |
|---|---|---|
| VCC | VIN (5 V) | |
| GND | GND | |
| TRIG | GPIO 5 | |
| ECHO | GPIO 18 **via divider** | ECHO → 1 kΩ → GPIO 18; GPIO 18 → 2 kΩ → GND (5 V → 3.3 V). Skip only with a 3.3 V module. |

## 6 · Install
10. Level surface; outdoors anchor the base with cable ties through the 4 slots – the station is light (574 g empty, estimate).
11. Calibrate (`CALIBRATION.md`) and run the bench protocol (`SENSOR_POSITIONING.md` §4) before trusting numbers.
