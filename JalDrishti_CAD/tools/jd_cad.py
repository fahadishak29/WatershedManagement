"""
jd_cad.py - a tiny parametric CAD kernel used to generate the JalDrishti project.

ONE model tree produces three things, so they cannot drift apart:
  1. OpenSCAD source text      (Node.scad)       -> the editable, parametric .scad files
  2. A triangle mesh           (Node.polys + to_mesh) -> the STL files (BSP-based CSG, T-junction repaired)
  3. A point-containment test  (Node.contains)   -> analytic interference / beam-clearance / volume checks

Numbers are P objects: they carry a float value AND an OpenSCAD expression string, so
generated .scad files reference named parameters (params.scad), not hard-coded numbers.
"""
import math, sys
import numpy as np
from scipy.spatial import cKDTree
from matplotlib.path import Path

sys.setrecursionlimit(500000)

# ----------------------------------------------------------------------------------------
# Parametric numbers
# ----------------------------------------------------------------------------------------
def _fmt(v):
    s = f"{v:.5f}".rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s

class P:
    __slots__ = ('v', 'e', 'prec')
    def __init__(s, v, e=None, prec=9):
        s.v = float(v); s.e = _fmt(s.v) if e is None else e; s.prec = prec
    def _w(s, need): return s.e if s.prec >= need else '(' + s.e + ')'
    def __add__(a, b): b = lit(b); return P(a.v + b.v, f"{a._w(1)} + {b._w(1)}", 1)
    def __radd__(a, b): return lit(b) + a
    def __sub__(a, b): b = lit(b); return P(a.v - b.v, f"{a._w(1)} - {b._w(2)}", 1)
    def __rsub__(a, b): return lit(b) - a
    def __mul__(a, b): b = lit(b); return P(a.v * b.v, f"{a._w(2)} * {b._w(2)}", 2)
    def __rmul__(a, b): return lit(b) * a
    def __truediv__(a, b): b = lit(b); return P(a.v / b.v, f"{a._w(2)} / {b._w(3)}", 2)
    def __rtruediv__(a, b): return lit(b) / a
    def __neg__(a): return P(-a.v, f"-{a._w(9)}", 3)
    def __float__(s): return s.v
    def __repr__(s): return f"P({s.v}, {s.e!r})"

def lit(x): return x if isinstance(x, P) else P(x)
def psqrt(a): a = lit(a); return P(math.sqrt(a.v), f"sqrt({a.e})", 9)
def pcos(a): a = lit(a); return P(math.cos(math.radians(a.v)), f"cos({a.e})", 9)
def psin(a): a = lit(a); return P(math.sin(math.radians(a.v)), f"sin({a.e})", 9)
def ptan(a): a = lit(a); return P(math.tan(math.radians(a.v)), f"tan({a.e})", 9)
def patan(a): a = lit(a); return P(math.degrees(math.atan(a.v)), f"atan({a.e})", 9)

class Params:
    """Ordered registry of named parameters -> params.scad"""
    def __init__(self): self.rows = []; self.by = {}
    def section(self, title): self.rows.append(('#', title, ''))
    def add(self, name, val, doc=''):
        v = val.v if isinstance(val, P) else float(val)
        e = val.e if isinstance(val, P) else _fmt(val)
        self.rows.append((name, e, doc)); p = P(v, name); self.by[name] = p; return p
    def scad(self):
        out = ["// ============================================================================",
               "// params.scad  -  JalDrishti Smart Rainfall Station : ALL dimensions (mm)",
               "// Edit the values on the right-hand side; every part file includes this file.",
               "// Derived values (expressions) update automatically.",
               "// ============================================================================", ""]
        for n, e, d in self.rows:
            if n == '#': out += ["", f"// ---- {e} " + "-" * max(4, 70 - len(e))]
            else: out.append(f"{n} = {e};" + (f"   // {d}" if d else ""))
        return "\n".join(out) + "\n"

# ----------------------------------------------------------------------------------------
# Polygon / BSP CSG (port of the classic csg.js algorithm; planar convex polygons)
# ----------------------------------------------------------------------------------------
EPS = 1e-7

def _newell(vs):
    nx = ny = nz = 0.0; n = len(vs)
    for i in range(n):
        x0, y0, z0 = vs[i]; x1, y1, z1 = vs[(i + 1) % n]
        nx += (y0 - y1) * (z0 + z1); ny += (z0 - z1) * (x0 + x1); nz += (x0 - x1) * (y0 + y1)
    l = math.sqrt(nx * nx + ny * ny + nz * nz)
    if l < 1e-18: return (0.0, 0.0, 1.0), 0.0
    nx, ny, nz = nx / l, ny / l, nz / l
    cx = sum(v[0] for v in vs) / n; cy = sum(v[1] for v in vs) / n; cz = sum(v[2] for v in vs) / n
    return (nx, ny, nz), nx * cx + ny * cy + nz * cz

class Poly:
    __slots__ = ('v', 'n', 'w')
    def __init__(s, v, n=None, w=None):
        s.v = v
        if n is None: s.n, s.w = _newell(v)
        else: s.n, s.w = n, w
    def flip(s):
        s.v.reverse(); s.n = (-s.n[0], -s.n[1], -s.n[2]); s.w = -s.w
    def clone(s): return Poly(list(s.v), s.n, s.w)

def _split(poly, pn, pw, cf, cb, f, b):
    ptype = 0; types = []
    px, py, pz = pn
    for v in poly.v:
        t = px * v[0] + py * v[1] + pz * v[2] - pw
        ty = 2 if t < -EPS else (1 if t > EPS else 0)
        ptype |= ty; types.append(ty)
    if ptype == 0:
        (cf if (px * poly.n[0] + py * poly.n[1] + pz * poly.n[2]) > 0 else cb).append(poly)
    elif ptype == 1: f.append(poly)
    elif ptype == 2: b.append(poly)
    else:
        fv = []; bv = []; n = len(poly.v)
        for i in range(n):
            j = (i + 1) % n; ti = types[i]; tj = types[j]; vi = poly.v[i]; vj = poly.v[j]
            if ti != 2: fv.append(vi)
            if ti != 1: bv.append(vi)
            if (ti | tj) == 3:
                dx, dy, dz = vj[0] - vi[0], vj[1] - vi[1], vj[2] - vi[2]
                t = (pw - (px * vi[0] + py * vi[1] + pz * vi[2])) / (px * dx + py * dy + pz * dz)
                m = (vi[0] + dx * t, vi[1] + dy * t, vi[2] + dz * t)
                fv.append(m); bv.append(m)
        if len(fv) >= 3: f.append(Poly(fv, poly.n, poly.w))
        if len(bv) >= 3: b.append(Poly(bv, poly.n, poly.w))

class BSP:
    __slots__ = ('pn', 'pw', 'front', 'back', 'polys')
    def __init__(s, polys=None):
        s.pn = None; s.pw = 0.0; s.front = None; s.back = None; s.polys = []
        if polys: s.build(polys)
    def invert(s):
        stack = [s]
        while stack:
            n = stack.pop()
            for p in n.polys: p.flip()
            if n.pn is not None: n.pn = (-n.pn[0], -n.pn[1], -n.pn[2]); n.pw = -n.pw
            n.front, n.back = n.back, n.front
            if n.front: stack.append(n.front)
            if n.back: stack.append(n.back)
    def clip_polys(s, polys):
        if s.pn is None: return list(polys)
        f = []; b = []
        for p in polys: _split(p, s.pn, s.pw, f, b, f, b)
        f = s.front.clip_polys(f) if s.front else f
        b = s.back.clip_polys(b) if s.back else []
        return f + b
    def clip_to(s, other):
        stack = [s]
        while stack:
            n = stack.pop()
            n.polys = other.clip_polys(n.polys)
            if n.front: stack.append(n.front)
            if n.back: stack.append(n.back)
    def all_polys(s):
        out = []; stack = [s]
        while stack:
            n = stack.pop(); out.extend(n.polys)
            if n.front: stack.append(n.front)
            if n.back: stack.append(n.back)
        return out
    def build(s, polys):
        if not polys: return
        if s.pn is None: s.pn = polys[0].n; s.pw = polys[0].w
        f = []; b = []
        for p in polys: _split(p, s.pn, s.pw, s.polys, s.polys, f, b)
        if f:
            if s.front is None: s.front = BSP()
            s.front.build(f)
        if b:
            if s.back is None: s.back = BSP()
            s.back.build(b)

def _cl(ps): return [p.clone() for p in ps]

def csg_union(a, b):
    A = BSP(_cl(a)); B = BSP(_cl(b))
    A.clip_to(B); B.clip_to(A); B.invert(); B.clip_to(A); B.invert()
    A.build(B.all_polys()); return A.all_polys()

def csg_subtract(a, b):
    A = BSP(_cl(a)); B = BSP(_cl(b))
    A.invert(); A.clip_to(B); B.clip_to(A); B.invert(); B.clip_to(A); B.invert()
    A.build(B.all_polys()); A.invert(); return A.all_polys()

def union_many(lists):
    lists = [l for l in lists if l]
    while len(lists) > 1:
        nxt = []
        for i in range(0, len(lists), 2):
            nxt.append(csg_union(lists[i], lists[i + 1]) if i + 1 < len(lists) else lists[i])
        lists = nxt
    return lists[0] if lists else []

# ----------------------------------------------------------------------------------------
# Mesh finalisation: weld, repair T-junctions, triangulate, verify
# ----------------------------------------------------------------------------------------
def _triangulate(idx, V, n):
    ax = int(np.argmax(np.abs(n))); a1, a2 = [i for i in range(3) if i != ax]
    pts = {i: (V[i][a1], V[i][a2]) for i in idx}
    sa = sum(pts[idx[k]][0] * pts[idx[(k + 1) % len(idx)]][1] - pts[idx[(k + 1) % len(idx)]][0] * pts[idx[k]][1] for k in range(len(idx)))
    flipped = sa < 0
    idx = list(idx[::-1] if flipped else idx); tris = []; guard = 0
    def cr(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(idx) > 3 and guard < 5000:
        guard += 1; m = len(idx); best = None
        for k in range(m):
            ia, ib, ic = idx[k - 1], idx[k], idx[(k + 1) % m]
            pa, pb, pc = pts[ia], pts[ib], pts[ic]
            area = cr(pa, pb, pc)
            if area <= 1e-9: continue
            ok = True
            for q in idx:
                if q in (ia, ib, ic): continue
                pq = pts[q]
                if cr(pa, pb, pq) >= -1e-9 and cr(pb, pc, pq) >= -1e-9 and cr(pc, pa, pq) >= -1e-9: ok = False; break
            if ok: best = k; break
        if best is None:  # fallback: largest-area corner
            areas = [cr(pts[idx[k - 1]], pts[idx[k]], pts[idx[(k + 1) % m]]) for k in range(m)]
            best = int(np.argmax(areas))
        m = len(idx); tris.append((idx[best - 1], idx[best], idx[(best + 1) % m])); idx.pop(best)
    if len(idx) == 3: tris.append(tuple(idx))
    if flipped: tris = [(a, c, b) for (a, b, c) in tris]
    return tris

def to_mesh(polys, weld=3e-3):
    """-> (V[N,3], T[M,3] int, info). Welds vertices (cluster tolerance `weld`), removes sliver/duplicate
    polygons, repairs T-junctions, triangulates and verifies edge-manifoldness."""
    raw = []; owner = []
    for pi, p in enumerate(polys):
        for q in p.v: raw.append(q); owner.append(pi)
    raw = np.array(raw, float)
    tree0 = cKDTree(raw); parent = np.arange(len(raw))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i, j in tree0.query_pairs(weld):
        ri, rj = find(i), find(j)
        if ri != rj: parent[max(ri, rj)] = min(ri, rj)
    roots = np.array([find(i) for i in range(len(raw))])
    uniq, inv_idx = np.unique(roots, return_inverse=True)
    cnt = np.bincount(inv_idx, minlength=len(uniq)).astype(float)
    V = np.stack([np.bincount(inv_idx, weights=raw[:, k], minlength=len(uniq)) / cnt for k in range(3)], 1)
    P_idx = []; P_n = []; pos = 0; seen_poly = set()
    for p in polys:
        ids = []
        for _ in p.v:
            i = int(inv_idx[pos]); pos += 1
            if not ids or ids[-1] != i: ids.append(i)
        if len(ids) > 1 and ids[0] == ids[-1]: ids.pop()
        if len(ids) < 3 or len(set(ids)) < 3: continue
        k = tuple(sorted(ids))
        if k in seen_poly: continue
        seen_poly.add(k); P_idx.append(ids); P_n.append(p.n)
    # drop zero-area sliver polygons (their neighbours get repaired by the T-junction pass)
    keep_i = []; keep_n = []
    for ids, n in zip(P_idx, P_n):
        a = V[ids]; c = np.zeros(3)
        for i in range(1, len(ids) - 1): c += np.cross(a[i] - a[0], a[i + 1] - a[0])
        if np.linalg.norm(c) / 2 > 1e-7: keep_i.append(ids); keep_n.append(n)
    P_idx, P_n = keep_i, keep_n
    # T-junction repair
    tree = cKDTree(V); ins = {}; seen = set(); tol = 1e-3
    for ids in P_idx:
        m = len(ids)
        for i in range(m):
            a, b = ids[i], ids[(i + 1) % m]; key = (a, b) if a < b else (b, a)
            if key in seen: continue
            seen.add(key)
            pa = V[key[0]]; d = V[key[1]] - pa; L2 = float(d @ d)
            if L2 < 1e-12: continue
            cand = tree.query_ball_point(pa + d / 2, math.sqrt(L2) / 2 + tol)
            if len(cand) <= 2: continue
            c = np.array(cand); c = c[(c != key[0]) & (c != key[1])]
            if not len(c): continue
            w = V[c] - pa; t = (w @ d) / L2; dist = np.linalg.norm(w - np.outer(t, d), axis=1)
            msk = (dist < tol) & (t > 1e-9) & (t < 1 - 1e-9)
            if msk.any(): ins[key] = sorted(zip(t[msk].tolist(), c[msk].tolist()))
    T = []
    for ids, n in zip(P_idx, P_n):
        ring = []; m = len(ids)
        for i in range(m):
            a, b = ids[i], ids[(i + 1) % m]; ring.append(a)
            key = (a, b) if a < b else (b, a)
            if key in ins:
                seq = [v for _, v in ins[key]]
                ring.extend(seq if a < b else seq[::-1])
        T.extend(_triangulate(ring, V, n))
    T = np.array(T, int)
    return V, T, mesh_info(V, T)

def mesh_info(V, T):
    info = {}
    if len(T) == 0: return {'tris': 0, 'verts': len(V), 'watertight': False, 'bad_edges': -1, 'volume': 0.0, 'bbox': (np.zeros(3), np.zeros(3))}
    N = len(V)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    code = e[:, 0].astype(np.int64) * N + e[:, 1]; rcode = e[:, 1].astype(np.int64) * N + e[:, 0]
    u, cnt = np.unique(code, return_counts=True)
    dup = int((cnt > 1).sum())
    pos = np.searchsorted(u, rcode); pos[pos >= len(u)] = 0
    has_rev = (u[pos] == rcode)
    # every directed edge must occur once and its reverse once
    rc = np.zeros(len(e), int); rc[has_rev] = cnt[pos[has_rev]]
    bad = int(((cnt[np.searchsorted(u, code)] != 1) | (rc != 1)).sum())
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    vol = float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0)
    area2 = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    info.update(tris=len(T), verts=len(V), watertight=(bad == 0), bad_edges=bad, dup_directed=dup, volume=vol,
                degenerate=int((area2 < 1e-9).sum()), bbox=(V.min(0), V.max(0)))
    return info

def write_stl(path, V, T, name='part'):
    """binary STL"""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1, keepdims=True); l[l == 0] = 1; n = n / l
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'] = n; rec['v'][:, 0] = a; rec['v'][:, 1] = b; rec['v'][:, 2] = c
    with open(path, 'wb') as f:
        f.write((name[:60] + ' - JalDrishti (jd_cad)').ljust(80).encode()); f.write(np.uint32(len(T)).tobytes()); f.write(rec.tobytes())

def read_stl(path):
    """read binary or ascii STL -> (V,T) with welded vertices"""
    raw = open(path, 'rb').read()
    if raw[:5] == b'solid' and b'facet' in raw[:400]:
        vs = [tuple(map(float, l.split()[1:4])) for l in raw.decode().splitlines() if l.strip().startswith('vertex')]
        tri = np.array(vs, float).reshape(-1, 3, 3)
    else:
        n = int(np.frombuffer(raw[80:84], '<u4')[0])
        rec = np.frombuffer(raw[84:84 + 50 * n], dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); tri = rec['v'].astype(float)
    flat = tri.reshape(-1, 3); key = np.round(flat * 1e4).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return flat[first], inv.reshape(-1, 3)

# ----------------------------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------------------------
def _area(pts): return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
def _ccw(pts): return pts if _area(pts) > 0 else pts[::-1]

def hull2d(pts):
    pts = sorted(set((round(x, 9), round(y, 9)) for x, y in pts))
    if len(pts) <= 2: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 1e-12: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 1e-12: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def ngon(r, fn, cx=0.0, cy=0.0): return [(cx + r * math.cos(2 * math.pi * i / fn), cy + r * math.sin(2 * math.pi * i / fn)) for i in range(fn)]

def tear_pts(r, fn, cap=math.sqrt(2)):
    ap = r * math.sqrt(2); ty = min(r * cap, ap - 0.5); w = ap - ty   # flat apex (>=1 mm wide); matches teardrop2d() in lib.scad
    return hull2d(ngon(r, fn) + [(-w, ty), (w, ty), (-w, ty - 0.2), (w, ty - 0.2)])

def rrect_pts(l, w, r, fn):
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1): pts += ngon(r, fn, sx * (l / 2 - r), sy * (w / 2 - r))
    return hull2d(pts)

def prism_polys(pts, z0, z1):
    pts = _ccw(list(pts)); n = len(pts); out = [Poly([(x, y, z1) for x, y in pts]), Poly([(x, y, z0) for x, y in reversed(pts)])]
    for i in range(n):
        a = pts[i]; b = pts[(i + 1) % n]
        out.append(Poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]))
    return out

def frustum_polys(fn, r1, r2, h):
    pb = ngon(r1, fn); pt = ngon(r2, fn); out = [Poly([(x, y, h) for x, y in pt]), Poly([(x, y, 0.0) for x, y in reversed(pb)])]
    for i in range(fn):
        j = (i + 1) % fn
        out.append(Poly([(pb[i][0], pb[i][1], 0.0), (pb[j][0], pb[j][1], 0.0), (pt[j][0], pt[j][1], h), (pt[i][0], pt[i][1], h)]))
    return out

def revolve_polys(profile, fn):
    prof = _ccw(list(profile)); n = len(prof); out = []
    ang = [2 * math.pi * k / fn for k in range(fn)]
    for k in range(fn):
        c0, s0 = math.cos(ang[k]), math.sin(ang[k]); c1, s1 = math.cos(ang[(k + 1) % fn]), math.sin(ang[(k + 1) % fn])
        cm, sm = math.cos((ang[k] + 2 * math.pi / fn / 2)), math.sin((ang[k] + 2 * math.pi / fn / 2))
        for i in range(n):
            (r0, z0), (r1, z1) = prof[i], prof[(i + 1) % n]
            if abs(r0) < 1e-12 and abs(r1) < 1e-12: continue
            A0 = (r0 * c0, r0 * s0, z0); B0 = (r1 * c0, r1 * s0, z1); B1 = (r1 * c1, r1 * s1, z1); A1 = (r0 * c1, r0 * s1, z0)
            dr, dz = r1 - r0, z1 - z0; out_n = (dz * cm, dz * sm, -dr)   # outward for a CCW profile
            for tri in ((A0, B0, B1), (A0, B1, A1)):
                a, b, c = tri
                ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
                nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
                if nx * nx + ny * ny + nz * nz < 1e-18: continue
                if nx * out_n[0] + ny * out_n[1] + nz * out_n[2] < 0: tri = (a, c, b)
                out.append(Poly(list(tri)))
    return out

def rot_matrix(ax, ay, az):
    a, b, c = map(math.radians, (ax, ay, az))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    R = Rz @ Ry @ Rx
    R[np.abs(R) < 1e-15] = 0.0
    return R

def _xf(polys, R, t):
    out = []
    for p in polys:
        vs = [tuple(R @ np.array(v) + t) for v in p.v]
        out.append(Poly([(float(a), float(b), float(c)) for a, b, c in vs]))
    return out

# ----------------------------------------------------------------------------------------
# Scene-graph nodes
# ----------------------------------------------------------------------------------------
_MODS = {}; _ORDER = []
def scad_reset(): _MODS.clear(); _ORDER.clear()
def scad_modules(): return [(_n, _MODS[_n]) for _n in _ORDER]
def _pad(i): return '  ' * i
def _vec(v): return '[' + ', '.join(x.e for x in v) + ']'

class Node:
    _pc = None
    def polys(s):
        if s._pc is None: s._pc = s._polys()
        return s._pc

class Box(Node):
    def __init__(s, x0, y0, z0, dx, dy, dz): s.o = [lit(x0), lit(y0), lit(z0)]; s.d = [lit(dx), lit(dy), lit(dz)]
    def _polys(s):
        x, y, z = (q.v for q in s.o); dx, dy, dz = (q.v for q in s.d)
        return prism_polys([(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy)], z, z + dz)
    def scad(s, i): return f"{_pad(i)}translate({_vec(s.o)}) cube({_vec(s.d)});\n"
    def contains(s, pts):
        lo = np.array([q.v for q in s.o]); hi = lo + np.array([q.v for q in s.d])
        return np.all((pts >= lo) & (pts <= hi), axis=1)

class Cyl(Node):
    """z-axis cylinder / frustum starting at z=0 (use Translate/Rotate to place)."""
    def __init__(s, r, h, fn, r2=None): s.r = lit(r); s.h = lit(h); s.fn = lit(fn); s.r2 = lit(r2) if r2 is not None else None
    def _polys(s): return frustum_polys(int(s.fn.v), s.r.v, (s.r2 or s.r).v, s.h.v)
    def scad(s, i):
        if s.r2 is None or abs(s.r2.v - s.r.v) < 1e-12: return f"{_pad(i)}cylinder(h={s.h.e}, r={s.r.e}, $fn={s.fn.e});\n"
        return f"{_pad(i)}cylinder(h={s.h.e}, r1={s.r.e}, r2={s.r2.e}, $fn={s.fn.e});\n"
    def contains(s, pts):
        r2 = (s.r2 or s.r).v; z = pts[:, 2]; rr = s.r.v + (r2 - s.r.v) * np.clip(z / s.h.v, 0, 1)
        return (z >= 0) & (z <= s.h.v) & (np.hypot(pts[:, 0], pts[:, 1]) <= rr)

class Prism(Node):
    """linear_extrude of a convex 2D polygon along +z."""
    def __init__(s, pts, h): s.pts = [(lit(a), lit(b)) for a, b in pts]; s.h = lit(h)
    def fpts(s): return [(a.v, b.v) for a, b in s.pts]
    def _polys(s): return prism_polys(s.fpts(), 0.0, s.h.v)
    def scad(s, i): return f"{_pad(i)}linear_extrude(height={s.h.e}) polygon(points=[{', '.join('[%s, %s]' % (a.e, b.e) for a, b in s.pts)}]);\n"
    def contains(s, pts):
        m = Path(np.array(s.fpts())).contains_points(pts[:, :2], radius=-1e-9)
        return m & (pts[:, 2] >= 0) & (pts[:, 2] <= s.h.v)

class Tear(Node):
    """teardrop-profile hole/post, apex towards +y, extruded along +z (printable horizontal hole)."""
    def __init__(s, r, h, fn, cap=None): s.r = lit(r); s.h = lit(h); s.fn = lit(fn); s.cap = lit(cap) if cap is not None else None
    def fpts(s): return tear_pts(s.r.v, int(s.fn.v), s.cap.v if s.cap is not None else math.sqrt(2))
    def _polys(s): return prism_polys(s.fpts(), 0.0, s.h.v)
    def scad(s, i):
        c = f", cap={s.cap.e}" if s.cap is not None else ""
        return f"{_pad(i)}linear_extrude(height={s.h.e}) teardrop2d(r={s.r.e}, fn={s.fn.e}{c});\n"
    def contains(s, pts):
        m = Path(np.array(s.fpts())).contains_points(pts[:, :2]); return m & (pts[:, 2] >= 0) & (pts[:, 2] <= s.h.v)

class RRect(Node):
    """rounded rectangle plate, centred in XY, z 0..h."""
    def __init__(s, l, w, r, h, fn): s.l = lit(l); s.w = lit(w); s.r = lit(r); s.h = lit(h); s.fn = lit(fn)
    def fpts(s): return rrect_pts(s.l.v, s.w.v, s.r.v, int(s.fn.v))
    def _polys(s): return prism_polys(s.fpts(), 0.0, s.h.v)
    def scad(s, i): return f"{_pad(i)}linear_extrude(height={s.h.e}) rrect2d(l={s.l.e}, w={s.w.e}, r={s.r.e}, fn={s.fn.e});\n"
    def contains(s, pts):
        m = Path(np.array(s.fpts())).contains_points(pts[:, :2]); return m & (pts[:, 2] >= 0) & (pts[:, 2] <= s.h.v)

class Revolve(Node):
    """rotate_extrude of an (r,z) profile about the z axis."""
    def __init__(s, pts, fn): s.pts = [(lit(a), lit(b)) for a, b in pts]; s.fn = lit(fn)
    def fpts(s): return [(a.v, b.v) for a, b in s.pts]
    def _polys(s): return revolve_polys(s.fpts(), int(s.fn.v))
    def scad(s, i): return f"{_pad(i)}rotate_extrude($fn={s.fn.e}) polygon(points=[{', '.join('[%s, %s]' % (a.e, b.e) for a, b in s.pts)}]);\n"
    def contains(s, pts):
        rho = np.hypot(pts[:, 0], pts[:, 1]); return Path(np.array(s.fpts())).contains_points(np.c_[rho, pts[:, 2]])

class Translate(Node):
    def __init__(s, v, c): s.v = [lit(a) for a in v]; s.c = c
    def _polys(s): return _xf(s.c.polys(), np.eye(3), np.array([q.v for q in s.v]))
    def scad(s, i): return f"{_pad(i)}translate({_vec(s.v)})\n" + s.c.scad(i + 1)
    def contains(s, pts): return s.c.contains(pts - np.array([q.v for q in s.v]))

class Rotate(Node):
    def __init__(s, a, c): s.a = [lit(x) for x in a]; s.c = c
    def R(s): return rot_matrix(*(q.v for q in s.a))
    def _polys(s): return _xf(s.c.polys(), s.R(), np.zeros(3))
    def scad(s, i): return f"{_pad(i)}rotate({_vec(s.a)})\n" + s.c.scad(i + 1)
    def contains(s, pts): return s.c.contains(pts @ s.R())

class Union(Node):
    def __init__(s, *cs): s.cs = list(cs)
    def _polys(s): return union_many([c.polys() for c in s.cs])
    def scad(s, i):
        if len(s.cs) == 1: return s.cs[0].scad(i)
        return f"{_pad(i)}union() {{\n" + ''.join(c.scad(i + 1) for c in s.cs) + f"{_pad(i)}}}\n"
    def contains(s, pts):
        m = np.zeros(len(pts), bool)
        for c in s.cs: m |= c.contains(pts)
        return m

class Diff(Node):
    def __init__(s, a, *cuts): s.a = a; s.cs = list(cuts)
    def _polys(s):
        cut = union_many([c.polys() for c in s.cs]); return csg_subtract(s.a.polys(), cut) if cut else s.a.polys()
    def scad(s, i): return f"{_pad(i)}difference() {{\n" + s.a.scad(i + 1) + ''.join(c.scad(i + 1) for c in s.cs) + f"{_pad(i)}}}\n"
    def contains(s, pts):
        m = s.a.contains(pts)
        for c in s.cs: m &= ~c.contains(pts)
        return m

class Named(Node):
    """Emits a named OpenSCAD module (for readable output); transparent for mesh / containment."""
    def __init__(s, name, c, doc=''): s.name = name; s.c = c; s.doc = doc
    def _polys(s): return s.c.polys()
    def scad(s, i):
        if s.name not in _MODS:
            body = s.c.scad(1)
            _MODS[s.name] = (f"// {s.doc}\n" if s.doc else '') + f"module {s.name}() {{\n{body}}}\n"; _ORDER.append(s.name)
        return f"{_pad(i)}{s.name}();\n"
    def contains(s, pts): return s.c.contains(pts)

# ---- convenience builders (world-axis aligned) ----
def _o(a, b):
    a, b = lit(a), lit(b); return (a, b) if a.v <= b.v else (b, a)
def box(x0, x1, y0, y1, z0, z1):
    (x0, x1), (y0, y1), (z0, z1) = _o(x0, x1), _o(y0, y1), _o(z0, z1)
    return Box(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)
def cylz(cx, cy, z0, z1, r, fn, r2=None): return Translate([cx, cy, z0], Cyl(r, lit(z1) - lit(z0), fn, r2))
def prism_xz(pts_xz, y0, y1):
    """convex polygon given in (x,z), extruded across world y in [y0,y1]."""
    return Translate([0, y1, 0], Rotate([90, 0, 0], Prism(pts_xz, lit(y1) - lit(y0))))
def prism_yz(pts_yz, x0, x1):
    """convex polygon given in (y,z), extruded across world x in [x0,x1]."""
    return Translate([x0, 0, 0], Rotate([90, 0, 90], Prism(pts_yz, lit(x1) - lit(x0))))
def prism_xy(pts_xy, z0, z1): return Translate([0, 0, z0], Prism(pts_xy, lit(z1) - lit(z0)))

# ---- tree evaluation helpers ----
def mesh_of(node): return to_mesh(node.polys())

def sample_grid(lo, hi, step):
    ax = [np.arange(lo[i] + step / 2, hi[i], step) for i in range(3)]
    g = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); return g
