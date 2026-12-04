"""exact_audit.py - OpenSCAD-style exact-coplanarity audit.
OpenSCAD/CGAL positions geometry with exact rational arithmetic on the emitted doubles.  Two faces that are *meant* to be
coplanar but are computed through different floating-point paths (e.g. x0+dx vs x1) end up 1e-15 mm apart -> microscopic
slivers -> non-manifold STL edges after export.  This audit replays the emitted translate/rotate/cube/linear_extrude
placements with Fractions and reports every pair of axis-aligned planes that are near-coincident (0 < gap < tol)."""
import sys, os, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from jd_cad import *

def _rot_int(R):
    M = np.round(R).astype(int)
    return M if np.allclose(R, M, atol=1e-9) else None

def collect(node, stack, out, path=''):
    """stack: list of ('T', [Fr,Fr,Fr]) | ('R', int-matrix) from outermost to innermost."""
    def emit(axis, val, tag):
        a, v = axis, Fr(val)
        for kind, d in reversed(stack):
            if kind == 'T': v += d[a]
            else:
                col = d[:, a]; j = int(np.nonzero(col)[0][0]); s = int(col[j]); a, v = j, v * s
        out.append((a, v, tag, path))
    n = type(node).__name__
    if n == 'Named': return collect(node.c, stack, out, path + '/' + node.name)
    if n == 'Translate': return collect(node.c, stack + [('T', [Fr(float(q.v)) for q in node.v])], out, path)
    if n == 'Rotate':
        M = _rot_int(node.R())
        if M is None: return                              # non-orthogonal rotation: not audited
        return collect(node.c, stack + [('R', M)], out, path)
    if n == 'Union':
        for c in node.cs: collect(c, stack, out, path)
        return
    if n == 'Diff':
        collect(node.a, stack, out, path)
        for c in node.cs: collect(c, stack, out, path + '/cut')
        return
    if n == 'Box':
        for ax in range(3):
            emit(ax, float(node.o[ax].v), f"Box.{'xyz'[ax]}0 [{node.o[ax].e}]")
            emit(ax, Fr(float(node.o[ax].v)) + Fr(float(node.d[ax].v)), f"Box.{'xyz'[ax]}1 [{node.o[ax].e} + {node.d[ax].e}]")
    elif n in ('Cyl', 'Tear', 'RRect'):
        emit(2, 0, n + '.z0'); emit(2, float(node.h.v), n + '.z1 [h=' + node.h.e + ']')
    elif n == 'Prism':
        emit(2, 0, 'Prism.z0'); emit(2, float(node.h.v), 'Prism.z1 [h=' + node.h.e + ']')
        pts = node.pts
        for i in range(len(pts)):
            (ax_, ay_), (bx_, by_) = pts[i], pts[(i + 1) % len(pts)]
            if ax_.v == bx_.v: emit(0, float(ax_.v), f'Prism.edge x=[{ax_.e}]')
            if ay_.v == by_.v: emit(1, float(ay_.v), f'Prism.edge y=[{ay_.e}]')
    elif n == 'Revolve':
        for (r, z) in node.pts: emit(2, float(z.v), f'Revolve.z [{z.e}]')

def audit(tree, tol=Fr(1, 10**6), name=''):
    out = []; collect(tree, [], out)
    res = []; exact_pairs = 0
    for ax in range(3):
        vs = sorted((v, tag, p) for (a, v, tag, p) in out if a == ax)
        for i in range(len(vs) - 1):
            d = vs[i + 1][0] - vs[i][0]
            if d == 0: exact_pairs += 1
            elif d < tol: res.append((ax, float(vs[i][0]), float(d), vs[i][1], vs[i + 1][1]))
    return res, exact_pairs, len(out)

if __name__ == '__main__':
    import model as M
    names = sys.argv[1:] or list(M.PARTS)
    for n in names:
        r, ex, tot = audit(M.PARTS[n].tree)
        print(f"{n:16s} planes={tot:4d} exact-coincident pairs={ex:3d}  NEAR-coincident (0<gap<1e-6): {len(r)}")
        for ax, v, d, t1, t2 in r[:12]: print(f"    {'xyz'[ax]}={v:.6f} gap={d:.3e}\n       {t1}\n       {t2}")
