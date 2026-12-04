"""render.py - orthographic painter's-algorithm renderer for meshes (matplotlib)."""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

def cam_basis(c):
    c = np.array(c, float); c /= np.linalg.norm(c)
    up = np.array([0, 0, 1.0]); r = np.cross(up, c)
    if np.linalg.norm(r) < 1e-6: r = np.array([1.0, 0, 0])
    r /= np.linalg.norm(r); u = np.cross(c, r); return c, r, u

VIEWS = {'front': (0, -1, 0), 'side': (1, 0, 0), 'top': (0, 0, 1), 'iso': (1.0, -1.25, 0.8), 'iso2': (-1.0, -1.2, 0.7)}

def draw_scene(ax, items, view, light=(0.35, -0.5, 0.8), edge=False):
    c, r, u = cam_basis(VIEWS[view] if isinstance(view, str) else view)
    L = np.array(light, float); L /= np.linalg.norm(L)
    polys = []; cols = []; depth = []
    for V, T, rgb, alpha, cull in items:
        a, b, cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        n = np.cross(b - a, cc - a); ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1; n = n / ln[:, None]
        facing = n @ c
        keep = (facing > 0) if cull else np.ones(len(T), bool)
        shade = 0.38 + 0.62 * np.abs(n @ L) if not cull else 0.38 + 0.62 * np.clip(n @ L, 0, 1)
        tri = np.stack([a, b, cc], 1)[keep]
        sx = tri @ r; sy = tri @ u; pts = np.stack([sx, sy], -1)
        d = (tri.mean(1) @ c)
        base = np.array(rgb)[None, :] * shade[keep][:, None]
        polys.append(pts); cols.append(np.c_[np.clip(base, 0, 1), np.full(len(base), alpha)]); depth.append(d + (1e4 if alpha < 1 else 0))
    P = np.concatenate(polys); C = np.concatenate(cols); D = np.concatenate(depth); o = np.argsort(D)
    pc = PolyCollection(P[o], facecolors=C[o], edgecolors=(C[o][:, :3] * 0.9) if not edge else 'k', linewidths=0.15 if not edge else 0.3, antialiaseds=True)
    ax.add_collection(pc); ax.set_aspect('equal'); ax.autoscale_view(); ax.axis('off')

def render(items, view, path, title=None, size=(10, 8), dpi=150, **kw):
    fig, ax = plt.subplots(figsize=size, dpi=dpi); draw_scene(ax, items, view, **kw)
    if title: ax.set_title(title, fontsize=13, fontweight='bold')
    fig.savefig(path, bbox_inches='tight', facecolor='white'); plt.close(fig)
