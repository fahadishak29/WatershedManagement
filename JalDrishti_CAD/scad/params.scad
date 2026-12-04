// ============================================================================
// params.scad  -  JalDrishti Smart Rainfall Station : ALL dimensions (mm)
// Edit the values on the right-hand side; every part file includes this file.
// Derived values (expressions) update automatically.
// ============================================================================


// ---- Printer, material, tolerances (PETG, 0.4 mm nozzle, 0.20 mm layers) ----
bed_x = 220;   // build volume X
bed_y = 220;   // build volume Y
bed_z = 250;   // build volume Z
clr_slide = 0.25;   // per-side gap: sliding / removable fits
clr_press = 0.15;   // per-side gap: press-fit pockets (before crush ribs)
crush = 0.1;   // crush-rib / bump interference per side
wall = 2.4;   // standard structural wall (6 x 0.4 mm lines)
ovl = 0.6;   // overlap used wherever two solids are joined (never coincident faces)
fn_lo = 48;   // facets for small round features
fn_hi = 96;   // facets for funnel / ring

// ---- Rainfall sensing:  Rainfall = (A_r / A_f) * delta_h   (A_r = reservoir area, A_f = funnel area) ----
funnel_d = 120;   // funnel collection diameter (inside of rim) -> A_f
res_od = 105;   // reservoir (off-the-shelf clear jar) outer diameter
res_wall = 2;   // reservoir wall thickness
res_id = res_od - 2 * res_wall;   // reservoir internal diameter -> A_r
res_h = 110;   // reservoir height
res_floor = 3;   // reservoir inside-floor thickness

// ---- Ultrasonic sensor HC-SR04 (module dimensions) and beam assumption -----
us_pcb_l = 45;   // PCB length (along X, the transducer line)
us_pcb_w = 20;   // PCB width (along Y)
us_pcb_t = 1.6;
us_xdcr_d = 16;   // transducer diameter
us_xdcr_pitch = 26;   // transducer centre spacing
us_xdcr_h = 12.5;   // transducer face -> PCB underside
us_beam_half = 15;   // assumed beam half-angle (deg) - an assumption, verify on the bench
us_min_range = 20;   // datasheet minimum range (mm); keep the real distance above 50 mm

// ---- Base, reservoir seat (integral ring) and column -----------------------
base_l = 180;   // base length X
base_w = 160;   // base width Y
base_t = 9;   // base thickness
base_r = 12;   // corner radius
res_cx = 18;   // reservoir AND sensor axis X (base centre = 0)
ring_ri = res_od / 2 + 0.5;   // seat inside radius (0.5 mm/side clearance to the jar)
ring_wall = 4.5;
ring_h = 10;   // seat height (anti-tip guide)
ring_rib = 0.8;   // soft grip rib protrusion (0.3 mm crush on the jar)
ring_cham = 1.5;   // lead-in chamfer
jar_lift = ring_h + 1;   // lift needed to take the jar out of the seat
foot_r = 10;   // radius of recess for self-adhesive rubber feet
foot_x = 68;
foot_y = 58;
tie_x = 30;   // cable-tie / anchor slot X
tie_y = 72;   // cable-tie / anchor slot Y
col_cx = -68;   // column centre X
col_t = 24;   // column thickness X
col_w = 44;   // column width Y
col_x0 = col_cx - col_t / 2;
col_x1 = col_cx + col_t / 2;
gus_x = 14;   // column gusset reach
gus_z = 24;   // column gusset height

// ---- Joint between frame_base and frame_arm (push/snap-in tenon in a pocket) ----
z_joint = 150;   // height of the base/arm joint
tenon_x = 14;
tenon_y = 36;
tenon_len = 36;
arm_w = tenon_y;   // width (Y) of the arm piece = tenon width, so it prints flat on one face with nothing hanging in the air
pocket_depth = tenon_len + 1;
tongue_t = 2.4;   // snap cantilever thickness (>= 2.4 for PETG)
tongue_w = 18;
tongue_len = 26;
tongue_gap = 2;   // void behind tongue (deflection space)
slit = 1.2;
hook_h = 0.9;   // snap hook height
hook_lead = 4;   // lead-in ramp length
hook_flat = 2;
hook_z0 = 4;   // hook start above tenon tip
hook_total = hook_lead + hook_flat + hook_h;
collar_h = 8;   // crush-collar height
collar_z0 = 28;   // collar start above tenon tip

// ---- Funnel with integrated drain tube, arm and station height -------------
station_h = 320;   // overall height base underside -> funnel rim (reference drawing)
arm_t = 30;   // arm thickness Z
funnel_r = funnel_d / 2;
bore_r = 4.75;   // outlet bore radius (D9.5)
spout_r = 10;   // spout radius inside the arm socket
tube_r = 7.2;   // drain tube outside radius below the arm
neck_r = 18;   // neck/seat radius (rests on arm)
tw = 2.4;   // funnel wall
neck_gap = 8;   // arm top -> start of inner cone
cone_h = 66;   // inner cone rise
lip_h = 8;   // vertical rim lip
tip_z = 140;   // height of the drain tip above the base underside
funnel_above_arm = neck_gap + cone_h + lip_h;
arm_top = station_h - funnel_above_arm;
arm_b = arm_top - arm_t;
spout_len = arm_top - tip_z;   // drain tip -> arm-top seat
z_c0 = spout_len + neck_gap;   // inner cone start (funnel local)
cone_len = sqrt((funnel_r - bore_r) * (funnel_r - bore_r) + cone_h * cone_h);
cone_nx = cone_h / cone_len;
cone_nz = (funnel_r - bore_r) / cone_len;
cone_slope = cone_h / (funnel_r - bore_r);
cone_ox0 = bore_r + tw * cone_nx;
cone_oz0 = z_c0 - tw * cone_nz;
z_neck_top = cone_oz0 + (neck_r - cone_ox0) * cone_slope;
z_rim_out = cone_oz0 + (funnel_r + tw - cone_ox0) * cone_slope;
funnel_h = z_c0 + cone_h + lip_h;   // funnel+drain height (print height, rim down)
z_step = spout_len - arm_t - 2;   // shoulder of the thick spout section
e_o = 40;   // drain axis offset from the jar/sensor axis, along the arm (+X)
x_f = res_cx + e_o;   // funnel / drain axis X
x_s = res_cx;   // ultrasonic sensor axis X (= jar axis)
rib_h = clr_press + crush;   // crush-rib protrusion

// ---- Sensor holder (transducers face DOWN), hanger bar and detents ---------
cup_ix = us_pcb_l + 0.6;   // inside length X
cup_iy = us_pcb_w + 0.6;   // inside width Y
cup_ox = cup_ix + 2 * wall;
cup_oy = cup_iy + 2 * wall;
cup_floor = 2.5;
cup_skirt = 3;   // skirt bottom is this far ABOVE the transducer face (keeps the beam clear)
cup_top = 30;   // cup wall top above transducer face
bar_w = 22;
bar_t = 8;
bar_embed = 0.6;   // bar overlaps the cup end wall by this much
bar_top = 105;   // bar top above transducer face
lift_clear = 7;   // clearance between the lifted jar rim and the lowest transducer face
zf_min = base_t + res_h + jar_lift + lift_clear;   // lowest sensor-face height
detent = 5;   // height step
n_detent = 6;
k_nom = 0;   // nominal detent index (0 = lowest = shortest acoustic path)
zf0 = zf_min + detent * k_nom;   // nominal sensor-face height
x_bar = x_s - cup_ox / 2 - bar_t / 2 + bar_embed;   // hanger bar centre X (behind the cup, towards the column)
z_tooth = arm_top - 5;   // pawl tooth height in the arm
pawl_t = 2.4;   // detent pawl thickness (min. 2.4 for PETG)
pawl_w = 14;
pawl_gap = 2;
pawl_base = 6;
tooth_h = 1;
notch_d = 1.4;
lip_in = 1;   // PCB retaining lip protrusion

// ---- Purchased electronics box (REFERENCE model only - not printed) --------
bb_l = 165;   // breadboard length
bb_w = 55;   // breadboard width
bb_h = 9.5;   // breadboard height
esp_l = 52;   // ESP32 DevKit V1 length
esp_w = 28.5;
esp_h = 13;   // ESP32 height above the breadboard (pins+board+modules)
pb_in_l = 200;   // recommended minimum box inside length
pb_in_w = 100;   // recommended minimum box inside width
pb_in_h = 60;   // recommended minimum box inside height
pb_wall = 3;
