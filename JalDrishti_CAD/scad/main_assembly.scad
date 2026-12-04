// ============================================================================
// main_assembly.scad - JalDrishti Smart Rainfall Station (v2) : complete assembly
// GENERATED from tools/model.py.  Render with F5/F6.
//   explode    : 0 = assembled, 1 = exploded view
//   sensor_k   : HC-SR04 height detent 0..n_detent-1  (face height = zf_min + detent*k)
//   show_jar / show_pcb / show_box : toggle reference jar, HC-SR04 outline, purchased electronics box
// ============================================================================
include <params.scad>
use <vertical_frame.scad>
use <funnel.scad>
use <ultrasonic_mount.scad>
use <reservoir_reference.scad>
use <electronics_box.scad>
JD_ASSEMBLY = true;
explode  = 0;
sensor_k = k_nom;
show_jar = true;
show_pcb = true;
show_box = true;
sensor_dz = detent * (sensor_k - k_nom);

color("WhiteSmoke") frame_base();
translate([0, 0, 60 * explode]) color("WhiteSmoke") frame_arm();
translate([0, 0, sensor_dz - 40 * explode]) color("RoyalBlue") sensor_holder();
if (show_pcb) translate([0, 0, sensor_dz - 40 * explode]) color("ForestGreen") pcb_module();
translate([0, 0, 120 * explode]) color("White") funnel();
if (show_jar) translate([110 * explode, 0, 45 * explode]) color("LightBlue", 0.35) reservoir_jar();
if (show_box) color("DimGray", 0.5) purchased_box();
