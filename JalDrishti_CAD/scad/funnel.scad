// ============================================================================
// Part 3 - Rainfall funnel D120 with INTEGRATED drain tube
// GENERATED from tools/model.py via tools/build_all.py - edit params.scad to change dimensions.
// Export:  openscad -D 'PART="<name>"' -o <name>.stl <this file>
// ============================================================================
include <params.scad>
include <lib.scad>

// funnel + neck seat + spout + drain tube (one revolved body)
module fn_body() {
  rotate_extrude($fn=fn_hi) polygon(points=[[bore_r, 0], [tube_r, 0], [tube_r, z_step], [spout_r, z_step], [spout_r, spout_len], [neck_r, spout_len], [neck_r, z_neck_top], [funnel_r + tw, z_rim_out], [funnel_r + tw, funnel_h], [funnel_r, funnel_h], [funnel_r, z_c0 + cone_h], [bore_r, z_c0]]);
}

// Funnel D120 with INTEGRATED drain tube (print rim-down)
module funnel_local() {
  union() {
    fn_body();
    rotate([0, 0, 0])
      translate([spout_r - 0.3, -0.75, spout_len - arm_t + 3]) cube([spout_r + rib_h - (spout_r - 0.3), 0.75 - -0.75, spout_len - 3 - (spout_len - arm_t + 3)]);
    rotate([0, 0, 120])
      translate([spout_r - 0.3, -0.75, spout_len - arm_t + 3]) cube([spout_r + rib_h - (spout_r - 0.3), 0.75 - -0.75, spout_len - 3 - (spout_len - arm_t + 3)]);
    rotate([0, 0, 240])
      translate([spout_r - 0.3, -0.75, spout_len - arm_t + 3]) cube([spout_r + rib_h - (spout_r - 0.3), 0.75 - -0.75, spout_len - 3 - (spout_len - arm_t + 3)]);
  }
}

// funnel: assembly-frame module (placed)
module funnel() { translate([x_f, 0, tip_z]) funnel_local(); }
// funnel: print-orientation module (see docs/PRINTING_PETG.md for supports)
module funnel_print() { translate([0, 0, funnel_h]) rotate([180, 0, 0]) funnel_local(); }

PART = "funnel";   // one of: "funnel"
if (is_undef(JD_ASSEMBLY)) {
  if (PART == "funnel") funnel_print();
}
