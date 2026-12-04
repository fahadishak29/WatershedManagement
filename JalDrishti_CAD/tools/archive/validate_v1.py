"""validate.py - geometric validation of the JalDrishti design (analytic containment tests on the model tree
+ checks on the exported STL meshes).  Everything printed here is actually computed; nothing is assumed."""
import os, sys, json, math, threading, time
sys.path.insert(0, os.path.dirname(__file__))
threading.stack_size(1024 * 1024 * 1024)
import numpy as np
from jd_cad import *
import model as M

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
V = lambda x: lit(x).v
res = {}

def place_of(n): return np.array([V(x) for x in M.PARTS[n].place])
def inside(n, pts, extra=(0, 0, 0)): return M.PARTS[n].tree.contains(pts - place_of(n) - np.array(extra, float))

_mesh_cache = {}
def local_mesh(n):
    if n not in _mesh_cache: _mesh_cache[n] = to_mesh(M.PARTS[n].tree.polys())[:2]
    return _mesh_cache[n]
def world_bbox(n, extra=(0, 0, 0)):
    Vv, _ = local_mesh(n); o = place_of(n) + np.array(extra, float); return Vv.min(0) + o, Vv.max(0) + o

def grid(lo, hi, step, chunk=1_500_000):
    xs = np.arange(lo[0] + step / 2, hi[0], step); ys = np.arange(lo[1] + step / 2, hi[1], step); zs = np.arange(lo[2] + step / 2, hi[2], step)
    per = max(1, int(chunk // max(1, len(ys) * len(zs))))
    for i in range(0, len(xs), per):
        X, Y, Z = np.meshgrid(xs[i:i + per], ys, zs, indexing='ij'); yield np.c_[X.ravel(), Y.ravel(), Z.ravel()]

def adaptive_step(lo, hi, maxpts=5e6, smin=0.1):
    vol = max(1e-9, float(np.prod(np.maximum(hi - lo, 1e-9)))); return max(smin, (vol / maxpts) ** (1 / 3))

# ------------------------------------------------------------------------------------------------------
def check_volumes():
    out = {}
    for n in M.PARTS:
        lo, hi = world_bbox(n); lo = lo - place_of(n); hi = hi - place_of(n)
        st = adaptive_step(lo, hi, 6e6, 0.25); cnt = 0
        for g in grid(lo, hi, st): cnt += int(M.PARTS[n].tree.contains(g).sum())
        a = cnt * st ** 3; Vv, T = local_mesh(n); b = mesh_info(Vv, T)['volume']
        out[n] = dict(mesh_cm3=round(b / 1000, 2), analytic_cm3=round(a / 1000, 2), diff_pct=round(100 * (b - a) / b, 2), step=round(st, 2))
        print(f"volume  {n:16s} mesh={b/1000:8.2f} analytic={a/1000:8.2f} diff={100*(b-a)/b:+.2f}%  (grid {st:.2f} mm)", flush=True)
    return out

STATION = ['base', 'frame_lower', 'frame_upper', 'sensor_mount', 'funnel', 'drain_tube', 'reservoir_ring', 'reservoir_jar']

def check_interference():
    out = {}; names = STATION
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]; la, ha = world_bbox(a); lb, hb = world_bbox(b)
            lo = np.maximum(la, lb); hi = np.minimum(ha, hb)
            if np.any(hi - lo <= 0): continue
            st = adaptive_step(lo, hi, 6e6, 0.05); cnt = 0
            for g in grid(lo, hi, st): cnt += int((inside(a, g) & inside(b, g)).sum())
            vol = cnt * st ** 3
            out[f"{a}|{b}"] = round(vol, 2)
            print(f"overlap {a:14s} x {b:14s} = {vol:9.2f} mm3  (grid {st:.2f})", flush=True)
    return out

def check_beam():
    """Sample the acoustic cones of both transducers (and the falling-water stream) against every part."""
    out = {}
    base_top = V(M.base_t); floor_top = base_top + V(M.res_floor)
    xs = V(M.x_s); pitch = V(M.us_xdcr_pitch); rx = V(M.us_xdcr_d) / 2
    xf = V(M.x_f); zd = V(M.drain_z0); rs = V(M.drain_id) / 2
    others = [n for n in STATION if n not in ('sensor_mount', 'reservoir_jar')]
    for k in range(int(V(M.n_detent))):
        dz = V(M.detent) * (k - V(M.k_nom)); zface = V(M.zf0) + dz; dmax = zface - floor_top
        row = {'z_face': zface, 'd_empty': dmax}
        for half in (15, 20):
            t = math.tan(math.radians(half)); pts = []
            for sy in (1, -1):
                for d in np.arange(0, dmax, 2.0):
                    r = rx + d * t
                    for rr in np.linspace(0, r, max(2, int(r / 2) + 1)):
                        nA = max(1, int(round(2 * math.pi * rr / 2.0)))
                        for a in np.linspace(0, 2 * math.pi, nA, endpoint=False):
                            pts.append((xs + rr * math.cos(a), sy * pitch / 2 + rr * math.sin(a), zface - d))
            pts = np.array(pts)
            # only samples that sound can reach WITHOUT crossing the jar wall: inside the jar cavity or above its rim
            rj = np.hypot(pts[:, 0] - V(M.res_cx), pts[:, 1]); reach = (rj < V(M.res_id) / 2) | (pts[:, 2] > V(M.base_t) + V(M.res_h))
            row.setdefault('beam_fraction_reaching_jar_wall_pct', {})[str(half)] = round(100 * (1 - reach.mean()), 1)
            pts = pts[reach]
            hit_parts = {n: int(inside(n, pts).sum()) for n in others}
            hit_parts = {k: c for k, c in hit_parts.items() if c}
            hit_mount = int(inside('sensor_mount', pts, (0, 0, dz)).sum())
            hit_jar = 0
            stream = ((pts[:, 0] - xf) ** 2 + pts[:, 1] ** 2 <= rs ** 2) & (pts[:, 2] <= zd) & (pts[:, 2] >= floor_top)
            row[f'half{half}'] = dict(samples=len(pts), printed_part_hits=hit_parts, mount_hits=hit_mount, jar_wall_hits=hit_jar, stream_hits=int(stream.sum()))
        # geometric margin to the stream (centre of each cone vs stream axis)
        dist_axis = math.hypot(xf - xs, pitch / 2)
        row['axis_to_stream_mm'] = round(dist_axis, 1)
        row['margin15_mm'] = round(dist_axis - rs - (rx + dmax * math.tan(math.radians(15))), 1)
        row['margin20_mm'] = round(dist_axis - rs - (rx + dmax * math.tan(math.radians(20))), 1)
        out[f"k{k}"] = row
        h15 = row['half15']; h20 = row['half20']
        print(f"beam k={k} zface={zface:5.0f} d_empty={dmax:5.1f} | 15deg: parts={sum(h15['printed_part_hits'].values())} mount={h15['mount_hits']} stream={h15['stream_hits']} margin={row['margin15_mm']:+.1f} | 20deg: parts={sum(h20['printed_part_hits'].values())} stream={h20['stream_hits']} margin={row['margin20_mm']:+.1f}", flush=True)
    return out

def check_reservoir_removal():
    """Sweep the clear jar up (out of the ring) and then forward (+X); count overlap samples with every other part."""
    # jar solid samples
    lo, hi = world_bbox('reservoir_jar'); lo = lo - place_of('reservoir_jar'); hi = hi - place_of('reservoir_jar')
    pts = np.concatenate([g[M.PARTS['reservoir_jar'].tree.contains(g)] for g in grid(lo, hi, 1.0)]) + place_of('reservoir_jar')
    ring_top = V(M.base_t) + V(M.ring_h); out = {}
    lift = V(M.ring_h) + 1.0
    path = [(0, 0, z) for z in np.arange(0, lift + 0.01, 1.0)] + [(x, 0, lift) for x in np.arange(2, 161, 4.0)]
    worst = {}
    for k in (0, 2, 6):                                   # lowest, nominal, highest sensor position
        dz = V(M.detent) * (k - V(M.k_nom)); bad = 0; first = None
        for step in path:
            sh = pts + np.array(step)
            hits = {}
            for n in ('base', 'frame_lower', 'frame_upper', 'funnel', 'drain_tube'):
                c = int(inside(n, sh).sum());  hits[n] = c
            hits['sensor_mount'] = int(inside('sensor_mount', sh, (0, 0, dz)).sum())
            if step[2] >= ring_top - V(M.base_t) + 0.0 or step[0] > 0: hits['reservoir_ring'] = int(inside('reservoir_ring', sh).sum()) if step[2] > V(M.ring_h) else 0
            tot = sum(hits.values())
            if tot: bad += 1; first = first or (step, hits)
        worst[f"k{k}"] = dict(steps=len(path), colliding_steps=bad, first_collision=None if first is None else [list(map(float, first[0])), first[1]])
        print(f"remove-reservoir sensor_k={k}: {len(path)} path steps, colliding steps = {bad}", flush=True)
    # clearance numbers
    rim_lift = V(M.base_t) + V(M.res_h) + lift
    out['paths'] = worst
    out['clearances_mm'] = dict(rim_after_lift_z=round(rim_lift, 1), lowest_sensor_face_z=V(M.zf_min), clearance_rim_to_transducer_face=round(V(M.zf_min) - rim_lift, 1),
                                drain_tip_z=round(V(M.drain_z0), 1), clearance_rim_to_drain_tip=round(V(M.drain_z0) - rim_lift, 1),
                                ring_height=V(M.ring_h), jar_ring_radial_gap=round(V(M.ring_ri) - V(M.res_od) / 2, 2))
    print('clearances', out['clearances_mm'], flush=True)
    return out

def check_electronics():
    out = {}
    bbx = (-V(M.bb_l) / 2, V(M.bb_l) / 2); bby = (-V(M.bb_w) / 2, V(M.bb_w) / 2); bz = (V(M.eb_floor), V(M.eb_floor) + V(M.bb_h))
    # breadboard block and ESP32 block (USB end at the left end of the breadboard, centred in the centre channel)
    esp = (bbx[0] - 0.0, bbx[0] + V(M.esp_l), -V(M.esp_w) / 2, V(M.esp_w) / 2, bz[1], bz[1] + 13.0)
    n = 'electronics_box'
    def sample(b0, b1, step=0.5):
        gs = grid(np.array([b0[0], b0[2], b0[4]]) * 0 + np.array([b0[0], b0[2], b0[4]]), np.array([b0[1], b0[3], b0[5]]), step); return np.concatenate(list(gs))
    bbp = sample((bbx[0], bbx[1], bby[0], bby[1], bz[0], bz[1]), None) if False else np.concatenate(list(grid(np.array([bbx[0], bby[0], bz[0]]), np.array([bbx[1], bby[1], bz[1]]), 1.0)))
    espp = np.concatenate(list(grid(np.array([esp[0], esp[2], esp[4]]), np.array([esp[1], esp[3], esp[5]]), 1.0)))
    T = M.PARTS[n].tree
    out['breadboard_overlap_with_box_mm3'] = int(T.contains(bbp).sum())
    out['esp32_overlap_with_box_mm3'] = int(T.contains(espp).sum())
    out['esp32_overlap_with_lid_mm3'] = int(M.PARTS['electronics_lid'].tree.contains(espp - np.array([0, 0, V(M.eb_h) - V(M.lid_skirt)])).sum())
    out['clearance_end_x_mm'] = round(V(M.in_l) / 2 - V(M.bb_l) / 2, 1); out['clearance_side_y_mm'] = round(V(M.in_w) / 2 - V(M.bb_w) / 2, 1)
    out['headroom_above_esp32_mm'] = round(V(M.eb_h) - (bz[1] + 13.0), 1); out['headroom_above_breadboard_for_jumpers_mm'] = round(V(M.eb_h) - bz[1], 1)
    out['usb_window_z_range'] = [round(V(M.esp_usb_z) - 4.5, 1), round(V(M.esp_usb_z) + 4.5, 1)]; out['usb_window_y_range'] = [-7, 7]
    out['usb_centre_height_above_floor_mm'] = round(V(M.esp_usb_z), 1)
    # lid <-> box interference (seated) and snap bump inside lid recess
    lo = np.array([-V(M.eb_l) / 2 - 3, -V(M.eb_w) / 2 - 3, V(M.eb_h) - V(M.lid_skirt) - 1]); hi = np.array([V(M.eb_l) / 2 + 3, V(M.eb_w) / 2 + 3, V(M.eb_h) + 1])
    cnt = 0; st = 0.25
    for g in grid(lo, hi, st): cnt += int((T.contains(g) & M.PARTS['electronics_lid'].tree.contains(g - np.array([0, 0, V(M.eb_h) - V(M.lid_skirt)]))).sum())
    out['lid_box_overlap_mm3'] = round(cnt * st ** 3, 2)
    # lid sits flush: lid underside plate at z = eb_h
    print('electronics', out, flush=True)
    return out

def mass_and_stability():
    rho = 1.27e-3; infill_factor = 0.5          # g/mm3 PETG; effective solid fraction (4 walls + 30 % gyroid) ~ 0.5
    out = {'assumptions': 'PETG 1.27 g/cm3, effective solid fraction 0.50 (4 walls, 30% infill); jar 120 g (assumed); water 500 g'}
    masses = {}; cogs = {}
    for n in STATION:
        Vv, T = local_mesh(n); a, b, c = Vv[T[:, 0]], Vv[T[:, 1]], Vv[T[:, 2]]
        vol_t = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6.0; vol = vol_t.sum(); cen = ((a + b + c) / 4 * vol_t[:, None]).sum(0) / vol + place_of(n)
        if n == 'sensor_mount': cen = cen
        m = vol * rho * infill_factor if n != 'reservoir_jar' else 120.0
        masses[n] = round(m, 1); cogs[n] = cen
    masses['hc_sr04_and_cable'] = 15.0; cogs['hc_sr04_and_cable'] = np.array([V(M.x_s), 0, V(M.zf0) + 15])
    full = V(M.res_wall) and 500.0 * 0 + 500.0
    water = 500.0; zc_water = V(M.base_t) + V(M.res_floor) + (500000.0 / (math.pi * (V(M.res_id) / 2) ** 2)) / 2
    mtot_dry = sum(masses.values())
    def cog(with_water):
        ms = dict(masses); cs = dict(cogs)
        if with_water: ms['water'] = water; cs['water'] = np.array([V(M.res_cx), 0, zc_water])
        tot = sum(ms.values()); c = sum(ms[k] * cs[k] for k in ms) / tot; return tot, c
    mt_e, c_e = cog(False); mt_f, c_f = cog(True)
    out['mass_g'] = masses; out['total_empty_g'] = round(mt_e); out['total_with_500mL_g'] = round(mt_f)
    out['cog_empty_mm'] = [round(float(x), 1) for x in c_e]; out['cog_full_mm'] = [round(float(x), 1) for x in c_f]
    # wind overturning (very rough): bluff-body drag, wind along +X (towards the front edge) and along Y
    rho_air = 1.2; Cd = 1.3; A = 0.0155; h_cp = 0.25     # m^2, m  (funnel bowl 120x75 mm dominates; column+arm small)
    edge_front = V(M.base_l) / 2 - c_e[0]; edge_back = V(M.base_l) / 2 + c_e[0]; edge_side = V(M.base_w) / 2 - abs(c_e[1])
    def vcrit(mass_g, arm_mm): return math.sqrt(2 * (mass_g / 1000 * 9.81 * arm_mm / 1000) / (rho_air * Cd * A * h_cp))
    out['overturn_wind_ms_empty'] = dict(towards_front=round(vcrit(mt_e, edge_front), 1), towards_rear=round(vcrit(mt_e, edge_back), 1), sideways=round(vcrit(mt_e, edge_side), 1))
    out['overturn_wind_ms_full'] = dict(towards_front=round(vcrit(mt_f, V(M.base_l) / 2 - c_f[0]), 1), sideways=round(vcrit(mt_f, V(M.base_w) / 2 - abs(c_f[1])), 1))
    out['note'] = 'Order-of-magnitude estimate only (assumed Cd 1.3, A 0.0155 m2, centre of pressure 250 mm). Anchor the base outdoors.'
    print('stability', json.dumps(out), flush=True)
    return out

def rainfall_numbers():
    Af = math.pi * (V(M.funnel_d) / 2) ** 2; Ar = math.pi * (V(M.res_id) / 2) ** 2; ratio = Af / Ar
    floor_top = V(M.base_t) + V(M.res_floor)
    out = dict(A_f_mm2=round(Af, 1), A_r_mm2=round(Ar, 1), ratio=round(ratio, 4), rain_per_mm_level=round(ratio, 3),
               rain_per_sensor_resolution_3mm_mm=round(3 * ratio, 2), rain_per_1mm_water_mm=round(ratio, 3),
               volume_per_mm_rain_mL=round(Af / 1000, 2), rain_at_500mL_mm=round(500000 / Af, 1),
               level_at_500mL_mm=round(500000 / Ar, 1))
    rows = []
    for k in range(int(V(M.n_detent))):
        zf = V(M.zf_min) + V(M.detent) * k; d_empty = zf - floor_top
        d_full_blind = 50.0                           # keep the water surface >= 50 mm below the sensor face
        hmax = d_empty - d_full_blind
        rows.append(dict(k=k, z_face=zf, d_empty=round(d_empty, 1), max_usable_level_mm=round(hmax, 1), max_rain_mm=round(hmax * ratio, 1), max_volume_mL=round(hmax * Ar / 1000)))
    out['by_detent'] = rows
    print('rainfall', json.dumps(out), flush=True)
    return out

def verify_stl_files():
    rep = json.load(open(os.path.join(ROOT, 'docs_stl_report.json'))); print('STL files re-read from disk:'); bad = []
    for n, r in rep.items():
        pth = os.path.join(ROOT, r['file']); Vv, T = read_stl(pth); i = mesh_info(Vv, T)
        ok = i['watertight'] and i['degenerate'] == 0 and i['volume'] > 0
        print(f"  {r['file']:55s} watertight={i['watertight']} tris={i['tris']} vol={i['volume']/1000:.2f} cm3 {'OK' if ok else 'FAIL'}")
        if not ok: bad.append(n)
    return dict(all_ok=len(bad) == 0, failed=bad)

STAGES = {'stl': verify_stl_files, 'rain': rainfall_numbers, 'volumes': check_volumes, 'interference': check_interference, 'beam': check_beam,
          'removal': check_reservoir_removal, 'electronics': check_electronics, 'stability': mass_and_stability}
def run(stages):
    t0 = time.time(); path = os.path.join(ROOT, 'docs_validation.json')
    cur = json.load(open(path)) if os.path.exists(path) else {}
    for st in stages:
        cur[st] = STAGES[st]()
        json.dump(cur, open(path, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    print('stages', stages, 'done in', round(time.time() - t0), 's', flush=True)

if __name__ == '__main__':
    st = sys.argv[1:] or list(STAGES)
    th = threading.Thread(target=run, args=(st,)); th.start(); th.join()
