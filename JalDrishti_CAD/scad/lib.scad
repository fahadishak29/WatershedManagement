// lib.scad - 2D helper shapes shared by all parts (generated)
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
