"""
model.py (v2) - JalDrishti Smart Rainfall Station : parameters + every part as a model tree.
Coordinates (assembly frame, mm): X = towards the open front (the reservoir slides out this way), Y = across, Z = up,
origin = centre of the base plate underside.

PRINTED PARTS (4):   frame_base  (base + reservoir seat + lower column)      -> print upright
                     frame_arm   (column cap + horizontal arm)               -> print on its side
                     funnel      (funnel + integrated drain tube)            -> print rim-down
                     sensor_holder (HC-SR04 holder + detent hanger bar)      -> print on its end
ALTERNATIVE:         frame_onepiece (frame_base + frame_arm fused; needs supports under the arm)
REFERENCE ONLY:      reservoir_jar, pcb_module, purchased_box (not printed)

Design rule used everywhere (found by the exact-arithmetic audit, tools/exact_audit.py): faces that should "meet" are
made to OVERLAP by >= 0.5 mm; no two solids share a designed-coincident plane.
"""
import math
from jd_cad import *

p = Params(); A = p.add

# =====================================================================================
p.section("Printer, material, tolerances (PETG, 0.4 mm nozzle, 0.20 mm layers)")
bed_x = A('bed_x', 220, 'build volume X'); bed_y = A('bed_y', 220, 'build volume Y'); bed_z = A('bed_z', 250, 'build volume Z')
clr_slide = A('clr_slide', 0.25, 'per-side gap: sliding / removable fits')
clr_press = A('clr_press', 0.15, 'per-side gap: press-fit pockets (before crush ribs)')
crush = A('crush', 0.10, 'crush-rib / bump interference per side')
wall = A('wall', 2.4, 'standard structural wall (6 x 0.4 mm lines)')
ovl = A('ovl', 0.6, 'overlap used wherever two solids are joined (never coincident faces)')
fn_lo = A('fn_lo', 48, 'facets for small round features'); fn_hi = A('fn_hi', 96, 'facets for funnel / ring')

p.section("Rainfall sensing:  Rainfall = (A_r / A_f) * delta_h   (A_r = reservoir area, A_f = funnel area)")
funnel_d = A('funnel_d', 120, 'funnel collection diameter (inside of rim) -> A_f')
res_od = A('res_od', 105, 'reservoir (off-the-shelf clear jar) outer diameter')
res_wall = A('res_wall', 2.0, 'reservoir wall thickness')
res_id = A('res_id', res_od - 2 * res_wall, 'reservoir internal diameter -> A_r')
res_h = A('res_h', 110, 'reservoir height'); res_floor = A('res_floor', 3.0, 'reservoir inside-floor thickness')

p.section("Ultrasonic sensor HC-SR04 (module dimensions) and beam assumption")
us_pcb_l = A('us_pcb_l', 45.0, 'PCB length (along X, the transducer line)'); us_pcb_w = A('us_pcb_w', 20.0, 'PCB width (along Y)'); us_pcb_t = A('us_pcb_t', 1.6)
us_xdcr_d = A('us_xdcr_d', 16.0, 'transducer diameter'); us_xdcr_pitch = A('us_xdcr_pitch', 26.0, 'transducer centre spacing')
us_xdcr_h = A('us_xdcr_h', 12.5, 'transducer face -> PCB underside')
us_beam_half = A('us_beam_half', 15, 'assumed beam half-angle (deg) - an assumption, verify on the bench')
us_min_range = A('us_min_range', 20, 'datasheet minimum range (mm); keep the real distance above 50 mm')

p.section("Base, reservoir seat (integral ring) and column")
base_l = A('base_l', 180, 'base length X'); base_w = A('base_w', 160, 'base width Y'); base_t = A('base_t', 9, 'base thickness'); base_r = A('base_r', 12, 'corner radius')
res_cx = A('res_cx', 18, 'reservoir AND sensor axis X (base centre = 0)')
ring_ri = A('ring_ri', res_od / 2 + 0.5, 'seat inside radius (0.5 mm/side clearance to the jar)'); ring_wall = A('ring_wall', 4.5); ring_h = A('ring_h', 10, 'seat height (anti-tip guide)')
ring_rib = A('ring_rib', 0.8, 'soft grip rib protrusion (0.3 mm crush on the jar)'); ring_cham = A('ring_cham', 1.5, 'lead-in chamfer')
jar_lift = A('jar_lift', ring_h + 1.0, 'lift needed to take the jar out of the seat')
foot_r = A('foot_r', 10, 'radius of recess for self-adhesive rubber feet'); foot_x = A('foot_x', 68); foot_y = A('foot_y', 58)
tie_x = A('tie_x', 30, 'cable-tie / anchor slot X'); tie_y = A('tie_y', 72, 'cable-tie / anchor slot Y')
col_cx = A('col_cx', -68, 'column centre X'); col_t = A('col_t', 24, 'column thickness X'); col_w = A('col_w', 44, 'column width Y')
col_x0 = A('col_x0', col_cx - col_t / 2); col_x1 = A('col_x1', col_cx + col_t / 2)
gus_x = A('gus_x', 14, 'column gusset reach'); gus_z = A('gus_z', 24, 'column gusset height')

p.section("Joint between frame_base and frame_arm (push/snap-in tenon in a pocket)")
z_joint = A('z_joint', 150, 'height of the base/arm joint')
tenon_x = A('tenon_x', 14); tenon_y = A('tenon_y', 36); tenon_len = A('tenon_len', 36)
arm_w = A('arm_w', tenon_y, 'width (Y) of the arm piece = tenon width, so it prints flat on one face with nothing hanging in the air')
pocket_depth = A('pocket_depth', tenon_len + 1)
tongue_t = A('tongue_t', 2.4, 'snap cantilever thickness (>= 2.4 for PETG)'); tongue_w = A('tongue_w', 18); tongue_len = A('tongue_len', 26)
tongue_gap = A('tongue_gap', 2.0, 'void behind tongue (deflection space)'); slit = A('slit', 1.2)
hook_h = A('hook_h', 0.9, 'snap hook height'); hook_lead = A('hook_lead', 4.0, 'lead-in ramp length'); hook_flat = A('hook_flat', 2.0); hook_z0 = A('hook_z0', 4.0, 'hook start above tenon tip')
hook_total = A('hook_total', hook_lead + hook_flat + hook_h)
collar_h = A('collar_h', 8, 'crush-collar height'); collar_z0 = A('collar_z0', 28, 'collar start above tenon tip')

p.section("Funnel with integrated drain tube, arm and station height")
station_h = A('station_h', 320, 'overall height base underside -> funnel rim (reference drawing)')
arm_t = A('arm_t', 30, 'arm thickness Z')
funnel_r = A('funnel_r', funnel_d / 2); bore_r = A('bore_r', 4.75, 'outlet bore radius (D9.5)')
spout_r = A('spout_r', 10, 'spout radius inside the arm socket'); tube_r = A('tube_r', 7.2, 'drain tube outside radius below the arm')
neck_r = A('neck_r', 18, 'neck/seat radius (rests on arm)'); tw = A('tw', 2.4, 'funnel wall'); neck_gap = A('neck_gap', 8, 'arm top -> start of inner cone')
cone_h = A('cone_h', 66, 'inner cone rise'); lip_h = A('lip_h', 8, 'vertical rim lip')
tip_z = A('tip_z', 140, 'height of the drain tip above the base underside')
funnel_above_arm = A('funnel_above_arm', neck_gap + cone_h + lip_h)
arm_top = A('arm_top', station_h - funnel_above_arm); arm_b = A('arm_b', arm_top - arm_t)
spout_len = A('spout_len', arm_top - tip_z, 'drain tip -> arm-top seat'); z_c0 = A('z_c0', spout_len + neck_gap, 'inner cone start (funnel local)')
cone_len = A('cone_len', psqrt((funnel_r - bore_r) * (funnel_r - bore_r) + cone_h * cone_h))
cone_nx = A('cone_nx', cone_h / cone_len); cone_nz = A('cone_nz', (funnel_r - bore_r) / cone_len); cone_slope = A('cone_slope', cone_h / (funnel_r - bore_r))
cone_ox0 = A('cone_ox0', bore_r + tw * cone_nx); cone_oz0 = A('cone_oz0', z_c0 - tw * cone_nz)
z_neck_top = A('z_neck_top', cone_oz0 + (neck_r - cone_ox0) * cone_slope)
z_rim_out = A('z_rim_out', cone_oz0 + (funnel_r + tw - cone_ox0) * cone_slope)
funnel_h = A('funnel_h', z_c0 + cone_h + lip_h, 'funnel+drain height (print height, rim down)')
z_step = A('z_step', spout_len - arm_t - 2, 'shoulder of the thick spout section')
e_o = A('e_o', 40, 'drain axis offset from the jar/sensor axis, along the arm (+X)')
x_f = A('x_f', res_cx + e_o, 'funnel / drain axis X'); x_s = A('x_s', res_cx, 'ultrasonic sensor axis X (= jar axis)')
rib_h = A('rib_h', clr_press + crush, 'crush-rib protrusion')

p.section("Sensor holder (transducers face DOWN), hanger bar and detents")
cup_ix = A('cup_ix', us_pcb_l + 0.6, 'inside length X'); cup_iy = A('cup_iy', us_pcb_w + 0.6, 'inside width Y')
cup_ox = A('cup_ox', cup_ix + 2 * wall); cup_oy = A('cup_oy', cup_iy + 2 * wall)
cup_floor = A('cup_floor', 2.5); cup_skirt = A('cup_skirt', 3.0, 'skirt bottom is this far ABOVE the transducer face (keeps the beam clear)')
cup_top = A('cup_top', 30, 'cup wall top above transducer face')
bar_w = A('bar_w', 22); bar_t = A('bar_t', 8); bar_embed = A('bar_embed', 0.6, 'bar overlaps the cup end wall by this much'); bar_top = A('bar_top', 105, 'bar top above transducer face')
lift_clear = A('lift_clear', 7, 'clearance between the lifted jar rim and the lowest transducer face')
zf_min = A('zf_min', base_t + res_h + jar_lift + lift_clear, 'lowest sensor-face height'); detent = A('detent', 5, 'height step'); n_detent = A('n_detent', 6)
k_nom = A('k_nom', 0, 'nominal detent index (0 = lowest = shortest acoustic path)'); zf0 = A('zf0', zf_min + detent * k_nom, 'nominal sensor-face height')
x_bar = A('x_bar', x_s - cup_ox / 2 - bar_t / 2 + bar_embed, 'hanger bar centre X (behind the cup, towards the column)')
z_tooth = A('z_tooth', arm_top - 5, 'pawl tooth height in the arm')
pawl_t = A('pawl_t', 2.4, 'detent pawl thickness (min. 2.4 for PETG)'); pawl_w = A('pawl_w', 14); pawl_gap = A('pawl_gap', 2.0); pawl_base = A('pawl_base', 6); tooth_h = A('tooth_h', 1.0); notch_d = A('notch_d', 1.4)
lip_in = A('lip_in', 1.0, 'PCB retaining lip protrusion')

p.section("Purchased electronics box (REFERENCE model only - not printed)")
bb_l = A('bb_l', 165, 'breadboard length'); bb_w = A('bb_w', 55, 'breadboard width'); bb_h = A('bb_h', 9.5, 'breadboard height')
esp_l = A('esp_l', 52, 'ESP32 DevKit V1 length'); esp_w = A('esp_w', 28.5); esp_h = A('esp_h', 13, 'ESP32 height above the breadboard (pins+board+modules)')
pb_in_l = A('pb_in_l', 200, 'recommended minimum box inside length'); pb_in_w = A('pb_in_w', 100, 'recommended minimum box inside width'); pb_in_h = A('pb_in_h', 60, 'recommended minimum box inside height')
pb_wall = A('pb_wall', 3.0)

PRMS = p
def fh(v): return v / 2

# =====================================================================================
class Part:
    def __init__(s, name, tree, doc, place=(0, 0, 0), rot=(0, 0, 0), tr=(0, 0, 0), kind='print'):
        s.name, s.tree, s.doc, s.place, s.rot, s.tr, s.kind = name, tree, doc, place, rot, tr, kind
    @property
    def printable(s): return s.kind in ('print', 'alt')

PARTS = {}
def add_part(*a, **k): pt = Part(*a, **k); PARTS[pt.name] = pt; return pt

# ---------- shared snap tenon / pocket ----------------------------------------------
def tenon(prefix, zb):
    """Push/snap-in foot, tip at z = zb (two flexible tongues with ramped hooks + crush collar)."""
    tx = fh(tenon_x); ty = fh(tenon_y)
    core = box(col_cx - tx, col_cx + tx, -ty, ty, zb, zb + tenon_len + 1)
    collar = box(col_cx - tx - rib_h, col_cx + tx + rib_h, -ty, ty + rib_h, zb + collar_z0, zb + collar_z0 + collar_h)   # +Y side only: bed face stays flat, one-sided preload centres the tenon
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
    """Receiving pocket in a column top (top face at ztop); zb = tenon tip height once seated.  Snap windows have a 45-degree
    chamfered roof (no bridging when the frame prints upright)."""
    tx = fh(tenon_x) + clr_press; ty = fh(tenon_y) + clr_press
    pk = box(col_cx - tx, col_cx + tx, -ty, ty, ztop - pocket_depth, ztop + 1)
    z0 = zb + hook_z0 - 0.5; z1 = zb + hook_z0 + hook_total + 0.3; hw = fh(tongue_w) + 1.5
    win = prism_yz([(-hw, z0), (hw, z0), (hw, z1 - 5.5), (hw - 5.5, z1), (-(hw - 5.5), z1), (-hw, z1 - 5.5)], col_x0 - 1, col_x1 + 1)
    return [pk, win]

def gable_window_xz(cx, z0, z1, half=6.0):
    return prism_xz([(cx - half, z0), (cx + half, z0), (cx + half, z1 - half), (cx, z1), (cx - half, z1 - half)], -fh(col_w) - 1, fh(col_w) + 1)

# ---------- Part 1 : frame_base = base + reservoir seat + lower column -------------------
def make_frame_base(joint=True):
    plate = RRect(base_l, base_w, base_r, base_t, fn_lo)
    col = box(col_x0, col_x1, -fh(col_w), fh(col_w), base_t - ovl, z_joint)
    gus = []
    for (ya, yb) in ((12, 22), (-22, -12)):   # clear of the +/-10.5 mm snap-release windows
        gus.append(prism_xz([(col_x1 - ovl, base_t - ovl), (col_x1 + gus_x, base_t - ovl), (col_x1 - ovl, base_t + gus_z)], ya, yb))
        gus.append(prism_xz([(col_x0 + ovl, base_t - ovl), (col_x0 - 8, base_t - ovl), (col_x0 + ovl, base_t + 14)], ya, yb))
    seat = Diff(cylz(res_cx, 0, base_t - ovl, base_t + ring_h, ring_ri + ring_wall, fn_hi), cylz(res_cx, 0, base_t - 2, base_t + ring_h + 1, ring_ri, fn_hi))
    ribs = [Translate([res_cx, 0, 0], Rotate([0, 0, a], box(ring_ri - ring_rib, ring_ri + 0.5, -1.0, 1.0, base_t - 0.3, base_t + ring_h - 1.0))) for a in (0, 120, 240)]
    body = Named('fb_body', Union(plate, col, *gus, seat, *ribs), 'plate + column + gussets + INTEGRAL reservoir seat with 3 soft grip ribs')
    cuts = []
    cuts.append(cylz(res_cx, 0, base_t + ring_h - ring_cham, base_t + ring_h + 0.5, ring_ri, fn_hi, ring_ri + ring_cham + 0.5))   # lead-in chamfer
    cuts += [cylz(sx * foot_x, sy * foot_y, -1, 2, foot_r + 1, fn_lo, foot_r - 2) for sx in (1, -1) for sy in (1, -1)]               # 45-degree foot recesses
    cuts += [box(sx * tie_x - 10, sx * tie_x + 10, sy * tie_y - 2.5, sy * tie_y + 2.5, -1, base_t + 1) for sx in (1, -1) for sy in (1, -1)]
    cuts += [gable_window_xz(col_cx, z0, z1) for (z0, z1) in ((base_t + 20, base_t + 42), (base_t + 48, base_t + 70), (base_t + 76, base_t + 98))]   # top apex 4 mm below the pocket floor
    if joint: cuts += pocket_cuts(z_joint, z_joint - tenon_len)
    return Diff(body, Named('fb_cuts', Union(*cuts), 'seat chamfer, rubber-foot recesses, tie-down slots, column windows, joint pocket + snap windows'))

# ---------- Part 2 : frame_arm = column cap + horizontal arm ------------------------------
def make_frame_arm(joint=True):
    z_lo = z_joint if joint else z_joint - 1.0
    aw = fh(arm_w)
    body = box(col_x0, col_x1, -aw, aw, z_lo, arm_top)
    rad = aw; pts = [(col_x0, -rad), (x_f, -rad)]
    for i in range(1, 12): t = -math.pi / 2 + math.pi * i / 12; pts.append((x_f + rad * math.cos(t), rad * math.sin(t)))
    pts += [(x_f, rad), (col_x0, rad)]
    arm = prism_xy(pts, arm_b, arm_top)
    gx = col_x1 - ovl
    gus = prism_xz([(gx, arm_b + ovl), (gx, arm_b - 34), (gx + 34, arm_b + ovl)], -aw, aw)      # full-width gusset: prints without support
    main = Named('fa_body', Union(body, arm, gus), 'column cap + arm with rounded funnel end + full-width gusset')
    wins = [box(col_cx - 6, col_cx + 6, -aw - 1, aw + 1, z0, z1) for (z0, z1) in ((z_joint + 8, z_joint + 28), (z_joint + 34, z_joint + 54))]
    funnel_hole = Translate([x_f, 0, arm_b - 1], Tear(spout_r + clr_press, arm_t + 2, fn_lo))
    xs1 = x_bar + bar_t / 2 + clr_slide
    slot = box(x_bar - bar_t / 2 - clr_slide, xs1, -fh(bar_w) - 0.25, fh(bar_w) + 0.25, arm_b - 1, arm_top + 1)
    zb0, zb1 = arm_b + pawl_base, arm_top + 1
    pawl = [box(xs1 + pawl_t, xs1 + pawl_t + pawl_gap, -(fh(pawl_w) + slit), fh(pawl_w) + slit, zb0, zb1)]
    for sy in (1, -1): pawl.append(box(xs1 - 0.5, xs1 + pawl_t + pawl_gap + 0.5, sy * fh(pawl_w), sy * (fh(pawl_w) + slit), zb0, zb1))
    cuts = Named('fa_cuts', Union(*wins, funnel_hole, slot, *pawl), 'weight windows, funnel/drain socket (teardrop), sensor-bar slot, detent-pawl relief')
    tooth = prism_xz([(xs1 + 0.3, z_tooth - 3), (xs1, z_tooth - 3), (xs1 - tooth_h, z_tooth - 0.8), (xs1 - tooth_h, z_tooth + 0.8), (xs1, z_tooth + 3), (xs1 + 0.3, z_tooth + 3)], -6, 6)
    parts = [Diff(main, cuts), tooth]
    if joint: parts.append(tenon('fa', z_joint - tenon_len))
    return Union(*parts)

def make_frame_onepiece():
    return Union(make_frame_base(joint=False), make_frame_arm(joint=False))

# ---------- Part 3 : funnel with integrated drain tube (local origin on axis, drain tip z = 0) ---------------
def make_funnel():
    prof = [(bore_r, 0), (tube_r, 0), (tube_r, z_step), (spout_r, z_step), (spout_r, spout_len), (neck_r, spout_len), (neck_r, z_neck_top),
            (funnel_r + tw, z_rim_out), (funnel_r + tw, funnel_h), (funnel_r, funnel_h), (funnel_r, z_c0 + cone_h), (bore_r, z_c0)]
    body = Revolve(prof, fn_hi)
    ribs = [Rotate([0, 0, a], box(spout_r - 0.3, spout_r + rib_h, -0.75, 0.75, spout_len - arm_t + 3, spout_len - 3)) for a in (0, 120, 240)]
    return Union(Named('fn_body', body, 'funnel + neck seat + spout + drain tube (one revolved body)'), *ribs)

# ---------- Part 4 : sensor holder (nominal position; transducer line along X) -----------------------------
def make_holder():
    xs = x_s; zf = zf0
    outer = box(xs - fh(cup_ox), xs + fh(cup_ox), -fh(cup_oy), fh(cup_oy), zf + cup_skirt, zf + cup_top)
    cav_up = box(xs - fh(cup_ix), xs + fh(cup_ix), -fh(cup_iy), fh(cup_iy), zf + us_xdcr_h, zf + cup_top + 1)
    cav_dn = box(xs - fh(cup_ix), xs + fh(cup_ix), -fh(cup_iy), fh(cup_iy), zf + cup_skirt - 1, zf + us_xdcr_h - cup_floor)
    holes = [Translate([xs + sx * fh(us_xdcr_pitch), 0, zf + us_xdcr_h - cup_floor - 1], Rotate([0, 0, -90], Tear(fh(us_xdcr_d) + 0.5, cup_floor + 2, fn_lo, 1.0))) for sx in (1, -1)]
    # PCB retention: 2 flexing tongues on the +Y wall + 2 rigid lips on the -Y wall (board tilts in, snaps down); tongues flex in Y = in the layer plane when the holder prints on its end
    tz0, tz1 = zf + us_xdcr_h + 1.0, zf + cup_top + 1
    tc = 15.5; tw_ = 6.0
    ys0 = fh(cup_iy) - 0.5                       # slits only through the +Y wall: two flexing tongues there, rigid lips on the -Y wall
    slits = [box(xs + sx * (tc - tw_ / 2 - 1.0), xs + sx * (tc - tw_ / 2), ys0, fh(cup_oy) + 1, tz0, tz1) for sx in (1, -1)] + \
            [box(xs + sx * (tc + tw_ / 2), xs + sx * (tc + tw_ / 2 + 1.0), ys0, fh(cup_oy) + 1, tz0, tz1) for sx in (1, -1)]
    notch = box(xs - 6.5, xs + 6.5, -fh(cup_oy) - 1, -fh(cup_iy) + 0.5, zf + us_xdcr_h + 2.5, zf + us_xdcr_h + 13.5)   # cable exit, -Y wall
    cup = Diff(Named('uh_cup_body', outer, 'cup with 3 mm skirt (hood) below the PCB floor'), cav_up, cav_dn, *holes, *slits, notch)
    lips = []
    a = zf + us_xdcr_h + 1.9
    for sy in (1, -1):
        yi = sy * fh(cup_iy)
        pts = [(yi + sy * 0.2, a), (yi - sy * lip_in, a), (yi - sy * lip_in, a + 0.6), (yi, a + 3.1), (yi + sy * 0.2, a + 3.1)]
        for sx in (1, -1): lips.append(prism_yz(pts, xs + sx * tc - 2.5, xs + sx * tc + 2.5))
    xb1 = x_bar + bar_t / 2
    bar = box(x_bar - bar_t / 2, xb1, -fh(bar_w), fh(bar_w), zf + cup_skirt, zf + bar_top)
    notches = []
    for k in range(int(n_detent.v)):
        zc = zf + (z_tooth - zf_min) - detent * k
        notches.append(prism_xz([(xb1 + 0.1, zc - 2.8), (xb1 - notch_d, zc), (xb1 + 0.1, zc + 2.8)], -9, 9))
    bar_n = Diff(Named('uh_bar', bar, 'hanger bar (slides in the arm slot, 5 mm detent notches on its +X face)'), *notches)
    return Union(cup, *lips, bar_n)

# ---------- reference parts (not printed) -----------------------------------------------------------------------------
def make_jar(): return Diff(Cyl(res_od / 2, res_h, fn_hi), Translate([0, 0, res_floor], Cyl(res_id / 2, res_h, fn_hi)))

def make_pcb():
    zf = zf0; xs = x_s
    pcb = box(xs - fh(us_pcb_l), xs + fh(us_pcb_l), -fh(us_pcb_w), fh(us_pcb_w), zf + us_xdcr_h, zf + us_xdcr_h + us_pcb_t)
    cans = [cylz(xs + sx * fh(us_xdcr_pitch), 0, zf, zf + us_xdcr_h + 0.3, fh(us_xdcr_d), fn_lo) for sx in (1, -1)]
    header = box(xs - 5.1, xs + 5.1, -fh(us_pcb_w) + 0.5, -fh(us_pcb_w) + 3.0, zf + us_xdcr_h + us_pcb_t - 0.3, zf + us_xdcr_h + us_pcb_t + 2.5)
    return Union(pcb, *cans, header)

def make_pbox():
    il, iw, ih, t = pb_in_l, pb_in_w, pb_in_h, pb_wall
    return Diff(box(-fh(il) - t, fh(il) + t, -fh(iw) - t, fh(iw) + t, 0, ih + 2 * t), box(-fh(il), fh(il), -fh(iw), fh(iw), t, ih + 2 * t + 1))

# =====================================================================================
add_part('frame_base', make_frame_base(), 'Base + INTEGRAL reservoir seat + lower column (print upright)')
add_part('frame_arm', make_frame_arm(), 'Column cap + horizontal arm: funnel socket, sensor slot, detent pawl (print on its side)', rot=(90, 0, 0), tr=(0, 0, fh(arm_w)))
add_part('funnel', make_funnel(), 'Funnel D120 with INTEGRATED drain tube (print rim-down)', place=(x_f, 0, tip_z), rot=(180, 0, 0), tr=(0, 0, funnel_h))
add_part('sensor_holder', make_holder(), 'HC-SR04 holder, transducers face DOWN, with detent hanger bar (print on its end)',
         rot=(0, -90, 0), tr=(zf0 + bar_top, 0, -(x_bar - bar_t / 2)))
add_part('frame_onepiece', make_frame_onepiece(), 'ALTERNATIVE: base + column + arm as ONE print (180x160x238, needs supports under the arm)', kind='alt')
add_part('reservoir_jar', make_jar(), 'REFERENCE ONLY: off-the-shelf clear jar', place=(res_cx, 0, base_t), kind='ref')
add_part('pcb_module', make_pcb(), 'REFERENCE ONLY: HC-SR04 module (nominal outline) seated in the holder', kind='ref')
add_part('purchased_box', make_pbox(), 'REFERENCE ONLY: purchased plastic electronics box (minimum inside size)', place=(0, -(base_w / 2 + pb_in_w / 2 + 40), 0), kind='ref')
