// ============================================================================
// REFERENCE ONLY - off-the-shelf clear jar, not printed
// GENERATED from tools/model.py via tools/build_all.py - edit params.scad to change dimensions.
// Export:  openscad -D 'PART="<name>"' -o <name>.stl <this file>
// ============================================================================
include <params.scad>
include <lib.scad>

// REFERENCE ONLY: off-the-shelf clear jar
module reservoir_jar_local() {
  difference() {
    cylinder(h=res_h, r=res_od / 2, $fn=fn_hi);
    translate([0, 0, res_floor])
      cylinder(h=res_h, r=res_id / 2, $fn=fn_hi);
  }
}

// reservoir_jar: assembly-frame module (placed)
module reservoir_jar() { translate([res_cx, 0, base_t]) reservoir_jar_local(); }

// reference-only file: opening it directly just shows the model
if (is_undef(JD_ASSEMBLY)) { reservoir_jar(); }
