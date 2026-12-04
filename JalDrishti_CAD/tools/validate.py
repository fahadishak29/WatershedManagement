"""validate.py (v2) - geometric validation of the JalDrishti design.  Analytic containment tests on the model tree + checks on
the exported STL meshes.  Everything reported here is computed; nothing is assumed except what is labelled ASSUMPTION.
Stages can be run separately:  python3 tools/validate.py stl audit rain volumes interference beam removal snap box stability support"""
import os, sys, json, math, threading, time
sys.path.insert(0, os.path.dirname(__file__))
threading.stack_size(1024 * 1024 * 1024)
import numpy as np
from jd_cad import *
import model as M
import exact_audit

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
V = lambda x: lit(x).v

def place_of(n): return np.array([V(x) for x in M.PARTS[n].place])
def inside(n, pts, extra=(0, 0, 0)): return M.PARTS[n].tree.contains(pts - place_of(n) - np.array(extra, float))
_mc = {}
def local_mesh(n):
    if n not in _mc: _mc[n] = to_mesh(M.PARTS[n].tree.polys())[:2]
    return _mc[n]
def world_bbox(n, extra=(0, 0, 0)):
    Vv, _ = local_mesh(n); o = place_of(n) + np.array(extra, float); return Vv.min(0) + o, Vv.max(0) + o
def grid(lo, hi, step, chunk=1_500_000):
    xs = np.arange(lo[0] + step / 2, hi[0], step); ys = np.arange(lo[1] + step / 2, hi[1], step); zs = np.arange(lo[2] + step / 2, hi[2], step)
    per = max(1, int(chunk // max(1, len(ys) * len(zs))))
    for i in range(0, len(xs), per):
        X, Y, Z = np.meshgrid(xs[i:i + per], ys, zs, indexing='ij'); yield np.c_[X.ravel(), Y.ravel(), Z.ravel()]
def adaptive_step(lo, hi, maxpts=5e6, smin=0.1):
    vol = max(1e-9, float(np.prod(np.maximum(hi - lo, 1e-9)))); return max(smin, (vol / maxpts) ** (1 / 3))

STATION = ['frame_base', 'frame_arm', 'funnel', 'sensor_holder']
PRINTED = ['frame_base', 'frame_arm', 'funnel', 'sensor_holder']
KMAX = int(V(M.n_detent)); floor_top = V(M.base_t) + V(M.res_floor); rim_z = V(M.base_t) + V(M.res_h)

# ------------------------------------------------------------------------------------------------------ files
def verify_stl_files():
    rep = json.load(open(os.path.join(ROOT, 'docs_stl_report.json'))); out = {}; bad = []
    print('STL files re-read from disk:')
    for n, r in rep.items():
        Vv, T = read_stl(os.path.join(ROOT, r['file'])); i = mesh_info(Vv, T); ext = i['bbox'][1] - i['bbox'][0]
        ok = bool(i['watertight'] and i['degenerate'] == 0 and i['volume'] > 0)
        fits = bool(ext[0] <= V(M.bed_x) and ext[1] <= V(M.bed_y) and ext[2] <= V(M.bed_z))
        out[n] = dict(file=r['file'], watertight=ok, bad_edges=int(i['bad_edges']), fits_bed=fits)
        print(f"  {r['file']:62s} watertight={ok} fits_bed={fits} tris={i['tris']}")
        if not ok and r['printable']: bad.append(n)
    return dict(files=out, all_ok=len(bad) == 0, failed=bad)

def check_audit():
    out = {}
    for n, pt in M.PARTS.items():
        r, ex, tot = exact_audit.audit(pt.tree, tol=exact_audit.Fr(1, 10 ** 4)); thin, _, _ = exact_audit.audit(pt.tree, tol=exact_audit.Fr(5, 100))
        out[n] = dict(planes=tot, exact_coincident=ex, near_coincident_lt_1e4=len(r), thin_features_lt_0p05=len(thin))
        print(f"audit {n:16s} planes={tot:4d} exact-coincident={ex:3d} NEAR-coincident(<1e-4)={len(r)} thin(<0.05)={len(thin)}")
    return out

def rainfall_numbers():
    Af = math.pi * (V(M.funnel_d) / 2) ** 2; Ar = math.pi * (V(M.res_id) / 2) ** 2; k = Ar / Af      # CORRECT: Rainfall = (A_r / A_f) * delta_h
    out = dict(formula='Rainfall_mm = (A_r / A_f) * delta_h', A_f_mm2=round(Af, 1), A_r_mm2=round(Ar, 1), rain_per_mm_level=round(k, 4), level_per_mm_rain=round(1 / k, 4),
               rain_per_sensor_3mm_mm=round(3 * k, 2), volume_per_mm_rain_mL=round(Af / 1000, 2), rain_at_500mL_mm=round(500000 / Af, 2), level_at_500mL_mm=round(500000 / Ar, 2),
               rain_for_100mL_mm=round(1e5 / Af, 3), level_rise_for_100mL_mm=round(1e5 / Ar, 3))
    chk = k * (1e5 / Ar)                                   # 0.7084 * 12.48 must equal 8.84
    out['self_check_100mL_rain_from_formula_mm'] = round(chk, 3)
    assert abs(chk - 1e5 / Af) < 1e-6 and abs(k - 0.7084) < 5e-4 and abs(1e5 / Af - 8.84) < 0.01, 'rainfall formula self-check FAILED'
    rows = []
    for kk in range(KMAX):
        zf = V(M.zf_min) + V(M.detent) * kk; d_empty = zf - floor_top; hmax = d_empty - 50.0
        rows.append(dict(k=kk, z_face=zf, d_empty=round(d_empty, 1), max_usable_level_mm=round(hmax, 1), max_rain_mm=round(hmax * k, 1), max_volume_mL=round(hmax * Ar / 1000)))
    out['by_detent'] = rows
    print('rainfall', json.dumps({a: b for a, b in out.items() if a != 'by_detent'}), flush=True)
    return out

def check_volumes():
    out = {}
    for n in PRINTED + ['frame_onepiece', 'reservoir_jar']:
        lo, hi = world_bbox(n); lo = lo - place_of(n); hi = hi - place_of(n)
        st = adaptive_step(lo, hi, 6e6, 0.25); cnt = 0
        for g in grid(lo, hi, st): cnt += int(M.PARTS[n].tree.contains(g).sum())
        a = cnt * st ** 3; Vv, T = local_mesh(n); b = mesh_info(Vv, T)['volume']
        out[n] = dict(mesh_cm3=round(b / 1000, 2), analytic_cm3=round(a / 1000, 2), diff_pct=round(100 * (b - a) / b, 2), step=round(st, 2))
        print(f"volume {n:16s} mesh={b/1000:8.2f} analytic={a/1000:8.2f} diff={100*(b-a)/b:+.2f}% (grid {st:.2f})", flush=True)
    return out

def check_interference():
    out = {}; names = STATION + ['reservoir_jar', 'pcb_module']
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]; la, ha = world_bbox(a); lb, hb = world_bbox(b); lo = np.maximum(la, lb); hi = np.minimum(ha, hb)
            if np.any(hi - lo <= 0): continue
            st = adaptive_step(lo, hi, 6e6, 0.05); cnt = 0
            for g in grid(lo, hi, st): cnt += int((inside(a, g) & inside(b, g)).sum())
            out[f"{a}|{b}"] = round(cnt * st ** 3, 2); print(f"overlap {a:14s} x {b:14s} = {cnt*st**3:9.2f} mm3 (grid {st:.2f})", flush=True)
    # PCB retention: lip overlap above the PCB top edge
    out['pcb_lip_engagement_mm'] = round(V(M.lip_in) - (V(M.cup_iy) - V(M.us_pcb_w)) / 2, 2)
    return out

def lens_pts(xs, ys, zface, d, alpha, rx, pitch, step=1.5):
    rho = rx + d * math.tan(math.radians(alpha)); c1 = xs - pitch / 2; c2 = xs + pitch / 2; ext = rho + pitch / 2
    gx = np.arange(xs - ext, xs + ext + 1e-9, step); gy = np.arange(ys - rho, ys + rho + 1e-9, step)
    X, Y = np.meshgrid(gx, gy, indexing='ij'); X = X.ravel(); Y = Y.ravel()
    m1 = np.hypot(X - c1, Y - ys) <= rho; m2 = np.hypot(X - c2, Y - ys) <= rho
    return X[m1 & m2], Y[m1 & m2], X[m1 | m2], Y[m1 | m2]

def check_beam():
    """TX/RX cones: a return needs a point inside BOTH cones (lens). Also the conservative UNION. Tested against every printed part,
    the falling-water column, and the jar wall.  Geometric only - NOT a prediction of real-world accuracy."""
    out = {}; xs = V(M.x_s); rx = V(M.us_xdcr_d) / 2; pitch = V(M.us_xdcr_pitch); R = V(M.res_id) / 2; xf = V(M.x_f); rs = V(M.bore_r); cx = V(M.res_cx)
    for k in range(KMAX):
        zface = V(M.zf0) + V(M.detent) * (k - V(M.k_nom)); dmax = zface - floor_top; row = {'z_face': zface, 'd_empty': dmax}
        for alpha in (10, 15, 20):
            hits = {n: 0 for n in ('frame_base', 'frame_arm', 'funnel')}; stream_l = 0; stream_u = 0; wall_depth = None; gap_l = 1e9; gap_u = 1e9
            for d in np.arange(2.0, dmax + 0.1, 2.0):
                lx, ly, ux, uy = lens_pts(xs, 0.0, zface, d, alpha, rx, pitch); z = zface - d
                if len(lx):
                    r_ = np.hypot(lx - cx, ly)
                    if wall_depth is None and r_.max() > R: wall_depth = float(d)
                    reach = (r_ < R) | (z > rim_z); P = np.c_[lx, ly, np.full(len(lx), z)][reach]
                    if len(P):
                        for n in hits: hits[n] += int(inside(n, P).sum())
                    if z <= V(M.tip_z):
                        dd = np.hypot(lx - xf, ly); stream_l += int((dd <= rs).sum()); gap_l = min(gap_l, dd.min() - rs)
                if z <= V(M.tip_z):
                    du = np.hypot(ux - xf, uy); stream_u += int((du <= rs).sum()); gap_u = min(gap_u, du.min() - rs)
            rng = np.arange(50.0, dmax + 0.1, 2.0); frac = 0 if wall_depth is None else round(100 * float(np.mean(rng >= wall_depth)))
            row[f'a{alpha}'] = dict(printed_part_hits=hits, stream_hits_lens=stream_l, stream_gap_lens=round(gap_l, 1), stream_hits_union=stream_u, stream_gap_union=round(gap_u, 1),
                                    wall_touch_depth=wall_depth, wall_touch_pct_of_range=frac)
        out[f'k{k}'] = row
        a = row
        print(f"beam k={k} zface={zface:4.0f} D_empty={dmax:5.1f} | " + " | ".join(f"{al}deg parts={sum(a[f'a{al}']['printed_part_hits'].values())} stream_gap={a[f'a{al}']['stream_gap_lens']:+5.1f} wall_from={a[f'a{al}']['wall_touch_depth']}" for al in (10, 15, 20)), flush=True)
    return out

def check_removal():
    """Sweep the jar straight up (out of the integral seat) then forward (+X) against everything else."""
    lo, hi = world_bbox('reservoir_jar'); lo = lo - place_of('reservoir_jar'); hi = hi - place_of('reservoir_jar')
    pts = np.concatenate([g[M.PARTS['reservoir_jar'].tree.contains(g)] for g in grid(lo, hi, 1.0)]) + place_of('reservoir_jar')
    lift = V(M.jar_lift) + 0.5; path = [(0, 0, z) for z in np.arange(0, lift + 0.01, 1.0)] + [(x, 0, lift) for x in np.arange(2, 161, 4.0)]
    res = {}
    for k in (0, KMAX // 2, KMAX - 1):
        dz = V(M.detent) * (k - V(M.k_nom)); bad = 0; first = None
        for step in path:
            sh = pts + np.array(step); lifting = step[0] == 0 and step[2] < V(M.ring_h) + 0.2   # inside the seat: ribs/seat contact is intended
            hits = {'frame_arm': int(inside('frame_arm', sh).sum()), 'funnel': int(inside('funnel', sh).sum()), 'sensor_holder': int(inside('sensor_holder', sh, (0, 0, dz)).sum())}
            if not lifting: hits['frame_base'] = int(inside('frame_base', sh).sum())
            if sum(hits.values()): bad += 1; first = first or (step, hits)
        res[f'k{k}'] = dict(steps=len(path), colliding_steps=bad, first_collision=None if first is None else [list(map(float, first[0])), first[1]])
        print(f"remove-jar sensor_k={k}: {len(path)} steps, colliding={bad}", flush=True)
    rim_lift = rim_z + V(M.jar_lift)
    res['clearances_mm'] = dict(rim_after_lift_z=round(rim_lift, 1), lowest_sensor_face_z=V(M.zf_min), clearance_rim_to_lowest_transducer_face=round(V(M.zf_min) - rim_lift, 1),
                                drain_tip_z=V(M.tip_z), clearance_rim_to_drain_tip=round(V(M.tip_z) - rim_lift, 1), seat_height=V(M.ring_h), jar_seat_radial_gap=round(V(M.ring_ri) - V(M.res_od) / 2, 2),
                                jar_lift_needed=V(M.jar_lift))
    print('clearances', res['clearances_mm'], flush=True); return res

def beam_force(E, w, t, L, dlt, ang_lead_deg, ang_ret_deg, mu=0.4):
    I = w * t ** 3 / 12; F = 3 * E * I * dlt / L ** 3; tl = math.tan(math.radians(ang_lead_deg)); tr = math.tan(math.radians(ang_ret_deg))
    ins = F * (mu + tl) / (1 - mu * tl); wd = F * (mu + tr) / (1 - mu * tr) if mu * tr < 1 else float('inf')
    return dict(strain_pct=round(100 * 1.5 * t * dlt / L ** 2, 2), deflection_force_N=round(F, 2), insertion_force_N=round(ins, 1), withdrawal_force_N=round(wd, 1) if wd != float('inf') else 'self-locking')

def check_snap():
    E = 2000.0   # MPa  ASSUMPTION (printed PETG, along the layer plane); mu = 0.4 ASSUMPTION
    out = {'assumptions': 'E = 2000 MPa (printed PETG along layers), friction mu = 0.4, tongues modelled as end-loaded cantilevers; indicative only'}
    t = V(M.tongue_t); L = V(M.tongue_len); h = V(M.hook_h)
    a_lead = math.degrees(math.atan(h / V(M.hook_lead)))
    ten = beam_force(E, V(M.tongue_w), t, L, h + 0.1, a_lead, 45.0)
    ten['both_tongues_insertion_N'] = round(2 * ten['insertion_force_N'], 1); ten['lead_in_angle_deg'] = round(a_lead, 1); ten['retention_face_deg'] = 45
    out['frame_joint_tenon_hooks'] = ten
    # PCB lips: 2 flexing tongues (+Y wall), tongue along Z, width 6, deflection = lip - pocket clearance; rigid lips on the -Y wall
    Lp = V(M.cup_top) - V(M.us_xdcr_h) - 1.0; dl = V(M.lip_in) - (V(M.cup_iy) - V(M.us_pcb_w)) / 2
    lip = beam_force(E, 6.0, V(M.wall), Lp, dl, math.degrees(math.atan(V(M.lip_in) / 2.5)), 90.0)
    lip['two_tongues_insertion_N'] = round(2 * lip['insertion_force_N'], 1); lip['lip_engagement_over_pcb_mm'] = round(dl, 2)
    lip['removal'] = 'push the two tongues outward (fingernail) and lift; the -Y side is rigid and the board tilts out from under it'
    out['pcb_retaining_lips'] = lip
    # detent pawl
    Lw = V(M.arm_t) - V(M.pawl_base); ang = math.degrees(math.atan2(V(M.notch_d), 2.8))
    paw = beam_force(E, V(M.pawl_w), V(M.pawl_t), Lw, V(M.tooth_h), ang, ang); paw['flank_angle_from_bar_face_deg'] = round(ang, 1)
    out['sensor_detent_pawl'] = paw
    # geometry: hook fits the window; tongue free to deflect
    win_h = V(M.hook_total) + 0.3 + 0.5; out['tenon_geometry'] = dict(window_height_mm=round(win_h, 2), hook_height_z_mm=round(V(M.hook_total), 2), window_play_z_mm=round(win_h - V(M.hook_total), 2),
                                                                      deflection_space_mm=V(M.tongue_gap), hook_height_mm=h, wall_at_window_mm=round((V(M.col_t) - V(M.tenon_x) - 2 * V(M.clr_press)) / 2, 2))
    out['friction_fits'] = dict(funnel_spout_crush_per_side_mm=V(M.crush), seat_grip_ribs_interference_mm=round(V(M.ring_rib) - (V(M.ring_ri) - V(M.res_od) / 2), 2),
                                tenon_collar_interference_per_side_mm=V(M.crush))
    for kx, vx in out.items():
        if isinstance(vx, dict): print('snap', kx, vx, flush=True)
    return out

def check_box():
    out = dict(box_inside=[V(M.pb_in_l), V(M.pb_in_w), V(M.pb_in_h)], end_gap_each_mm=round((V(M.pb_in_l) - V(M.bb_l)) / 2, 1), side_gap_each_mm=round((V(M.pb_in_w) - V(M.bb_w)) / 2, 1),
               headroom_above_breadboard_mm=round(V(M.pb_in_h) - V(M.pb_wall) - V(M.bb_h), 1), headroom_above_esp32_mm=round(V(M.pb_in_h) - V(M.pb_wall) - V(M.bb_h) - V(M.esp_h), 1),
               min_recommended_inside_mm=[round(V(M.bb_l) + 30), round(V(M.bb_w) + 20), round(V(M.bb_h) + V(M.esp_h) + 30)])
    out['esp_usb_end_clearance_mm'] = out['end_gap_each_mm']   # ESP32 plugged at one end of the breadboard: space for a micro-USB plug + bend
    print('box', out, flush=True); return out

def mass_and_stability():
    rho = 1.27e-3; eff = 0.5; masses = {}; cogs = {}
    for n in PRINTED:
        Vv, T = local_mesh(n); a, b, c = Vv[T[:, 0]], Vv[T[:, 1]], Vv[T[:, 2]]
        vt = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6.0; vol = vt.sum(); cog = ((a + b + c) / 4 * vt[:, None]).sum(0) / vol + place_of(n)
        masses[n] = round(vol * rho * eff, 1); cogs[n] = cog
    masses['reservoir_jar'] = 120.0; cogs['reservoir_jar'] = np.array([V(M.res_cx), 0, V(M.base_t) + V(M.res_h) / 2])
    masses['hc_sr04_cable'] = 15.0; cogs['hc_sr04_cable'] = np.array([V(M.x_s), 0, V(M.zf0) + 15])
    water = 500.0; zw = V(M.base_t) + V(M.res_floor) + (500000.0 / (math.pi * (V(M.res_id) / 2) ** 2)) / 2
    def cog(w):
        ms = dict(masses); cs = dict(cogs)
        if w: ms['water'] = water; cs['water'] = np.array([V(M.res_cx), 0, zw])
        tot = sum(ms.values()); return tot, sum(ms[k] * cs[k] for k in ms) / tot
    me, ce = cog(False); mf, cf = cog(True)
    rho_air, Cd, A, hcp = 1.2, 1.3, 0.0155, 0.25
    def vc(m, arm): return math.sqrt(2 * (m / 1000 * 9.81 * arm / 1000) / (rho_air * Cd * A * hcp))
    out = dict(assumptions='PETG 1.27 g/cm3, effective solid fraction 0.50; jar 120 g assumed; water 500 g; wind: Cd 1.3, A 0.0155 m2, centre of pressure 250 mm (order of magnitude only)',
               mass_g=masses, total_empty_g=round(me), total_with_500mL_g=round(mf), cog_empty_mm=[round(float(x), 1) for x in ce], cog_full_mm=[round(float(x), 1) for x in cf],
               overturn_wind_ms_empty=dict(towards_front=round(vc(me, V(M.base_l) / 2 - ce[0]), 1), towards_rear=round(vc(me, V(M.base_l) / 2 + ce[0]), 1), sideways=round(vc(me, V(M.base_w) / 2 - abs(ce[1])), 1)),
               overturn_wind_ms_full=dict(towards_front=round(vc(mf, V(M.base_l) / 2 - cf[0]), 1), sideways=round(vc(mf, V(M.base_w) / 2 - abs(cf[1])), 1)))
    print('stability', json.dumps(out), flush=True); return out

def support_estimate():
    """Air volume lying below overhanging solid (upper bound of support material) for the one-piece alternative vs the two-piece frame."""
    out = {}
    for n in ('frame_onepiece', 'frame_base'):
        lo, hi = world_bbox(n); step = 2.0; xs = np.arange(lo[0] + 1, hi[0], step); ys = np.arange(lo[1] + 1, hi[1], step); zs = np.arange(0.5, hi[2], 1.0)
        tot = 0
        for x in xs:
            Y, Z = np.meshgrid(ys, zs, indexing='ij'); P = np.c_[np.full(Y.size, x), Y.ravel(), Z.ravel()]
            s = M.PARTS[n].tree.contains(P).reshape(len(ys), len(zs))
            above = np.maximum.accumulate(s[:, ::-1], axis=1)[:, ::-1]      # any solid at or above this z in the column
            tot += int((above & ~s).sum())
        out[n] = dict(support_air_volume_cm3=round(tot * step * step * 1.0 / 1000, 0))
        print('support', n, out[n], flush=True)
    return out

STAGES = {'stl': verify_stl_files, 'audit': check_audit, 'rain': rainfall_numbers, 'volumes': check_volumes, 'interference': check_interference, 'beam': check_beam,
          'removal': check_removal, 'snap': check_snap, 'box': check_box, 'stability': mass_and_stability, 'support': support_estimate}
def run(stages):
    t0 = time.time(); path = os.path.join(ROOT, 'docs_validation.json')
    cur = json.load(open(path)) if os.path.exists(path) else {}
    for st in stages:
        cur[st] = STAGES[st]()
        json.dump(cur, open(path, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    print('stages', stages, 'done in', round(time.time() - t0), 's', flush=True)
if __name__ == '__main__':
    st = sys.argv[1:] or list(STAGES); th = threading.Thread(target=run, args=(st,)); th.start(); th.join()
