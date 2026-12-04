// ============================================================================
// REFERENCE ONLY - purchased plastic electronics box (minimum inside size), not printed
// GENERATED from tools/model.py via tools/build_all.py - edit params.scad to change dimensions.
// Export:  openscad -D 'PART="<name>"' -o <name>.stl <this file>
// ============================================================================
include <params.scad>
include <lib.scad>

// REFERENCE ONLY: purchased plastic electronics box (minimum inside size)
module purchased_box_local() {
  difference() {
    translate([-(pb_in_l / 2) - pb_wall, -(pb_in_w / 2) - pb_wall, 0]) cube([pb_in_l / 2 + pb_wall - (-(pb_in_l / 2) - pb_wall), pb_in_w / 2 + pb_wall - (-(pb_in_w / 2) - pb_wall), pb_in_h + 2 * pb_wall - 0]);
    translate([-(pb_in_l / 2), -(pb_in_w / 2), pb_wall]) cube([pb_in_l / 2 - -(pb_in_l / 2), pb_in_w / 2 - -(pb_in_w / 2), pb_in_h + 2 * pb_wall + 1 - pb_wall]);
  }
}

// purchased_box: assembly-frame module (placed)
module purchased_box() { translate([0, -(base_w / 2 + pb_in_w / 2 + 40), 0]) purchased_box_local(); }

// reference-only file: opening it directly just shows the model
if (is_undef(JD_ASSEMBLY)) { purchased_box(); }
