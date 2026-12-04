#!/usr/bin/env bash
# export_all.sh - compile every .scad file, export every STL with OpenSCAD and verify them (needs OpenSCAD >= 2021.01 and python3 + numpy)
set -e
cd "$(dirname "$0")/scad"
OUT=../stl_openscad; mkdir -p "$OUT/alternative"
echo "== 1. compile check (every .scad file) =="
for f in main_assembly.scad funnel.scad vertical_frame.scad ultrasonic_mount.scad electronics_box.scad reservoir_reference.scad; do
  echo "  compiling $f"; openscad -q -o /tmp/_jd_check.stl "$f" || { echo "COMPILE FAILED: $f"; exit 1; }
done
echo "== 2. export STLs =="
for spec in "frame_base:vertical_frame.scad:01_frame_base" "frame_arm:vertical_frame.scad:02_frame_arm" "funnel:funnel.scad:03_funnel" \
            "sensor_holder:ultrasonic_mount.scad:04_sensor_holder" "frame_onepiece:vertical_frame.scad:alternative/ALT_frame_onepiece_SUPPORTS_REQUIRED"; do
  IFS=: read -r part file out <<< "$spec"
  echo "  exporting $out"
  openscad -q -D "PART=\"$part\"" -o "$OUT/$out.stl" "$file"
done
echo "== 3. verify (watertight / manifold, build volume) =="
python3 ../tools/verify_stl.py "$OUT"
python3 ../tools/verify_stl.py "$OUT/alternative"
echo "Done -> $OUT"
