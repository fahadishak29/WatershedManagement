"""
model.py - JalDrishti Smart Rainfall Station : parameters + every part as a model tree.
Coordinates (assembly frame, mm):  X = towards the open front (reservoir slides out this way),
Y = across, Z = up, origin = centre of the base plate underside.
"""
import math
from jd_cad import *

p = Params(); A = p.add

# =====================================================================================
p.section("Printer, material, tolerances (PETG, 0.4 mm nozzle, 0.20 mm layers)")
bed_x = A('bed_x', 220, 'build volume X');  bed_y = A('bed_y', 220, 'build volume Y');  bed_z = A('bed_z', 250, 'build volume Z')
clr_slide = A('clr_slide', 0.25, 'per-side gap: sliding / removable fits')
clr_press = A('clr_press', 0.15, 'per-side gap: press-fit pockets (before crush ribs)')
crush     = A('crush', 0.10, 'crush-rib / bump interference per side')
wall      = A('wall', 2.4, 'standard structural wall (6 x 0.4 mm lines)')
fn_lo = A('fn_lo', 48, 'facets for small round features'); fn_hi = A('fn_hi', 96, 'facets for funnel / ring')

p.section("Rainfall sensing (formula: rain = Af/Ar * delta_h)")
funnel_d = A('funnel_d', 120, 'funnel collection diameter (inside of rim)')
res_od   = A('res_od', 105, 'reservoir (off-the-shelf clear jar) outer diameter')
res_wall = A('res_wall', 2.0, 'reservoir wall thickness')
res_id   = A('res_id', res_od - 2 * res_wall, 'reservoir internal diameter (used for Ar)')
res_h    = A('res_h', 110, 'reservoir height');  res_floor = A('res_floor', 3.0, 'reservoir inside-floor thickness')

p.section("Ultrasonic sensor HC-SR04 (module dimensions) and beam")
us_pcb_l = A('us_pcb_l', 45.0, 'PCB length (along Y)'); us_pcb_w = A('us_pcb_w', 20.0, 'PCB width (along X)'); us_pcb_t = A('us_pcb_t', 1.6)
us_xdcr_d = A('us_xdcr_d', 16.0, 'transducer diameter'); us_xdcr_pitch = A('us_xdcr_pitch', 26.0, 'transducer centre spacing')
us_xdcr_h = A('us_xdcr_h', 12.5, 'transducer face -> PCB underside')
us_beam_half = A('us_beam_half', 15, 'assumed beam half-angle (deg) for clearance checks')
us_min_range = A('us_min_range', 20, 'datasheet minimum range (mm); keep real distance above 50 mm')

p.section("Base")
base_l = A('base_l', 180, 'base length X'); base_w = A('base_w', 160, 'base width Y'); base_t = A('base_t', 9, 'base thickness'); base_r = A('base_r', 12, 'corner radius')
res_cx = A('res_cx', 18, 'reservoir axis X (base centre = 0)')
foot_r = A('foot_r', 10, 'radius of recess for self-adhesive rubber feet'); foot_x = A('foot_x', 68); foot_y = A('foot_y', 58)
tie_x = A('tie_x', 30, 'cable-tie / anchor slot X'); tie_y = A('tie_y', 72, 'cable-tie / anchor slot Y')

p.section("Vertical column & joints (tenon = push/snap-in foot, pocket = receiver)")
col_cx = A('col_cx', -68, 'column centre X'); col_t = A('col_t', 24, 'column thickness X'); col_w = A('col_w', 44, 'column width Y')
col_x0 = A('col_x0', col_cx - col_t / 2); col_x1 = A('col_x1', col_cx + col_t / 2)
ped_h = A('ped_h', 45, 'pedestal height above base plate')
gus_x = A('gus_x', 14, 'pedestal gusset reach'); gus_z = A('gus_z', 24, 'pedestal gusset height')
tenon_x = A('tenon_x', 14); tenon_y = A('tenon_y', 34); tenon_len = A('tenon_len', 36)
pocket_depth = A('pocket_depth', tenon_len + 1)
tongue_t = A('tongue_t', 2.4, 'snap cantilever thickness (>= 2.4 for PETG)'); tongue_w = A('tongue_w', 18); tongue_len = A('tongue_len', 26)
tongue_gap = A('tongue_gap', 2.0, 'void behind tongue (deflection space)'); slit = A('slit', 1.2)
hook_h = A('hook_h', 0.9, 'snap hook height'); hook_lead = A('hook_lead', 4.0, 'lead-in ramp length'); hook_flat = A('hook_flat', 2.0); hook_z0 = A('hook_z0', 4.0, 'hook start above tenon tip')
hook_total = A('hook_total', hook_lead + hook_flat + hook_h)
collar_h = A('collar_h', 8, 'crush-collar height'); collar_z0 = A('collar_z0', 28, 'collar start above tenon tip')
z_joint = A('z_joint', 140, 'height of lower/upper column joint')

p.section("Funnel, arm and station height")
station_h = A('station_h', 320, 'overall height base underside -> funnel rim (reference drawing)')
arm_t = A('arm_t', 32, 'arm thickness Z')
funnel_r = A('funnel_r', funnel_d / 2); bore_r = A('bore_r', 7, 'funnel outlet bore radius'); spout_r = A('spout_r', 10, 'spout outside radius')
neck_r = A('neck_r', 18, 'neck/seat radius (rests on arm)'); tw = A('tw', 2.4, 'funnel wall'); spout_len = A('spout_len', 35, 'tip -> arm-top seat')
z_c0 = A('z_c0', 43, 'inner cone start height (local)'); cone_h = A('cone_h', 66, 'inner cone rise'); lip_h = A('lip_h', 8, 'vertical rim lip')
cone_len = A('cone_len', psqrt((funnel_r - bore_r) * (funnel_r - bore_r) + cone_h * cone_h))
cone_nx = A('cone_nx', cone_h / cone_len); cone_nz = A('cone_nz', (funnel_r - bore_r) / cone_len)
cone_slope = A('cone_slope', cone_h / (funnel_r - bore_r))
cone_ox0 = A('cone_ox0', bore_r + tw * cone_nx); cone_oz0 = A('cone_oz0', z_c0 - tw * cone_nz)
z_neck_top = A('z_neck_top', cone_oz0 + (neck_r - cone_ox0) * cone_slope)
z_rim_out = A('z_rim_out', cone_oz0 + (funnel_r + tw - cone_ox0) * cone_slope)
funnel_h = A('funnel_h', z_c0 + cone_h + lip_h, 'funnel height tip -> rim')
arm_top = A('arm_top', station_h - (funnel_h - spout_len)); arm_b = A('arm_b', arm_top - arm_t)
z_f0 = A('z_f0', arm_top - spout_len, 'funnel tip height in assembly')
x_f = A('x_f', 60, 'funnel / drain axis X (offset from sensor axis on purpose)')
x_s = A('x_s', -4, 'ultrasonic sensor axis X (keeps beam away from the falling-water stream)')
rib_h = A('rib_h', clr_press + crush, 'crush-rib protrusion')

p.section("Drain tube (push-fits into funnel spout)")
drain_id = A('drain_id', 9.5); drain_ro = A('drain_ro', bore_r - clr_press, 'insert outer radius'); drain_fl_r = A('drain_fl_r', 9.0)
drain_below = A('drain_below', 55, 'length below spout tip'); drain_insert = A('drain_insert', 20)
drain_z0 = A('drain_z0', z_f0 - drain_below, 'drain tube tip height in assembly')

p.section("Sensor holder, hanger bar and detents")
cup_ix = A('cup_ix', us_pcb_w + 0.6); cup_iy = A('cup_iy', us_pcb_l + 0.6)
cup_ox = A('cup_ox', cup_ix + 2 * wall); cup_oy = A('cup_oy', cup_iy + 2 * wall)
cup_floor = A('cup_floor', 2.5); cup_skirt = A('cup_skirt', 3.0, 'skirt bottom is this far ABOVE the transducer face (keeps beam clear)')
cup_top = A('cup_top', 30, 'cup wall top above transducer face')
bar_w = A('bar_w', 22); bar_t = A('bar_t', 8); bar_top = A('bar_top', 100, 'bar top above transducer face')
zf_min = A('zf_min', 140, 'lowest sensor-face height'); detent = A('detent', 5, 'height step'); n_detent = A('n_detent', 7)
k_nom = A('k_nom', 2, 'nominal detent index'); zf0 = A('zf0', zf_min + detent * k_nom, 'nominal sensor-face height')
x_bar = A('x_bar', x_s + cup_ox / 2 + bar_t / 2, 'hanger bar centre X')
z_tooth = A('z_tooth', arm_top - 5, 'pawl tooth height in arm')
pawl_t = A('pawl_t', 3.2); pawl_w = A('pawl_w', 14); pawl_gap = A('pawl_gap', 2.0); pawl_base = A('pawl_base', 6); tooth_h = A('tooth_h', 1.0); notch_d = A('notch_d', 1.2)

p.section("Reservoir holder ring")
ring_ri = A('ring_ri', res_od / 2 + 0.5, 'ring inside radius'); ring_wall = A('ring_wall', 4.5); ring_h = A('ring_h', 14)
spig_ri = A('spig_ri', ring_ri + 1.0); spig_ro = A('spig_ro', ring_ri + 3.0); spig_h = A('spig_h', 5); groove_d = A('groove_d', 5.5)

p.section("Electronics enclosure (ESP32 DevKit V1 + 830-point breadboard)")
bb_l = A('bb_l', 165, 'breadboard length'); bb_w = A('bb_w', 55, 'breadboard width'); bb_h = A('bb_h', 9.5, 'breadboard height')
bb_mx = A('bb_mx', 10, 'free space at each end (USB plug + cable bend)'); bb_my = A('bb_my', 6, 'free space each side')
in_h = A('in_h', 46, 'inside height'); eb_wall = A('eb_wall', 3.2); eb_floor = A('eb_floor', 3.0)
in_l = A('in_l', bb_l + 2 * bb_mx); in_w = A('in_w', bb_w + 2 * bb_my)
eb_l = A('eb_l', in_l + 2 * eb_wall); eb_w = A('eb_w', in_w + 2 * eb_wall); eb_h = A('eb_h', eb_floor + in_h)
esp_l = A('esp_l', 52, 'ESP32 DevKit V1 length'); esp_w = A('esp_w', 28.5); esp_usb_z = A('esp_usb_z', eb_floor + bb_h + 9, 'USB connector centre height')
lid_t = A('lid_t', 3.0); lid_wall = A('lid_wall', 3.0); lid_skirt = A('lid_skirt', 14); lid_h = A('lid_h', lid_t + lid_skirt)

PRMS = p

def fh(v): return v / 2

# =====================================================================================
class Part:
    def __init__(s, name, tree, doc, place=(0, 0, 0), rot=(0, 0, 0), tr=(0, 0, 0), printable=True):
        s.name, s.tree, s.doc, s.place, s.rot, s.tr, s.printable = name, tree, doc, place, rot, tr, printable

PARTS = {}
def add_part(*a, **k): pt = Part(*a, **k); PARTS[pt.name] = pt; return pt

# ---------- shared snap tenon / pocket ----------------------------------------------
def tenon(prefix, zb):
    """Push/snap-in foot. zb = z of the tenon tip. Returns Node (union of tenon + hooks + collar - tongue voids)."""
    tx = fh(tenon_x); ty = fh(tenon_y)
    core = box(col_cx - tx, col_cx + tx, -ty, ty, zb, zb + tenon_len + 1)
    collar = box(col_cx - tx - rib_h, col_cx + tx + rib_h, -ty - rib_h, ty + rib_h, zb + collar_z0, zb + collar_z0 + collar_h)
    cuts = []
    for s in (1, -1):
        zc0, zc1 = zb - 1, zb + tongue_len
        cuts.append(box(col_cx + s * (tx - tongue_t - tongue_gap), col_cx + s * (tx - tongue_t), -(fh(tongue_w) + slit), fh(tongue_w) + slit, zc0, zc1))
        for sy in (1, -1):
            cuts.append(box(col_cx + s * (tx - tongue_t - 0.5), col_cx + s * (tx + 1), sy * fh(tongue_w), sy * (fh(tongue_w) + slit), zc0, zc1))
    body = Diff(Union(core, collar), *cuts)
    hooks = []
    for s in (1, -1):
        z0 = zb + hook_z0
        pts = [(col_cx + s * (tx - 0.2), z0), (col_cx + s * tx, z0), (col_cx + s * (tx + hook_h), z0 + hook_lead),
               (col_cx + s * (tx + hook_h), z0 + hook_lead + hook_flat), (col_cx + s * tx, z0 + hook_total), (col_cx + s * (tx - 0.2), z0 + hook_total)]
        hooks.append(prism_xz(pts, -(fh(tongue_w) - 1), fh(tongue_w) - 1))
    return Named(prefix + '_tenon', Union(body, *hooks), 'snap-in foot: 2 flexible tongues with ramped hooks + crush collar')

def pocket_cuts(ztop, zb):
    """Cuts for a receiving pocket whose top face is at ztop; zb = tenon tip height once seated."""
    tx = fh(tenon_x) + clr_press; ty = fh(tenon_y) + clr_press
    pk = box(col_cx - tx, col_cx + tx, -ty, ty, ztop - pocket_depth, ztop + 1)
    win = box(col_x0 - 1, col_x1 + 1, -(fh(tongue_w) + 1.5), fh(tongue_w) + 1.5, zb + hook_z0 - 0.5, zb + hook_z0 + hook_total + 0.3)
    return [pk, win]

# ---------- Part F : base --------------------------------------------------------------
def make_base():
    plate = RRect(base_l, base_w, base_r, base_t, fn_lo)
    zt = base_t + ped_h
    ped = box(col_x0, col_x1, -fh(col_w), fh(col_w), base_t - 0.5, zt)
    gus = []
    for (ya, yb) in ((12, 22), (-22, -12)):   # kept clear of the +/-10.5 mm snap-release windows
        gus.append(prism_xz([(col_x1 - 0.5, base_t - 0.5), (col_x1 + gus_x, base_t - 0.5), (col_x1 - 0.5, base_t + gus_z)], ya, yb))
        gus.append(prism_xz([(col_x0 + 0.5, base_t - 0.5), (col_x0 - 8, base_t - 0.5), (col_x0 + 0.5, base_t + 14)], ya, yb))
    body = Named('base_body', Union(plate, ped, *gus), 'plate + column pedestal + gussets')
    zb = zt - tenon_len
    cuts = pocket_cuts(zt, zb)
    sp_ro = spig_ro + clr_press; sp_ri = spig_ri - clr_press
    groove = Diff(cylz(res_cx, 0, base_t - groove_d, base_t + 1, sp_ro, fn_hi), cylz(res_cx, 0, base_t - groove_d - 1, base_t + 2, sp_ri, fn_hi))
    feet = [cylz(sx * foot_x, sy * foot_y, -1, 2, foot_r, fn_lo) for sx in (1, -1) for sy in (1, -1)]
    ties = [box(sx * tie_x - 10, sx * tie_x + 10, sy * tie_y - 2.5, sy * tie_y + 2.5, -1, base_t + 1) for sx in (1, -1) for sy in (1, -1)]
    cut = Named('base_cuts', Union(*cuts, groove, *feet, *ties), 'pedestal pocket + snap windows, ring groove, rubber-foot recesses, tie-down slots')
    return Diff(body, cut)

# ---------- Part B1 : lower column ------------------------------------------------------
def make_frame_lower():
    zt = base_t + ped_h
    body = box(col_x0, col_x1, -fh(col_w), fh(col_w), zt, z_joint)
    wins = [box(col_cx - 6, col_cx + 6, -fh(col_w) - 1, fh(col_w) + 1, z0, z1) for (z0, z1) in ((zt + 8, zt + 26), (zt + 30, zt + 48))]
    cuts = pocket_cuts(z_joint, z_joint - tenon_len)
    solid = Diff(Named('frl_body', body, 'lower column block'), *wins, *cuts)
    return Union(solid, tenon('frl', zt - tenon_len))

# ---------- Part B2 : upper column + arm ------------------------------------------------
def make_frame_upper():
    body = box(col_x0, col_x1, -fh(col_w), fh(col_w), z_joint, arm_top)
    arm = Union(box(col_x0, x_f, -fh(col_w), fh(col_w), arm_b, arm_top), cylz(x_f, 0, arm_b, arm_top, fh(col_w), fn_lo))
    gx = col_x1 - 0.5
    gus = [prism_xz([(gx, arm_b + 0.5), (gx, arm_b - 40), (gx + 40, arm_b + 0.5)], 14, fh(col_w)),
           prism_xz([(gx, arm_b + 0.5), (gx, arm_b - 40), (gx + 40, arm_b + 0.5)], -fh(col_w), -14)]
    main = Named('fru_body', Union(body, arm, *gus), 'column + arm with round funnel end + 2 gusset ribs (centre left open for the sensor cable)')
    wins = [box(col_cx - 6, col_cx + 6, -fh(col_w) - 1, fh(col_w) + 1, z0, z1) for (z0, z1) in ((z_joint + 8, z_joint + 28), (z_joint + 34, z_joint + 54))]
    funnel_hole = Translate([x_f, 0, arm_b - 1], Tear(spout_r + clr_press, arm_t + 2, fn_lo))
    xs1 = x_bar + bar_t / 2 + clr_slide
    slot = box(x_bar - bar_t / 2 - clr_slide, xs1, -fh(bar_w) - 0.25, fh(bar_w) + 0.25, arm_b - 1, arm_top + 1)
    zb0, zb1 = arm_b + pawl_base, arm_top + 1
    pawl = [box(xs1 + pawl_t, xs1 + pawl_t + pawl_gap, -(fh(pawl_w) + slit), fh(pawl_w) + slit, zb0, zb1)]
    for sy in (1, -1): pawl.append(box(xs1 - 0.5, xs1 + pawl_t + pawl_gap, sy * fh(pawl_w), sy * (fh(pawl_w) + slit), zb0, zb1))
    cuts = Named('fru_cuts', Union(*wins, funnel_hole, slot, *pawl), 'weight windows, funnel socket (teardrop), sensor-bar slot, detent-pawl relief')
    tooth = prism_xz([(xs1 + 0.3, z_tooth - 3), (xs1, z_tooth - 3), (xs1 - tooth_h, z_tooth - 0.8), (xs1 - tooth_h, z_tooth + 0.8), (xs1, z_tooth + 3), (xs1 + 0.3, z_tooth + 3)], -6, 6)
    return Union(Diff(main, cuts, *pocket_cuts_none()), tooth, tenon('fru', z_joint - tenon_len))

def pocket_cuts_none(): return []

# ---------- Part C : ultrasonic sensor holder (nominal position) --------------------------
def make_mount():
    xs = x_s; zf = zf0
    outer = box(xs - fh(cup_ox), xs + fh(cup_ox), -fh(cup_oy), fh(cup_oy), zf + cup_skirt, zf + cup_top)
    cav_up = box(xs - fh(cup_ix), xs + fh(cup_ix), -fh(cup_iy), fh(cup_iy), zf + us_xdcr_h, zf + cup_top + 1)
    cav_dn = box(xs - fh(cup_ix), xs + fh(cup_ix), -fh(cup_iy), fh(cup_iy), zf + cup_skirt - 1, zf + us_xdcr_h - cup_floor)
    holes = [Translate([xs, sy * fh(us_xdcr_pitch), zf + us_xdcr_h - cup_floor - 1], Tear(fh(us_xdcr_d) + 0.5, cup_floor + 2, fn_lo, 1.1)) for sy in (1, -1)]
    tz0, tz1 = zf + us_xdcr_h + 1.0, zf + cup_top + 1
    slits = [box(xs - fh(cup_ox) - 1, xs + fh(cup_ox) + 1, y0, y1, tz0, tz1) for (y0, y1) in ((12, 13), (21, 22), (-13, -12), (-22, -21))]
    notch = box(xs - fh(cup_ox) - 1, xs - fh(cup_ix) + 0.5, -6.5, 6.5, zf + us_xdcr_h + 2.5, zf + us_xdcr_h + 13.5)
    cup = Diff(Named('um_cup_body', outer, 'cup with 3 mm skirt (hood) below the PCB floor'), cav_up, cav_dn, *holes, *slits, notch)
    lips = []
    a = zf + us_xdcr_h + 1.9
    for s in (1, -1):
        xi = xs + s * fh(cup_ix)
        pts = [(xi + s * 0.2, a), (xi - s * 1.0, a), (xi - s * 1.0, a + 0.6), (xi, a + 3.1), (xi + s * 0.2, a + 3.1)]
        for sy in (1, -1): lips.append(prism_xz(pts, sy * 13.5 if sy > 0 else -20.5, 20.5 if sy > 0 else -13.5))
    xb1 = x_bar + bar_t / 2; xb_in = x_bar - bar_t / 2
    bar = Union(box(xb_in, xb1, -fh(bar_w), fh(bar_w), zf + cup_skirt, zf + bar_top),
                box(xs + fh(cup_ox) - 1.0, xb_in + 0.5, -fh(bar_w), fh(bar_w), zf + cup_skirt, zf + cup_top))   # root block stays inside the cup height
    notches = []
    for k in range(7):
        zn = zf_min + 0 + 0  # placeholder to keep expression readable below
        rel = (z_tooth - zf_min) - detent * k
        zc = zf + rel
        notches.append(prism_xz([(xb1 + 0.1, zc - 2.5), (xb1 - notch_d, zc), (xb1 + 0.1, zc + 2.5)], -9, 9))
    bar_n = Diff(Named('um_bar', bar, 'hanger bar (slides in the arm slot, detents every 5 mm)'), *notches)
    return Union(cup, *lips, bar_n)

# ---------- Part A : funnel (local origin on axis, tip z=0) + drain tube --------------------
def make_funnel():
    prof = [(bore_r, 0), (spout_r, 0), (spout_r, spout_len), (neck_r, spout_len), (neck_r, z_neck_top), (funnel_r + tw, z_rim_out),
            (funnel_r + tw, funnel_h), (funnel_r, funnel_h), (funnel_r, z_c0 + cone_h), (bore_r, z_c0)]
    body = Revolve(prof, fn_hi)
    ribs = [Rotate([0, 0, a], box(spout_r - 0.3, spout_r + rib_h, -0.75, 0.75, 6, spout_len - 6)) for a in (0, 120, 240)]
    return Union(Named('fn_body', body, 'funnel: spout, seat neck, 51 deg cone, rim lip (revolved)'), *ribs)

def make_drain():
    zf_ = drain_below; ro = drain_ro; rf = drain_fl_r
    prof = [(fh(drain_id), 0), (ro, 0), (ro, zf_ - (rf - ro)), (rf, zf_), (ro, zf_), (ro, zf_ + drain_insert), (fh(drain_id), zf_ + drain_insert)]
    ribs = [Rotate([0, 0, a], box(ro - 0.3, ro + rib_h, -0.75, 0.75, zf_ + 3, zf_ + drain_insert - 3)) for a in (0, 120, 240)]
    return Union(Revolve(prof, fn_lo), *ribs)

# ---------- Part E : reservoir ring (local origin on axis, ring bottom z=0) --------------------
def make_ring():
    ro = ring_ri + ring_wall
    prof = [(ring_ri, 0), (spig_ri, 0), (spig_ri, -spig_h), (spig_ro, -spig_h), (spig_ro, 0), (ro, 0), (ro, ring_h), (ring_ri, ring_h)]
    ribs = [Rotate([0, 0, a], box(ring_ri - 0.8, ring_ri + 0.5, -1.0, 1.0, 2, ring_h - 1)) for a in (0, 120, 240)]
    bumps = [Rotate([0, 0, a], box(spig_ro - 0.3, spig_ro + rib_h, -1.5, 1.5, -spig_h + 0.5, -0.5)) for a in (0, 90, 180, 270)]
    return Union(Revolve(prof, fn_hi), *ribs, *bumps)

def make_jar():
    return Diff(Cyl(res_od / 2, res_h, fn_hi), Translate([0, 0, res_floor], Cyl(res_id / 2, res_h, fn_hi)))

# ---------- Part G : electronics box + lid (local origin: centre of footprint, z=0 bottom) -----------------------
def make_ebox():
    shell = RRect(eb_l, eb_w, 4, eb_h, fn_lo)
    cavity = Translate([0, 0, eb_floor], RRect(in_l, in_w, 1.5, in_h + 1, fn_lo))
    ro_l, ro_w = bb_l + 1.0 + 4.0, bb_w + 1.0 + 4.0
    rim = Diff(box(-ro_l / 2, ro_l / 2, -ro_w / 2, ro_w / 2, eb_floor - 0.5, eb_floor + 3), box(-(bb_l + 1) / 2, (bb_l + 1) / 2, -(bb_w + 1) / 2, (bb_w + 1) / 2, eb_floor, eb_floor + 4))
    hz = eb_floor + 14
    cuts = []
    # USB window (left end) + cable glands (right end, teardrop holes) + zip-tie slots
    cuts.append(box(-eb_l / 2 - 1, -in_l / 2 + 1, -7, 7, esp_usb_z - 4.5, esp_usb_z + 4.5))
    for sy in (1, -1):
        cuts.append(Translate([eb_l / 2 - eb_wall - 1, sy * 14, hz], Rotate([0, 90, 0], Rotate([0, 0, 90], Tear(4.5, eb_wall + 2, fn_lo)))))
    for yy in (-26, 0, 26): cuts.append(box(eb_l / 2 - eb_wall - 1, eb_l / 2 + 1, yy - 2, yy + 2, hz - 1.2, hz + 1.2))
    for sx in (1, -1):
        for sy in (1, -1): cuts.append(box(sx * 89 - 2, sx * 89 + 2, sy * 20 - 7, sy * 20 + 7, -1, eb_floor + 1))
    # snap tongues: horizontal cantilevers cut into the long walls (flex in-plane = strong in FDM)
    zt0 = eb_h - 14
    for xc in (-45, 45):
        for z0, z1, x0, x1 in ((zt0 - 1.2, zt0, xc - 15, xc + 16.2), (zt0 + 10, zt0 + 11.2, xc - 15, xc + 16.2), (zt0 - 1.2, zt0 + 11.2, xc + 15, xc + 16.2)):
            cuts.append(box(x0, x1, -eb_w / 2 - 1, eb_w / 2 + 1, z0, z1))
    body = Diff(Named('eb_shell', shell, 'rounded shell'), cavity, *cuts)
    hoods = [prism_xz([(eb_l / 2 - 0.5, hz + 6), (eb_l / 2 + 8, hz + 14), (eb_l / 2 - 0.5, hz + 14)], -22, 22),
             prism_xz([(-eb_l / 2 + 0.5, esp_usb_z + 5.5), (-eb_l / 2 - 6, esp_usb_z + 12), (-eb_l / 2 + 0.5, esp_usb_z + 12)], -14, 14)]
    bumps = []
    for xc in (-45, 45):
        for s in (1, -1):
            yo = s * eb_w / 2; z0 = zt0 + 1.5
            pts = [(yo - s * 0.2, z0), (yo, z0), (yo + s * hook_h, z0 + hook_h), (yo + s * hook_h, z0 + hook_h + 2.0), (yo, z0 + hook_h + 2.0 + 3.0), (yo - s * 0.2, z0 + hook_h + 5.0)]
            bumps.append(prism_yz(pts, xc - 10, xc + 10))
    return Union(body, rim, *hoods, *bumps)

def make_lid():
    gap = clr_slide
    outer = RRect(eb_l + 2 * gap + 2 * lid_wall, eb_w + 2 * gap + 2 * lid_wall, 4 + lid_wall, lid_h, fn_lo)
    pocket = Translate([0, 0, -1], RRect(eb_l + 2 * gap, eb_w + 2 * gap, 4 + gap, lid_skirt + 1, fn_lo))
    zl0 = eb_h - lid_skirt                      # lid skirt bottom when seated
    zt0 = eb_h - 14; z0 = zt0 + 1.5
    rec = []
    for xc in (-45, 45):
        for s in (1, -1):
            yi = s * (eb_w / 2 + gap)
            rec.append(box(xc - 11, xc + 11, yi, yi + s * (hook_h + 0.5), z0 - 0.15 - zl0, z0 + hook_h + 5.4 - zl0))
    vent = []
    return Diff(outer, pocket, *rec, *vent)

# =====================================================================================
add_part('base', make_base(), 'Base plate with column pedestal, ring groove, feet recesses', printable=True)
add_part('frame_lower', make_frame_lower(), 'Lower column section (snap tenon below, pocket above)', rot=(90, 0, 0), tr=(0, 0, fh(col_w)))
add_part('frame_upper', make_frame_upper(), 'Upper column + horizontal arm (funnel socket, sensor slot, detent pawl)', rot=(90, 0, 0), tr=(0, 0, fh(col_w)))
add_part('sensor_mount', make_mount(), 'HC-SR04 holder (transducers face DOWN) with hanger bar', rot=(90, 0, 0), tr=(0, 0, fh(cup_oy)))
add_part('funnel', make_funnel(), 'Rainfall funnel, 120 mm', place=(x_f, 0, z_f0), rot=(180, 0, 0), tr=(0, 0, funnel_h))
add_part('drain_tube', make_drain(), 'Drain tube extension (push-fit into funnel spout)', place=(x_f, 0, drain_z0))
add_part('reservoir_ring', make_ring(), 'Reservoir retaining ring (press-fit into base groove)', place=(res_cx, 0, base_t), rot=(180, 0, 0), tr=(0, 0, ring_h))
add_part('electronics_box', make_ebox(), 'Electronics enclosure body', place=(0, -(base_w / 2 + eb_w / 2 + 30), 0))
add_part('electronics_lid', make_lid(), 'Electronics enclosure lid', place=(0, -(base_w / 2 + eb_w / 2 + 30), eb_h - lid_skirt), rot=(180, 0, 0), tr=(0, 0, lid_h))
add_part('reservoir_jar', make_jar(), 'REFERENCE ONLY (off-the-shelf clear jar, not printed)', place=(res_cx, 0, base_t), printable=False)
