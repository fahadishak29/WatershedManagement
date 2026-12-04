// ============================================================================
// Part 1+2 - Main frame: frame_base (base + reservoir seat + lower column), frame_arm (column cap + arm); ALT: frame_onepiece
// GENERATED from tools/model.py via tools/build_all.py - edit params.scad to change dimensions.
// Export:  openscad -D 'PART="<name>"' -o <name>.stl <this file>
// ============================================================================
include <params.scad>
include <lib.scad>

// plate + column + gussets + INTEGRAL reservoir seat with 3 soft grip ribs
module fb_body() {
  union() {
    linear_extrude(height=base_t) rrect2d(l=base_l, w=base_w, r=base_r, fn=fn_lo);
    translate([col_x0, -(col_w / 2), base_t - ovl]) cube([col_x1 - col_x0, col_w / 2 - -(col_w / 2), z_joint - (base_t - ovl)]);
    translate([0, 22, 0])
      rotate([90, 0, 0])
        linear_extrude(height=22 - 12) polygon(points=[[col_x1 - ovl, base_t - ovl], [col_x1 + gus_x, base_t - ovl], [col_x1 - ovl, base_t + gus_z]]);
    translate([0, 22, 0])
      rotate([90, 0, 0])
        linear_extrude(height=22 - 12) polygon(points=[[col_x0 + ovl, base_t - ovl], [col_x0 - 8, base_t - ovl], [col_x0 + ovl, base_t + 14]]);
    translate([0, -12, 0])
      rotate([90, 0, 0])
        linear_extrude(height=-12 - -22) polygon(points=[[col_x1 - ovl, base_t - ovl], [col_x1 + gus_x, base_t - ovl], [col_x1 - ovl, base_t + gus_z]]);
    translate([0, -12, 0])
      rotate([90, 0, 0])
        linear_extrude(height=-12 - -22) polygon(points=[[col_x0 + ovl, base_t - ovl], [col_x0 - 8, base_t - ovl], [col_x0 + ovl, base_t + 14]]);
    difference() {
      translate([res_cx, 0, base_t - ovl])
        cylinder(h=base_t + ring_h - (base_t - ovl), r=ring_ri + ring_wall, $fn=fn_hi);
      translate([res_cx, 0, base_t - 2])
        cylinder(h=base_t + ring_h + 1 - (base_t - 2), r=ring_ri, $fn=fn_hi);
    }
    translate([res_cx, 0, 0])
      rotate([0, 0, 0])
        translate([ring_ri - ring_rib, -1, base_t - 0.3]) cube([ring_ri + 0.5 - (ring_ri - ring_rib), 1 - -1, base_t + ring_h - 1 - (base_t - 0.3)]);
    translate([res_cx, 0, 0])
      rotate([0, 0, 120])
        translate([ring_ri - ring_rib, -1, base_t - 0.3]) cube([ring_ri + 0.5 - (ring_ri - ring_rib), 1 - -1, base_t + ring_h - 1 - (base_t - 0.3)]);
    translate([res_cx, 0, 0])
      rotate([0, 0, 240])
        translate([ring_ri - ring_rib, -1, base_t - 0.3]) cube([ring_ri + 0.5 - (ring_ri - ring_rib), 1 - -1, base_t + ring_h - 1 - (base_t - 0.3)]);
  }
}

// seat chamfer, rubber-foot recesses, tie-down slots, column windows, joint pocket + snap windows
module fb_cuts() {
  union() {
    translate([res_cx, 0, base_t + ring_h - ring_cham])
      cylinder(h=base_t + ring_h + 0.5 - (base_t + ring_h - ring_cham), r1=ring_ri, r2=ring_ri + ring_cham + 0.5, $fn=fn_hi);
    translate([1 * foot_x, 1 * foot_y, -1])
      cylinder(h=2 - -1, r1=foot_r + 1, r2=foot_r - 2, $fn=fn_lo);
    translate([1 * foot_x, -1 * foot_y, -1])
      cylinder(h=2 - -1, r1=foot_r + 1, r2=foot_r - 2, $fn=fn_lo);
    translate([-1 * foot_x, 1 * foot_y, -1])
      cylinder(h=2 - -1, r1=foot_r + 1, r2=foot_r - 2, $fn=fn_lo);
    translate([-1 * foot_x, -1 * foot_y, -1])
      cylinder(h=2 - -1, r1=foot_r + 1, r2=foot_r - 2, $fn=fn_lo);
    translate([1 * tie_x - 10, 1 * tie_y - 2.5, -1]) cube([1 * tie_x + 10 - (1 * tie_x - 10), 1 * tie_y + 2.5 - (1 * tie_y - 2.5), base_t + 1 - -1]);
    translate([1 * tie_x - 10, -1 * tie_y - 2.5, -1]) cube([1 * tie_x + 10 - (1 * tie_x - 10), -1 * tie_y + 2.5 - (-1 * tie_y - 2.5), base_t + 1 - -1]);
    translate([-1 * tie_x - 10, 1 * tie_y - 2.5, -1]) cube([-1 * tie_x + 10 - (-1 * tie_x - 10), 1 * tie_y + 2.5 - (1 * tie_y - 2.5), base_t + 1 - -1]);
    translate([-1 * tie_x - 10, -1 * tie_y - 2.5, -1]) cube([-1 * tie_x + 10 - (-1 * tie_x - 10), -1 * tie_y + 2.5 - (-1 * tie_y - 2.5), base_t + 1 - -1]);
    translate([0, col_w / 2 + 1, 0])
      rotate([90, 0, 0])
        linear_extrude(height=col_w / 2 + 1 - (-(col_w / 2) - 1)) polygon(points=[[col_cx - 6, base_t + 20], [col_cx + 6, base_t + 20], [col_cx + 6, base_t + 42 - 6], [col_cx, base_t + 42], [col_cx - 6, base_t + 42 - 6]]);
    translate([0, col_w / 2 + 1, 0])
      rotate([90, 0, 0])
        linear_extrude(height=col_w / 2 + 1 - (-(col_w / 2) - 1)) polygon(points=[[col_cx - 6, base_t + 48], [col_cx + 6, base_t + 48], [col_cx + 6, base_t + 70 - 6], [col_cx, base_t + 70], [col_cx - 6, base_t + 70 - 6]]);
    translate([0, col_w / 2 + 1, 0])
      rotate([90, 0, 0])
        linear_extrude(height=col_w / 2 + 1 - (-(col_w / 2) - 1)) polygon(points=[[col_cx - 6, base_t + 76], [col_cx + 6, base_t + 76], [col_cx + 6, base_t + 98 - 6], [col_cx, base_t + 98], [col_cx - 6, base_t + 98 - 6]]);
    translate([col_cx - (tenon_x / 2 + clr_press), -(tenon_y / 2 + clr_press), z_joint - pocket_depth]) cube([col_cx + tenon_x / 2 + clr_press - (col_cx - (tenon_x / 2 + clr_press)), tenon_y / 2 + clr_press - -(tenon_y / 2 + clr_press), z_joint + 1 - (z_joint - pocket_depth)]);
    translate([col_x0 - 1, 0, 0])
      rotate([90, 0, 90])
        linear_extrude(height=col_x1 + 1 - (col_x0 - 1)) polygon(points=[[-(tongue_w / 2 + 1.5), z_joint - tenon_len + hook_z0 - 0.5], [tongue_w / 2 + 1.5, z_joint - tenon_len + hook_z0 - 0.5], [tongue_w / 2 + 1.5, z_joint - tenon_len + hook_z0 + hook_total + 0.3 - 5.5], [tongue_w / 2 + 1.5 - 5.5, z_joint - tenon_len + hook_z0 + hook_total + 0.3], [-(tongue_w / 2 + 1.5 - 5.5), z_joint - tenon_len + hook_z0 + hook_total + 0.3], [-(tongue_w / 2 + 1.5), z_joint - tenon_len + hook_z0 + hook_total + 0.3 - 5.5]]);
  }
}

// Base + INTEGRAL reservoir seat + lower column (print upright)
module frame_base_local() {
  difference() {
    fb_body();
    fb_cuts();
  }
}

// column cap + arm with rounded funnel end + full-width gusset
module fa_body() {
  union() {
    translate([col_x0, -(arm_w / 2), z_joint]) cube([col_x1 - col_x0, arm_w / 2 - -(arm_w / 2), arm_top - z_joint]);
    translate([0, 0, arm_b])
      linear_extrude(height=arm_top - arm_b) polygon(points=[[col_x0, -(arm_w / 2)], [x_f, -(arm_w / 2)], [x_f + arm_w / 2 * 0.25882, arm_w / 2 * -0.96593], [x_f + arm_w / 2 * 0.5, arm_w / 2 * -0.86603], [x_f + arm_w / 2 * 0.70711, arm_w / 2 * -0.70711], [x_f + arm_w / 2 * 0.86603, arm_w / 2 * -0.5], [x_f + arm_w / 2 * 0.96593, arm_w / 2 * -0.25882], [x_f + arm_w / 2 * 1, arm_w / 2 * 0], [x_f + arm_w / 2 * 0.96593, arm_w / 2 * 0.25882], [x_f + arm_w / 2 * 0.86603, arm_w / 2 * 0.5], [x_f + arm_w / 2 * 0.70711, arm_w / 2 * 0.70711], [x_f + arm_w / 2 * 0.5, arm_w / 2 * 0.86603], [x_f + arm_w / 2 * 0.25882, arm_w / 2 * 0.96593], [x_f, arm_w / 2], [col_x0, arm_w / 2]]);
    translate([0, arm_w / 2, 0])
      rotate([90, 0, 0])
        linear_extrude(height=arm_w / 2 - -(arm_w / 2)) polygon(points=[[col_x1 - ovl, arm_b + ovl], [col_x1 - ovl, arm_b - 34], [col_x1 - ovl + 34, arm_b + ovl]]);
  }
}

// weight windows, funnel/drain socket (teardrop), sensor-bar slot, detent-pawl relief
module fa_cuts() {
  union() {
    translate([col_cx - 6, -(arm_w / 2) - 1, z_joint + 8]) cube([col_cx + 6 - (col_cx - 6), arm_w / 2 + 1 - (-(arm_w / 2) - 1), z_joint + 28 - (z_joint + 8)]);
    translate([col_cx - 6, -(arm_w / 2) - 1, z_joint + 34]) cube([col_cx + 6 - (col_cx - 6), arm_w / 2 + 1 - (-(arm_w / 2) - 1), z_joint + 54 - (z_joint + 34)]);
    translate([x_f, 0, arm_b - 1])
      linear_extrude(height=arm_t + 2) teardrop2d(r=spout_r + clr_press, fn=fn_lo);
    translate([x_bar - bar_t / 2 - clr_slide, -(bar_w / 2) - 0.25, arm_b - 1]) cube([x_bar + bar_t / 2 + clr_slide - (x_bar - bar_t / 2 - clr_slide), bar_w / 2 + 0.25 - (-(bar_w / 2) - 0.25), arm_top + 1 - (arm_b - 1)]);
    translate([x_bar + bar_t / 2 + clr_slide + pawl_t, -(pawl_w / 2 + slit), arm_b + pawl_base]) cube([x_bar + bar_t / 2 + clr_slide + pawl_t + pawl_gap - (x_bar + bar_t / 2 + clr_slide + pawl_t), pawl_w / 2 + slit - -(pawl_w / 2 + slit), arm_top + 1 - (arm_b + pawl_base)]);
    translate([x_bar + bar_t / 2 + clr_slide - 0.5, 1 * pawl_w / 2, arm_b + pawl_base]) cube([x_bar + bar_t / 2 + clr_slide + pawl_t + pawl_gap + 0.5 - (x_bar + bar_t / 2 + clr_slide - 0.5), 1 * (pawl_w / 2 + slit) - 1 * pawl_w / 2, arm_top + 1 - (arm_b + pawl_base)]);
    translate([x_bar + bar_t / 2 + clr_slide - 0.5, -1 * (pawl_w / 2 + slit), arm_b + pawl_base]) cube([x_bar + bar_t / 2 + clr_slide + pawl_t + pawl_gap + 0.5 - (x_bar + bar_t / 2 + clr_slide - 0.5), -1 * pawl_w / 2 - -1 * (pawl_w / 2 + slit), arm_top + 1 - (arm_b + pawl_base)]);
  }
}

// snap-in foot: 2 flexible tongues with ramped hooks + crush collar
module fa_tenon() {
  union() {
    difference() {
      union() {
        translate([col_cx - tenon_x / 2, -(tenon_y / 2), z_joint - tenon_len]) cube([col_cx + tenon_x / 2 - (col_cx - tenon_x / 2), tenon_y / 2 - -(tenon_y / 2), z_joint - tenon_len + tenon_len + 1 - (z_joint - tenon_len)]);
        translate([col_cx - tenon_x / 2 - rib_h, -(tenon_y / 2), z_joint - tenon_len + collar_z0]) cube([col_cx + tenon_x / 2 + rib_h - (col_cx - tenon_x / 2 - rib_h), tenon_y / 2 + rib_h - -(tenon_y / 2), z_joint - tenon_len + collar_z0 + collar_h - (z_joint - tenon_len + collar_z0)]);
      }
      translate([col_cx + 1 * (tenon_x / 2 - tongue_t - tongue_gap), -(tongue_w / 2 + slit), z_joint - tenon_len - 1]) cube([col_cx + 1 * (tenon_x / 2 - tongue_t) - (col_cx + 1 * (tenon_x / 2 - tongue_t - tongue_gap)), tongue_w / 2 + slit - -(tongue_w / 2 + slit), z_joint - tenon_len + tongue_len - (z_joint - tenon_len - 1)]);
      translate([col_cx + 1 * (tenon_x / 2 - tongue_t - 0.5), 1 * tongue_w / 2, z_joint - tenon_len - 1]) cube([col_cx + 1 * (tenon_x / 2 + 1) - (col_cx + 1 * (tenon_x / 2 - tongue_t - 0.5)), 1 * (tongue_w / 2 + slit) - 1 * tongue_w / 2, z_joint - tenon_len + tongue_len - (z_joint - tenon_len - 1)]);
      translate([col_cx + 1 * (tenon_x / 2 - tongue_t - 0.5), -1 * (tongue_w / 2 + slit), z_joint - tenon_len - 1]) cube([col_cx + 1 * (tenon_x / 2 + 1) - (col_cx + 1 * (tenon_x / 2 - tongue_t - 0.5)), -1 * tongue_w / 2 - -1 * (tongue_w / 2 + slit), z_joint - tenon_len + tongue_len - (z_joint - tenon_len - 1)]);
      translate([col_cx + -1 * (tenon_x / 2 - tongue_t), -(tongue_w / 2 + slit), z_joint - tenon_len - 1]) cube([col_cx + -1 * (tenon_x / 2 - tongue_t - tongue_gap) - (col_cx + -1 * (tenon_x / 2 - tongue_t)), tongue_w / 2 + slit - -(tongue_w / 2 + slit), z_joint - tenon_len + tongue_len - (z_joint - tenon_len - 1)]);
      translate([col_cx + -1 * (tenon_x / 2 + 1), 1 * tongue_w / 2, z_joint - tenon_len - 1]) cube([col_cx + -1 * (tenon_x / 2 - tongue_t - 0.5) - (col_cx + -1 * (tenon_x / 2 + 1)), 1 * (tongue_w / 2 + slit) - 1 * tongue_w / 2, z_joint - tenon_len + tongue_len - (z_joint - tenon_len - 1)]);
      translate([col_cx + -1 * (tenon_x / 2 + 1), -1 * (tongue_w / 2 + slit), z_joint - tenon_len - 1]) cube([col_cx + -1 * (tenon_x / 2 - tongue_t - 0.5) - (col_cx + -1 * (tenon_x / 2 + 1)), -1 * tongue_w / 2 - -1 * (tongue_w / 2 + slit), z_joint - tenon_len + tongue_len - (z_joint - tenon_len - 1)]);
    }
    translate([0, tongue_w / 2 - 1, 0])
      rotate([90, 0, 0])
        linear_extrude(height=tongue_w / 2 - 1 - -(tongue_w / 2 - 1)) polygon(points=[[col_cx + 1 * (tenon_x / 2 - 0.2), z_joint - tenon_len + hook_z0], [col_cx + 1 * tenon_x / 2, z_joint - tenon_len + hook_z0], [col_cx + 1 * (tenon_x / 2 + hook_h), z_joint - tenon_len + hook_z0 + hook_lead], [col_cx + 1 * (tenon_x / 2 + hook_h), z_joint - tenon_len + hook_z0 + hook_lead + hook_flat], [col_cx + 1 * tenon_x / 2, z_joint - tenon_len + hook_z0 + hook_total], [col_cx + 1 * (tenon_x / 2 - 0.2), z_joint - tenon_len + hook_z0 + hook_total]]);
    translate([0, tongue_w / 2 - 1, 0])
      rotate([90, 0, 0])
        linear_extrude(height=tongue_w / 2 - 1 - -(tongue_w / 2 - 1)) polygon(points=[[col_cx + -1 * (tenon_x / 2 - 0.2), z_joint - tenon_len + hook_z0], [col_cx + -1 * tenon_x / 2, z_joint - tenon_len + hook_z0], [col_cx + -1 * (tenon_x / 2 + hook_h), z_joint - tenon_len + hook_z0 + hook_lead], [col_cx + -1 * (tenon_x / 2 + hook_h), z_joint - tenon_len + hook_z0 + hook_lead + hook_flat], [col_cx + -1 * tenon_x / 2, z_joint - tenon_len + hook_z0 + hook_total], [col_cx + -1 * (tenon_x / 2 - 0.2), z_joint - tenon_len + hook_z0 + hook_total]]);
  }
}

// Column cap + horizontal arm: funnel socket, sensor slot, detent pawl (print on its side)
module frame_arm_local() {
  union() {
    difference() {
      fa_body();
      fa_cuts();
    }
    translate([0, 6, 0])
      rotate([90, 0, 0])
        linear_extrude(height=6 - -6) polygon(points=[[x_bar + bar_t / 2 + clr_slide + 0.3, z_tooth - 3], [x_bar + bar_t / 2 + clr_slide, z_tooth - 3], [x_bar + bar_t / 2 + clr_slide - tooth_h, z_tooth - 0.8], [x_bar + bar_t / 2 + clr_slide - tooth_h, z_tooth + 0.8], [x_bar + bar_t / 2 + clr_slide, z_tooth + 3], [x_bar + bar_t / 2 + clr_slide + 0.3, z_tooth + 3]]);
    fa_tenon();
  }
}

// ALTERNATIVE: base + column + arm as ONE print (180x160x238, needs supports under the arm)
module frame_onepiece_local() {
  union() {
    difference() {
      fb_body();
      fb_cuts();
    }
    union() {
      difference() {
        fa_body();
        fa_cuts();
      }
      translate([0, 6, 0])
        rotate([90, 0, 0])
          linear_extrude(height=6 - -6) polygon(points=[[x_bar + bar_t / 2 + clr_slide + 0.3, z_tooth - 3], [x_bar + bar_t / 2 + clr_slide, z_tooth - 3], [x_bar + bar_t / 2 + clr_slide - tooth_h, z_tooth - 0.8], [x_bar + bar_t / 2 + clr_slide - tooth_h, z_tooth + 0.8], [x_bar + bar_t / 2 + clr_slide, z_tooth + 3], [x_bar + bar_t / 2 + clr_slide + 0.3, z_tooth + 3]]);
    }
  }
}

// frame_base: assembly-frame module (placed)
module frame_base() { frame_base_local(); }
// frame_base: print-orientation module (see docs/PRINTING_PETG.md for supports)
module frame_base_print() { frame_base_local(); }

// frame_arm: assembly-frame module (placed)
module frame_arm() { frame_arm_local(); }
// frame_arm: print-orientation module (see docs/PRINTING_PETG.md for supports)
module frame_arm_print() { translate([0, 0, arm_w / 2]) rotate([90, 0, 0]) frame_arm_local(); }

// frame_onepiece: assembly-frame module (placed)
module frame_onepiece() { frame_onepiece_local(); }
// frame_onepiece: print-orientation module (see docs/PRINTING_PETG.md for supports)
module frame_onepiece_print() { frame_onepiece_local(); }

PART = "frame_base";   // one of: "frame_base", "frame_arm", "frame_onepiece"
if (is_undef(JD_ASSEMBLY)) {
  if (PART == "frame_base") frame_base_print();
  if (PART == "frame_arm") frame_arm_print();
  if (PART == "frame_onepiece") frame_onepiece_print();
}
