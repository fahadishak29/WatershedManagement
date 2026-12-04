#!/usr/bin/env python3
"""verify_stl.py - check STL files (binary or ASCII): watertight/manifold, degenerate triangles, volume, bounding box vs the printer volume.
Usage:  python3 tools/verify_stl.py [folder]      (default: ./stl ; use ./stl_openscad after running export_all.sh)
Only needs numpy.  If a reference report (docs_stl_report.json) exists, volumes are compared with the Python-generated STLs."""
import sys, os, glob, json
import numpy as np

def read_stl(path):
    raw = open(path, 'rb').read()
    if raw[:5] == b'solid' and b'facet' in raw[:400]:
        vs = [tuple(map(float, l.split()[1:4])) for l in raw.decode().splitlines() if l.strip().startswith('vertex')]; tri = np.array(vs, float).reshape(-1, 3, 3)
    else:
        n = int(np.frombuffer(raw[80:84], '<u4')[0])
        tri = np.frombuffer(raw[84:84 + 50 * n], dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])['v'].astype(float)
    flat = tri.reshape(-1, 3); key = np.round(flat * 1e3).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return flat[first], inv.reshape(-1, 3)

def info(V, T):
    N = len(V); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); code = e[:, 0].astype(np.int64) * N + e[:, 1]; rc = e[:, 1].astype(np.int64) * N + e[:, 0]
    u, cnt = np.unique(code, return_counts=True); pos = np.clip(np.searchsorted(u, rc), 0, len(u) - 1); rev = np.where(u[pos] == rc, cnt[pos], 0)
    bad = int(((cnt[np.searchsorted(u, code)] != 1) | (rev != 1)).sum())
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    return dict(tris=len(T), bad_edges=bad, vol=float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6), degenerate=int((np.linalg.norm(np.cross(b - a, c - a), axis=1) < 1e-9).sum()),
                ext=V.max(0) - V.min(0), minz=float(V[:, 2].min()))

if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'stl')
    bed = np.array([220, 220, 250]); ok_all = True
    ref = {}
    rp = os.path.join(os.path.dirname(__file__), '..', 'docs_stl_report.json')
    if os.path.exists(rp): ref = {os.path.basename(v['file']): v for v in json.load(open(rp)).values()}
    for f in sorted(glob.glob(os.path.join(d, '*.stl'))):
        V, T = read_stl(f); i = info(V, T); fits = bool(np.all(i['ext'] <= bed)); good = i['bad_edges'] == 0 and i['degenerate'] == 0 and i['vol'] > 0
        extra = ''
        r = ref.get(os.path.basename(f))
        if r: extra = f"  vol vs reference {100 * (i['vol'] / 1000 - r['volume_cm3']) / r['volume_cm3']:+.1f}%"
        print(f"{os.path.basename(f):28s} watertight={'YES' if i['bad_edges'] == 0 else 'NO ('+str(i['bad_edges'])+' bad edges)'}  tris={i['tris']:6d}  vol={i['vol']/1000:7.2f} cm3  size={np.round(i['ext'],1)}  fits_bed={fits}{extra}")
        ok_all &= good and fits
    print('ALL OK' if ok_all else 'PROBLEMS FOUND')
