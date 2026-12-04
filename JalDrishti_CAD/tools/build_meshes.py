import sys, time, threading, pickle
sys.path.insert(0,'.')
threading.stack_size(1024*1024*1024)
import numpy as np
from jd_cad import *
import model as M

def run(names):
    out = {}
    for n in names:
        pt = M.PARTS[n]; t=time.time()
        V,T,info = to_mesh(pt.tree.polys())
        print(f"{n:16s} wt={info['watertight']} bad={info['bad_edges']} dup={info.get('dup_directed')} deg={info.get('degenerate')} tris={info['tris']} vol={info['volume']/1000:.2f}cm3 bbox={np.round(info['bbox'][1]-info['bbox'][0],1)} {time.time()-t:.1f}s", flush=True)
        out[n]=(V,T,info)
    pickle.dump(out, open('/tmp/meshes_%s.pkl' % '_'.join(names)[:40],'wb'))
names = sys.argv[1:] or list(M.PARTS)
th = threading.Thread(target=run, args=(names,)); th.start(); th.join()
