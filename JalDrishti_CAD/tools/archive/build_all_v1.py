"""build_all.py - generate scad/*.scad, stl/*.stl from model.py and verify every STL by reading it back from disk."""
import os, sys, json, threading, time
sys.path.insert(0, os.path.dirname(__file__))
threading.stack_size(1024 * 1024 * 1024)
import numpy as np
from jd_cad import *
import model as M

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SCAD = os.path.join(ROOT, 'scad'); STL = os.path.join(ROOT, 'stl'); REF = os.path.join(STL, 'reference_not_for_printing')
for d in (SCAD, STL, REF): os.makedirs(d, exist_ok=True)

FILES = {
    'funnel.scad': ('Part A - Rainfall funnel (D120) + drain tube', ['funnel', 'drain_tube']),
    'vertical_frame.scad': ('Part B - Vertical support frame: lower column + upper column with horizontal arm', ['frame_lower', 'frame_upper']),
    'ultrasonic_mount.scad': ('Part C - HC-SR04 holder (transducers face DOWN) with detent hanger bar', ['sensor_mount']),
    'reservoir_holder.scad': ('Parts D/E - Reservoir retaining ring (+ reference model of the clear jar, not printed)', ['reservoir_ring', 'reservoir_jar']),
    'base.scad': ('Part F - Base with column pedestal, ring groove, foot recesses', ['base']),
    'electronics_box.scad': ('Part G - Electronics enclosure (ESP32 + 830-pt breadboard): body + lid', ['electronics_box', 'electronics_lid']),
}
PRINT_NAME = {'base': '01_base', 'frame_lower': '02_frame_lower', 'frame_upper': '03_frame_upper', 'sensor_mount': '04_sensor_mount',
              'funnel': '05_funnel', 'drain_tube': '06_drain_tube', 'reservoir_ring': '07_reservoir_ring',
              'electronics_box': '08_electronics_box', 'electronics_lid': '09_electronics_lid', 'reservoir_jar': 'ref_reservoir_jar'}

LIB = '''// lib.scad - 2D helper shapes shared by all parts (generated)
// teardrop hole profile: a circle with a 45-degree flat-topped apex pointing +Y, so a hole whose axis is
// horizontal during printing needs no support (print "up" is +Y of this 2D shape).
module teardrop2d(r, fn = 48, cap = 1.4142) {
  ty = min(r * cap, r * sqrt(2) - 0.5);
  w  = r * sqrt(2) - ty;
  hull() { circle(r = r, $fn = fn); translate([-w, ty - 0.2]) square([2 * w, 0.2]); }
}
// rounded rectangle centred on the origin (hull of four circles)
module rrect2d(l, w, r, fn = 48) {
  hull() for (sx = [-1, 1], sy = [-1, 1]) translate([sx * (l / 2 - r), sy * (w / 2 - r)]) circle(r = r, $fn = fn);
}
'''

def vec(v): return '[' + ', '.join(lit(x).e for x in v) + ']'
def is_zero(v): return all(abs(lit(x).v) < 1e-12 for x in v)

def part_scad(title, names):
    scad_reset()
    for n in names: Named(n + '_local', M.PARTS[n].tree, M.PARTS[n].doc).scad(0)
    out = [f"// ============================================================================",
           f"// {title}", f"// GENERATED from tools/model.py via tools/build_all.py - edit params.scad to change dimensions.",
           f"// Export:  openscad -D 'PART=\"<name>\"' -o <name>.stl <this file>", f"// ============================================================================",
           "include <params.scad>", "include <lib.scad>", ""]
    for name, text in scad_modules(): out.append(text)
    for n in names:
        pt = M.PARTS[n]
        out.append(f"// {n}: assembly-frame module (placed)")
        out.append(f"module {n}() {{ " + (f"{n}_local();" if is_zero(pt.place) else f"translate({vec(pt.place)}) {n}_local();") + " }")
        if pt.printable:
            body = f"{n}_local();"
            if not is_zero(pt.rot): body = f"rotate({vec(pt.rot)}) " + body
            if not is_zero(pt.tr): body = f"translate({vec(pt.tr)}) " + body
            out.append(f"// {n}: print-orientation module (flat on the bed, no supports needed)")
            out.append(f"module {n}_print() {{ {body} }}")
        out.append("")
    pr = [n for n in names if M.PARTS[n].printable]
    out.append(f'PART = "{pr[0]}";   // one of: ' + ", ".join(f'"{n}"' for n in pr))
    out.append("if (is_undef(JD_ASSEMBLY)) {")
    for n in pr: out.append(f'  if (PART == "{n}") {n}_print();')
    out.append("}")
    return "\n".join(out) + "\n"

MAIN = '''// ============================================================================
// main_assembly.scad - JalDrishti Smart Rainfall Station : complete assembly
// GENERATED from tools/model.py.  Render with F5/F6, or export a picture with --camera.
//   explode    : 0 = assembled, 1 = exploded view
//   sensor_k   : HC-SR04 height detent 0..n_detent-1  (face height = zf_min + detent*k)
//   show_jar / show_box : toggle reference clear jar / electronics enclosure
// ============================================================================
include <params.scad>
use <base.scad>
use <vertical_frame.scad>
use <ultrasonic_mount.scad>
use <funnel.scad>
use <reservoir_holder.scad>
use <electronics_box.scad>
JD_ASSEMBLY = true;
explode  = 0;
sensor_k = k_nom;
show_jar = true;
show_box = true;
sensor_dz = detent * (sensor_k - k_nom);

color("WhiteSmoke") base();
translate([0, 0, 25 * explode]) color("WhiteSmoke") frame_lower();
translate([0, 0, 70 * explode]) color("WhiteSmoke") frame_upper();
translate([0, 0, sensor_dz - 45 * explode]) color("RoyalBlue") sensor_mount();
translate([0, 0, 120 * explode]) color("White") funnel();
translate([0, 0, -30 * explode]) color("RoyalBlue") drain_tube();
translate([0, 0, 18 * explode]) color("RoyalBlue") reservoir_ring();
if (show_jar) translate([110 * explode, 0, 45 * explode]) color("LightBlue", 0.35) reservoir_jar();
if (show_box) { color("DimGray") electronics_box(); translate([0, 0, 40 * explode]) color("Gray") electronics_lid(); }
'''

EXPORT = '''#!/usr/bin/env bash
# export_all.sh - regenerate every STL from the OpenSCAD sources (requires OpenSCAD >= 2021.01)
set -e
cd "$(dirname "$0")/scad"
OUT=../stl_openscad; mkdir -p "$OUT"
for spec in "base:base.scad:01_base" "frame_lower:vertical_frame.scad:02_frame_lower" "frame_upper:vertical_frame.scad:03_frame_upper" \\
            "sensor_mount:ultrasonic_mount.scad:04_sensor_mount" "funnel:funnel.scad:05_funnel" "drain_tube:funnel.scad:06_drain_tube" \\
            "reservoir_ring:reservoir_holder.scad:07_reservoir_ring" "electronics_box:electronics_box.scad:08_electronics_box" \\
            "electronics_lid:electronics_box.scad:09_electronics_lid"; do
  IFS=: read -r part file out <<< "$spec"
  echo "Exporting $out ..."
  openscad -q -D "PART=\\"$part\\"" -o "$OUT/$out.stl" "$file"
done
echo "Done -> $OUT   (then run: python3 ../tools/verify_stl.py $OUT)"
'''

def run():
    t0 = time.time(); report = {}
    open(os.path.join(SCAD, 'params.scad'), 'w').write(M.PRMS.scad())
    open(os.path.join(SCAD, 'lib.scad'), 'w').write(LIB)
    for fn, (title, names) in FILES.items(): open(os.path.join(SCAD, fn), 'w').write(part_scad(title, names))
    open(os.path.join(SCAD, 'main_assembly.scad'), 'w').write(MAIN)
    open(os.path.join(ROOT, 'export_all.sh'), 'w').write(EXPORT); os.chmod(os.path.join(ROOT, 'export_all.sh'), 0o755)
    meshes = {}
    for n, pt in M.PARTS.items():
        V, T, info = to_mesh(pt.tree.polys()); meshes[n] = (V, T)
        R = rot_matrix(*(lit(x).v for x in pt.rot)); tr = np.array([lit(x).v for x in pt.tr])
        Vp = V @ R.T + tr; Vp = np.round(Vp, 4)
        path = os.path.join(STL if pt.printable else REF, PRINT_NAME[n] + '.stl'); write_stl(path, Vp, T, PRINT_NAME[n])
        V2, T2 = read_stl(path); i2 = mesh_info(V2, T2); bb = i2['bbox']
        ext = bb[1] - bb[0]; fits = bool(ext[0] <= M.bed_x.v and ext[1] <= M.bed_y.v and ext[2] <= M.bed_z.v)
        # overhang / bridge analysis in print orientation (faces pointing down, above the bed)
        a, b, c = V2[T2[:, 0]], V2[T2[:, 1]], V2[T2[:, 2]]; nn = np.cross(b - a, c - a); ar = np.linalg.norm(nn, axis=1) / 2
        nz = nn[:, 2] / np.maximum(np.linalg.norm(nn, axis=1), 1e-12); zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
        above = zc > bb[0][2] + 0.05
        over45 = float(ar[(nz < -0.7071) & above].sum()); bridge = float(ar[(nz < -0.98) & above].sum())
        report[n] = dict(file=os.path.relpath(path, ROOT), printable=pt.printable, tris=int(i2['tris']), watertight=bool(i2['watertight']), bad_edges=int(i2['bad_edges']),
                         degenerate=int(i2['degenerate']), volume_cm3=round(i2['volume'] / 1000, 2), extent=[round(float(x), 1) for x in ext], min_z=round(float(bb[0][2]), 3),
                         fits_bed=fits, overhang_gt45_mm2=round(over45, 1), horizontal_bridge_mm2=round(bridge, 1), kb=os.path.getsize(path) // 1024)
        print(f"{n:16s} wt={i2['watertight']} tris={i2['tris']:6d} vol={i2['volume']/1000:7.2f}cm3 ext={np.round(ext,1)} minz={bb[0][2]:.3f} fits={fits} ovh45={over45:.0f} bridge={bridge:.0f} {os.path.getsize(path)//1024}KB", flush=True)
    json.dump(report, open(os.path.join(ROOT, 'docs_stl_report.json'), 'w'), indent=1)
    print('total', round(time.time() - t0, 1), 's')

if __name__ == '__main__':
    th = threading.Thread(target=run); th.start(); th.join()
