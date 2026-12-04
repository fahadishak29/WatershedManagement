// ============================================================================
// Part 4 - HC-SR04 holder (transducers face DOWN) with detent hanger bar  (+ reference model of the module)
// GENERATED from tools/model.py via tools/build_all.py - edit params.scad to change dimensions.
// Export:  openscad -D 'PART="<name>"' -o <name>.stl <this file>
// ============================================================================
include <params.scad>
include <lib.scad>

// cup with 3 mm skirt (hood) below the PCB floor
module uh_cup_body() {
  translate([x_s - cup_ox / 2, -(cup_oy / 2), zf0 + cup_skirt]) cube([x_s + cup_ox / 2 - (x_s - cup_ox / 2), cup_oy / 2 - -(cup_oy / 2), zf0 + cup_top - (zf0 + cup_skirt)]);
}

// hanger bar (slides in the arm slot, 5 mm detent notches on its +X face)
module uh_bar() {
  translate([x_bar - bar_t / 2, -(bar_w / 2), zf0 + cup_skirt]) cube([x_bar + bar_t / 2 - (x_bar - bar_t / 2), bar_w / 2 - -(bar_w / 2), zf0 + bar_top - (zf0 + cup_skirt)]);
}

// HC-SR04 holder, transducers face DOWN, with detent hanger bar (print on its end)
module sensor_holder_local() {
  union() {
    difference() {
      uh_cup_body();
      translate([x_s - cup_ix / 2, -(cup_iy / 2), zf0 + us_xdcr_h]) cube([x_s + cup_ix / 2 - (x_s - cup_ix / 2), cup_iy / 2 - -(cup_iy / 2), zf0 + cup_top + 1 - (zf0 + us_xdcr_h)]);
      translate([x_s - cup_ix / 2, -(cup_iy / 2), zf0 + cup_skirt - 1]) cube([x_s + cup_ix / 2 - (x_s - cup_ix / 2), cup_iy / 2 - -(cup_iy / 2), zf0 + us_xdcr_h - cup_floor - (zf0 + cup_skirt - 1)]);
      translate([x_s + 1 * us_xdcr_pitch / 2, 0, zf0 + us_xdcr_h - cup_floor - 1])
        rotate([0, 0, -90])
          linear_extrude(height=cup_floor + 2) teardrop2d(r=us_xdcr_d / 2 + 0.5, fn=fn_lo, cap=1);
      translate([x_s + -1 * us_xdcr_pitch / 2, 0, zf0 + us_xdcr_h - cup_floor - 1])
        rotate([0, 0, -90])
          linear_extrude(height=cup_floor + 2) teardrop2d(r=us_xdcr_d / 2 + 0.5, fn=fn_lo, cap=1);
      translate([x_s + 11.5, cup_iy / 2 - 0.5, zf0 + us_xdcr_h + 1]) cube([x_s + 12.5 - (x_s + 11.5), cup_oy / 2 + 1 - (cup_iy / 2 - 0.5), zf0 + cup_top + 1 - (zf0 + us_xdcr_h + 1)]);
      translate([x_s + -12.5, cup_iy / 2 - 0.5, zf0 + us_xdcr_h + 1]) cube([x_s + -11.5 - (x_s + -12.5), cup_oy / 2 + 1 - (cup_iy / 2 - 0.5), zf0 + cup_top + 1 - (zf0 + us_xdcr_h + 1)]);
      translate([x_s + 18.5, cup_iy / 2 - 0.5, zf0 + us_xdcr_h + 1]) cube([x_s + 19.5 - (x_s + 18.5), cup_oy / 2 + 1 - (cup_iy / 2 - 0.5), zf0 + cup_top + 1 - (zf0 + us_xdcr_h + 1)]);
      translate([x_s + -19.5, cup_iy / 2 - 0.5, zf0 + us_xdcr_h + 1]) cube([x_s + -18.5 - (x_s + -19.5), cup_oy / 2 + 1 - (cup_iy / 2 - 0.5), zf0 + cup_top + 1 - (zf0 + us_xdcr_h + 1)]);
      translate([x_s - 6.5, -(cup_oy / 2) - 1, zf0 + us_xdcr_h + 2.5]) cube([x_s + 6.5 - (x_s - 6.5), -(cup_iy / 2) + 0.5 - (-(cup_oy / 2) - 1), zf0 + us_xdcr_h + 13.5 - (zf0 + us_xdcr_h + 2.5)]);
    }
    translate([x_s + 15.5 - 2.5, 0, 0])
      rotate([90, 0, 90])
        linear_extrude(height=x_s + 15.5 + 2.5 - (x_s + 15.5 - 2.5)) polygon(points=[[1 * cup_iy / 2 + 0.2, zf0 + us_xdcr_h + 1.9], [1 * cup_iy / 2 - 1 * lip_in, zf0 + us_xdcr_h + 1.9], [1 * cup_iy / 2 - 1 * lip_in, zf0 + us_xdcr_h + 1.9 + 0.6], [1 * cup_iy / 2, zf0 + us_xdcr_h + 1.9 + 3.1], [1 * cup_iy / 2 + 0.2, zf0 + us_xdcr_h + 1.9 + 3.1]]);
    translate([x_s + -15.5 - 2.5, 0, 0])
      rotate([90, 0, 90])
        linear_extrude(height=x_s + -15.5 + 2.5 - (x_s + -15.5 - 2.5)) polygon(points=[[1 * cup_iy / 2 + 0.2, zf0 + us_xdcr_h + 1.9], [1 * cup_iy / 2 - 1 * lip_in, zf0 + us_xdcr_h + 1.9], [1 * cup_iy / 2 - 1 * lip_in, zf0 + us_xdcr_h + 1.9 + 0.6], [1 * cup_iy / 2, zf0 + us_xdcr_h + 1.9 + 3.1], [1 * cup_iy / 2 + 0.2, zf0 + us_xdcr_h + 1.9 + 3.1]]);
    translate([x_s + 15.5 - 2.5, 0, 0])
      rotate([90, 0, 90])
        linear_extrude(height=x_s + 15.5 + 2.5 - (x_s + 15.5 - 2.5)) polygon(points=[[-1 * cup_iy / 2 + -0.2, zf0 + us_xdcr_h + 1.9], [-1 * cup_iy / 2 - -1 * lip_in, zf0 + us_xdcr_h + 1.9], [-1 * cup_iy / 2 - -1 * lip_in, zf0 + us_xdcr_h + 1.9 + 0.6], [-1 * cup_iy / 2, zf0 + us_xdcr_h + 1.9 + 3.1], [-1 * cup_iy / 2 + -0.2, zf0 + us_xdcr_h + 1.9 + 3.1]]);
    translate([x_s + -15.5 - 2.5, 0, 0])
      rotate([90, 0, 90])
        linear_extrude(height=x_s + -15.5 + 2.5 - (x_s + -15.5 - 2.5)) polygon(points=[[-1 * cup_iy / 2 + -0.2, zf0 + us_xdcr_h + 1.9], [-1 * cup_iy / 2 - -1 * lip_in, zf0 + us_xdcr_h + 1.9], [-1 * cup_iy / 2 - -1 * lip_in, zf0 + us_xdcr_h + 1.9 + 0.6], [-1 * cup_iy / 2, zf0 + us_xdcr_h + 1.9 + 3.1], [-1 * cup_iy / 2 + -0.2, zf0 + us_xdcr_h + 1.9 + 3.1]]);
    difference() {
      uh_bar();
      translate([0, 9, 0])
        rotate([90, 0, 0])
          linear_extrude(height=9 - -9) polygon(points=[[x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 0 - 2.8], [x_bar + bar_t / 2 - notch_d, zf0 + z_tooth - zf_min - detent * 0], [x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 0 + 2.8]]);
      translate([0, 9, 0])
        rotate([90, 0, 0])
          linear_extrude(height=9 - -9) polygon(points=[[x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 1 - 2.8], [x_bar + bar_t / 2 - notch_d, zf0 + z_tooth - zf_min - detent * 1], [x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 1 + 2.8]]);
      translate([0, 9, 0])
        rotate([90, 0, 0])
          linear_extrude(height=9 - -9) polygon(points=[[x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 2 - 2.8], [x_bar + bar_t / 2 - notch_d, zf0 + z_tooth - zf_min - detent * 2], [x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 2 + 2.8]]);
      translate([0, 9, 0])
        rotate([90, 0, 0])
          linear_extrude(height=9 - -9) polygon(points=[[x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 3 - 2.8], [x_bar + bar_t / 2 - notch_d, zf0 + z_tooth - zf_min - detent * 3], [x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 3 + 2.8]]);
      translate([0, 9, 0])
        rotate([90, 0, 0])
          linear_extrude(height=9 - -9) polygon(points=[[x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 4 - 2.8], [x_bar + bar_t / 2 - notch_d, zf0 + z_tooth - zf_min - detent * 4], [x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 4 + 2.8]]);
      translate([0, 9, 0])
        rotate([90, 0, 0])
          linear_extrude(height=9 - -9) polygon(points=[[x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 5 - 2.8], [x_bar + bar_t / 2 - notch_d, zf0 + z_tooth - zf_min - detent * 5], [x_bar + bar_t / 2 + 0.1, zf0 + z_tooth - zf_min - detent * 5 + 2.8]]);
    }
  }
}

// REFERENCE ONLY: HC-SR04 module (nominal outline) seated in the holder
module pcb_module_local() {
  union() {
    translate([x_s - us_pcb_l / 2, -(us_pcb_w / 2), zf0 + us_xdcr_h]) cube([x_s + us_pcb_l / 2 - (x_s - us_pcb_l / 2), us_pcb_w / 2 - -(us_pcb_w / 2), zf0 + us_xdcr_h + us_pcb_t - (zf0 + us_xdcr_h)]);
    translate([x_s + 1 * us_xdcr_pitch / 2, 0, zf0])
      cylinder(h=zf0 + us_xdcr_h + 0.3 - zf0, r=us_xdcr_d / 2, $fn=fn_lo);
    translate([x_s + -1 * us_xdcr_pitch / 2, 0, zf0])
      cylinder(h=zf0 + us_xdcr_h + 0.3 - zf0, r=us_xdcr_d / 2, $fn=fn_lo);
    translate([x_s - 5.1, -(us_pcb_w / 2) + 0.5, zf0 + us_xdcr_h + us_pcb_t - 0.3]) cube([x_s + 5.1 - (x_s - 5.1), -(us_pcb_w / 2) + 3 - (-(us_pcb_w / 2) + 0.5), zf0 + us_xdcr_h + us_pcb_t + 2.5 - (zf0 + us_xdcr_h + us_pcb_t - 0.3)]);
  }
}

// sensor_holder: assembly-frame module (placed)
module sensor_holder() { sensor_holder_local(); }
// sensor_holder: print-orientation module (see docs/PRINTING_PETG.md for supports)
module sensor_holder_print() { translate([zf0 + bar_top, 0, -(x_bar - bar_t / 2)]) rotate([0, -90, 0]) sensor_holder_local(); }

// pcb_module: assembly-frame module (placed)
module pcb_module() { pcb_module_local(); }

PART = "sensor_holder";   // one of: "sensor_holder"
if (is_undef(JD_ASSEMBLY)) {
  if (PART == "sensor_holder") sensor_holder_print();
}
