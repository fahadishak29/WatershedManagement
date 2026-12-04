"""sensor_study.py - geometric study of sensor / outlet placement (NOT a substitute for bench measurement).
Beam model: two cones (TX, RX), 16 mm transducers 26 mm apart, half-angle alpha.  A return needs a point inside BOTH cones
(lens = intersection).  'union' = conservative footprint of either cone.  Reported per layout:
  wall_depth   : shallowest water-surface depth at which the LENS footprint touches the jar wall (None = never within range)
  wall_frac    : % of the usable measuring range (D 50 mm .. D_empty) in which the lens touches the wall
  stream_gap   : minimum clearance between falling-water column and the LENS over the whole fall (mm; <0 = stream inside beam)
  stream_gap_u : same for the conservative UNION footprint."""
import math, sys, json
import numpy as np

def disc(cx, cy, r, n=90):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.c_[cx + r * np.cos(t), cy + r * np.sin(t)]

def footprint(d, alpha, sx, sy, line, rx=8.0, pitch=26.0):
    """return (lens_points, union_points) at depth d below the face; line='x' or 'y' = direction of the TX-RX line"""
    rho = rx + d * math.tan(math.radians(alpha)); ox, oy = (pitch / 2, 0) if line == 'x' else (0, pitch / 2)
    c1 = (sx - ox, sy - oy); c2 = (sx + ox, sy + oy)
    g = np.stack(np.meshgrid(np.linspace(-1, 1, 61), np.linspace(-1, 1, 61)), -1).reshape(-1, 2) * (rho + pitch / 2 + 1)
    g = g + np.array([sx, sy])
    in1 = np.hypot(g[:, 0] - c1[0], g[:, 1] - c1[1]) <= rho; in2 = np.hypot(g[:, 0] - c2[0], g[:, 1] - c2[1]) <= rho
    return g[in1 & in2], g[in1 | in2]

def evaluate(name, sx, sy, line, stream, d_empty, alpha, R=50.5, rs=4.75, d_min=50.0, d_tip=0.0):
    ds = np.arange(2, d_empty + 0.1, 2.0); wall_depth = None; gap_l = 1e9; gap_u = 1e9; wall_margin = {}
    for d in ds:
        lens, uni = footprint(d, alpha, sx, sy, line)
        if len(lens):
            m = R - np.hypot(lens[:, 0], lens[:, 1]).max(); wall_margin[d] = m
            if m < 0 and wall_depth is None: wall_depth = float(d)
            if d >= d_tip: gap_l = min(gap_l, np.hypot(lens[:, 0] - stream[0], lens[:, 1] - stream[1]).min() - rs)
        if d >= d_tip: gap_u = min(gap_u, np.hypot(uni[:, 0] - stream[0], uni[:, 1] - stream[1]).min() - rs)
    rng = np.arange(d_min, d_empty + 0.1, 2.0)
    frac = 100 * np.mean([(wall_depth is not None and d >= wall_depth) for d in rng]) if len(rng) else 0
    # lens margin to wall at the empty-jar depth
    m_empty = wall_margin.get(float(ds[-1]), None)
    return dict(layout=name, alpha=alpha, d_empty=d_empty, wall_depth=wall_depth, wall_frac_pct=round(frac), wall_margin_at_empty=None if m_empty is None else round(m_empty, 1),
                stream_gap_lens=round(gap_l, 1), stream_gap_union=round(gap_u, 1))

if __name__ == '__main__':
    floor_top = 12.0
    L = [  # name, sensor (x,y rel. jar axis), line, stream (x,y), face z
        ('A  v1: sensor -22 mm off-axis, line||Y, stream +42 on X', -22, 0, 'y', (42, 0), 150),
        ('B  central, line||Y, stream +38 on X', 0, 0, 'y', (38, 0), 137),
        ('C  central, line||X, stream +38 on X  <- chosen', 0, 0, 'x', (38, 0), 137),
        ('D  central, line||X, stream +34 on X', 0, 0, 'x', (34, 0), 137),
        ('E  central, line||X, stream +42 on X', 0, 0, 'x', (42, 0), 137),
        ('F  central, line||Y, stream +38 on Y (needs wide arm)', 0, 0, 'y', (0, 38), 137)]
    rows = []
    for name, sx, sy, line, st, zf in L:
        for a in (10, 15, 20):
            r = evaluate(name, sx, sy, line, st, zf - floor_top, a); rows.append(r)
    json.dump(rows, open('/tmp/sensor_study.json', 'w'), indent=1)
    cur = None
    for r in rows:
        if r['layout'] != cur: print('\n' + r['layout'], f"(D_empty {r['d_empty']:.0f})"); cur = r['layout']
        print(f"   alpha={r['alpha']:2d}  wall touched from depth {str(r['wall_depth']):>6}  ({r['wall_frac_pct']:3d}% of range)  lens margin at empty {str(r['wall_margin_at_empty']):>6}  stream gap lens {r['stream_gap_lens']:+6.1f}  union {r['stream_gap_union']:+6.1f}")
