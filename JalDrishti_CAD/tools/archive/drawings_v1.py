"""drawings.py - renders (front/side/iso), exploded view and dimensioned technical drawing sheets, all generated
from the same CAD model (meshes + parameters)."""
import os, sys, threading, math
sys.path.insert(0, os.path.dirname(__file__))
threading.stack_size(1024 * 1024 * 1024)
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle, Circle
from jd_cad import *
import model as M
import render as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'docs'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(OUT, 'renders'), exist_ok=True)
V = lambda x: lit(x).v
COL = {'base': (0.93, 0.93, 0.95), 'frame_lower': (0.93, 0.93, 0.95), 'frame_upper': (0.93, 0.93, 0.95), 'funnel': (0.97, 0.97, 0.98),
       'sensor_mount': (0.12, 0.33, 0.85), 'drain_tube': (0.12, 0.33, 0.85), 'reservoir_ring': (0.12, 0.33, 0.85),
       'electronics_box': (0.35, 0.37, 0.40), 'electronics_lid': (0.55, 0.57, 0.60), 'reservoir_jar': (0.65, 0.82, 0.95)}
EXPL = {'base': (0, 0, 0), 'frame_lower': (0, 0, 25), 'frame_upper': (0, 0, 70), 'sensor_mount': (0, 0, -45), 'funnel': (0, 0, 120),
        'drain_tube': (0, 0, -30), 'reservoir_ring': (0, 0, 18), 'reservoir_jar': (110, 0, 45), 'electronics_box': (0, 0, 0), 'electronics_lid': (0, 0, 40)}
_cache = {}
def lmesh(n):
    if n not in _cache: _cache[n] = to_mesh(M.PARTS[n].tree.polys())[:2]
    return _cache[n]
def items(names, explode=0.0, jar_alpha=0.28):
    out = []
    for n in names:
        Vv, T = lmesh(n); o = np.array([V(x) for x in M.PARTS[n].place]) + explode * np.array(EXPL[n], float)
        out.append((Vv + o, T, COL[n], jar_alpha if n == 'reservoir_jar' else 1.0, n != 'reservoir_jar'))
    return out
STATION = ['base', 'frame_lower', 'frame_upper', 'sensor_mount', 'funnel', 'drain_tube', 'reservoir_ring', 'reservoir_jar']

def dim(ax, p0, p1, text, off=0.0, horiz=True, fs=8, color='k'):
    (x0, y0), (x1, y1) = p0, p1
    if horiz:
        y = y0 + off; ax.plot([x0, x0], [y0, y], color=color, lw=0.5); ax.plot([x1, x1], [y1, y], color=color, lw=0.5)
        ax.annotate('', xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle='<->', lw=0.8, color=color, shrinkA=0, shrinkB=0))
        ax.text((x0 + x1) / 2, y + (3 if off >= 0 else -3), text, ha='center', va='bottom' if off >= 0 else 'top', fontsize=fs, color=color, backgroundcolor='white')
    else:
        x = x0 + off; ax.plot([x0, x], [y0, y0], color=color, lw=0.5); ax.plot([x1, x], [y1, y1], color=color, lw=0.5)
        ax.annotate('', xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle='<->', lw=0.8, color=color, shrinkA=0, shrinkB=0))
        ax.text(x + (-3 if off < 0 else 3), (y0 + y1) / 2, text, ha='right' if off < 0 else 'left', va='center', fontsize=fs, rotation=90, color=color, backgroundcolor='white')

def leader(ax, xy, txt_xy, text, fs=7.5):
    ax.annotate(text, xy=xy, xytext=txt_xy, fontsize=fs, arrowprops=dict(arrowstyle='-', lw=0.6), ha='left', va='center',
                bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='0.5', lw=0.5))

def sheet_assembly():
    fig = plt.figure(figsize=(16.54, 11.69), dpi=110)     # A3 landscape
    its = items(STATION, 0.0, 0.25)
    gray = [(Vv, T, (0.80, 0.83, 0.88) if n != 'reservoir_jar' else (0.7, 0.85, 0.95), a, c) for (Vv, T, _, a, c), n in zip(its, STATION)]
    ax = fig.add_axes([0.03, 0.08, 0.40, 0.84]); R.draw_scene(ax, gray, 'front', light=(0.2, -0.8, 0.5)); ax.set_title('FRONT VIEW (looking along +Y)', fontsize=11, fontweight='bold')
    xs0, xs1 = -90, 90; zt = V(M.station_h)
    dim(ax, (xs0, 0), (xs1, 0), f"{V(M.base_l):.0f}", off=-22)
    dim(ax, (xs1, 0), (xs1, zt), f"{zt:.0f} overall", off=34, horiz=False)
    dim(ax, (V(M.res_cx) + V(M.res_od) / 2, V(M.base_t)), (V(M.res_cx) + V(M.res_od) / 2, V(M.base_t) + V(M.res_h)), f"{V(M.res_h):.0f} jar", off=10, horiz=False)
    xf = V(M.x_f); rfun = V(M.funnel_r)
    dim(ax, (xf - rfun, zt), (xf + rfun, zt), f"Ø{V(M.funnel_d):.0f} collection", off=14)
    dim(ax, (V(M.res_cx) - V(M.res_od) / 2, V(M.base_t) + V(M.res_h)), (V(M.res_cx) + V(M.res_od) / 2, V(M.base_t) + V(M.res_h)), f"Ø{V(M.res_od):.0f}", off=-14 - 14)
    dim(ax, (V(M.col_x0), V(M.arm_b)), (V(M.col_x0), V(M.arm_top)), f"arm {V(M.arm_t):.0f}", off=-30, horiz=False)
    dim(ax, (V(M.x_s), V(M.zf0)), (xf, V(M.zf0)), f"{xf - V(M.x_s):.0f}  sensor axis -> funnel/drain axis", off=-30 + 0)
    ax.axvline(V(M.x_s), color='r', lw=0.6, ls='-.'); ax.axvline(xf, color='b', lw=0.6, ls='-.'); ax.axvline(V(M.res_cx), color='g', lw=0.6, ls='-.')
    ax.text(V(M.x_s), -8, 'sensor axis', color='r', fontsize=7, ha='center'); ax.text(xf, -8, 'drain axis', color='b', fontsize=7, ha='center'); ax.text(V(M.res_cx), -8, 'jar axis', color='g', fontsize=7, ha='center')
    leader(ax, (V(M.x_s), V(M.zf0)), (-85, 225), f"HC-SR04 face z={V(M.zf0):.0f} (adj. {V(M.zf_min):.0f}-{V(M.zf_min) + V(M.detent) * (V(M.n_detent) - 1):.0f} in {V(M.detent):.0f} mm steps)\ntransducers face DOWN")
    leader(ax, (xf, V(M.drain_z0)), (95, 120), f"drain tip z={V(M.drain_z0):.0f}")
    leader(ax, (V(M.res_cx) + 50, V(M.base_t) + V(M.ring_h)), (100, 14), f"retaining ring h={V(M.ring_h):.0f}")
    ax.set_xlim(-120, 160)
    ax2 = fig.add_axes([0.46, 0.08, 0.25, 0.84]); R.draw_scene(ax2, gray, 'side', light=(0.8, -0.2, 0.5)); ax2.set_title('SIDE VIEW (looking along -X)', fontsize=11, fontweight='bold')
    dim(ax2, (-V(M.base_w) / 2, 0), (V(M.base_w) / 2, 0), f"{V(M.base_w):.0f}", off=-22)
    dim(ax2, (-V(M.col_w) / 2, V(M.arm_b) - 12), (V(M.col_w) / 2, V(M.arm_b) - 12), f"{V(M.col_w):.0f} column / arm width", off=0)
    dim(ax2, (V(M.base_w) / 2, 0), (V(M.base_w) / 2, zt), f"{zt:.0f}", off=14, horiz=False)
    ax2.set_xlim(-110, 110)
    ax3 = fig.add_axes([0.72, 0.42, 0.26, 0.5]); R.draw_scene(ax3, gray, 'top', light=(0.2, -0.3, 1)); ax3.set_title('TOP VIEW', fontsize=11, fontweight='bold')
    dim(ax3, (-90, -80), (90, -80), f"{V(M.base_l):.0f}", off=-12); dim(ax3, (90, -80), (90, 80), f"{V(M.base_w):.0f}", off=10, horiz=False)
    ax3.plot([V(M.res_cx)], [0], 'g+', ms=10); ax3.plot([V(M.x_s)], [0], 'r+', ms=10); ax3.plot([xf], [0], 'b+', ms=10)
    t = fig.add_axes([0.72, 0.06, 0.26, 0.32]); t.axis('off')
    rows = [('PROJECT', 'JalDrishti Smart Rainfall Station'), ('SHEET', '1 / 2  -  General arrangement'), ('UNITS', 'millimetres, 1st-angle style views, NOT TO SCALE'),
            ('MATERIAL', 'PETG (printed), clear jar off-the-shelf'), ('GENERAL TOL.', f'press fits {V(M.clr_press):.2f}/side, slide fits {V(M.clr_slide):.2f}/side'),
            ('SOURCE', 'scad/params.scad  (all dimensions parametric)'), ('NOTE 1', 'Sensor beam axis is deliberately offset from the funnel drain:\nfalling water never crosses the acoustic path.'),
            ('NOTE 2', 'Funnel top rim is the 120 mm collection diameter (A_f).')]
    y = 0.98
    for k, v in rows:
        t.text(0.0, y, k, fontsize=8, fontweight='bold', va='top'); t.text(0.28, y, v, fontsize=8, va='top'); y -= 0.12 if '\n' not in v else 0.2
    t.add_patch(Rectangle((0, 0), 1, 1, fill=False, lw=1.2)); t.set_xlim(0, 1); t.set_ylim(0, 1)
    fig.text(0.5, 0.965, 'JalDrishti - GENERAL ARRANGEMENT (dimensioned)', ha='center', fontsize=15, fontweight='bold')
    fig.savefig(os.path.join(OUT, 'technical_drawing_sheet1.png'), facecolor='white'); fig.savefig(os.path.join(OUT, 'technical_drawing_sheet1.pdf'), facecolor='white'); plt.close(fig)

def sheet_details():
    fig = plt.figure(figsize=(16.54, 11.69), dpi=110)
    # (a) funnel half section from the revolve profile
    ax = fig.add_axes([0.04, 0.50, 0.44, 0.42]); prof = [(V(a), V(b)) for a, b in M.make_funnel().cs[0].c.pts]
    ax.add_patch(MPoly(prof, closed=True, fc='0.85', ec='k', lw=1)); ax.add_patch(MPoly([(-x, z) for x, z in prof], closed=True, fc='0.85', ec='k', lw=1))
    ax.plot([0, 0], [-6, V(M.funnel_h) + 6], 'k-.', lw=0.5); ax.set_aspect('equal'); ax.set_xlim(-75, 75); ax.set_ylim(-14, 135); ax.axis('off')
    ax.set_title('A  FUNNEL - section (printed rim-down)', fontsize=10, fontweight='bold')
    dim(ax, (-V(M.funnel_r), V(M.funnel_h)), (V(M.funnel_r), V(M.funnel_h)), f"Ø{V(M.funnel_d):.0f} (A_f)", off=7)
    dim(ax, (V(M.spout_r), -2), (-V(M.spout_r), -2), f"Ø{2 * V(M.spout_r):.0f} spout", off=-7)
    dim(ax, (V(M.funnel_r) + V(M.tw) + 2, 0), (V(M.funnel_r) + V(M.tw) + 2, V(M.funnel_h)), f"{V(M.funnel_h):.0f}", off=9, horiz=False)
    dim(ax, (-V(M.neck_r), V(M.spout_len)), (V(M.neck_r), V(M.spout_len)), f"Ø{2 * V(M.neck_r):.0f} seat on arm", off=-14 - 20)
    leader(ax, (V(M.bore_r), 20), (30, 20), f"bore Ø{2 * V(M.bore_r):.0f}"); leader(ax, (-50, 100), (-72, 120), f"wall {V(M.tw):.1f}, cone {math.degrees(math.atan(V(M.cone_slope))):.1f} deg")
    # (b) snap tenon/pocket detail (section in XZ)
    ax = fig.add_axes([0.52, 0.50, 0.45, 0.42]); tx = V(M.tenon_x) / 2; L = V(M.tenon_len)
    pk = V(M.clr_press)
    ax.add_patch(Rectangle((-tx - pk - 4.8, 0), 4.8, L + 6, fc='0.80', ec='k')); ax.add_patch(Rectangle((tx + pk, 0), 4.8, L + 6, fc='0.80', ec='k'))
    ax.add_patch(Rectangle((-tx, 1), 2 * tx, L, fc='0.62', ec='k', lw=1))
    z0 = V(M.hook_z0) + 1
    for s in (1, -1):
        pts = [(s * (tx - 0.2), z0), (s * tx, z0), (s * (tx + V(M.hook_h)), z0 + V(M.hook_lead)), (s * (tx + V(M.hook_h)), z0 + V(M.hook_lead) + V(M.hook_flat)), (s * tx, z0 + V(M.hook_total)), (s * (tx - 0.2), z0 + V(M.hook_total))]
        ax.add_patch(MPoly(pts, closed=True, fc='tab:blue', ec='k'))
        ax.add_patch(Rectangle((s * (tx - V(M.tongue_t) - V(M.tongue_gap)) - (0 if s > 0 else -(V(M.tongue_gap))) , 1), 0, 0))
        ax.add_patch(Rectangle((min(s * (tx - V(M.tongue_t) - V(M.tongue_gap)), s * (tx - V(M.tongue_t))), 1), V(M.tongue_gap), V(M.tongue_len), fc='white', ec='0.3', ls='--', lw=0.6))
    ax.set_aspect('equal'); ax.set_xlim(-16, 16); ax.set_ylim(-4, L + 12); ax.axis('off'); ax.set_title('B  SNAP-IN TENON in POCKET (section; same joint at base and column mid-joint)', fontsize=10, fontweight='bold')
    dim(ax, (-tx, L + 1), (tx, L + 1), f"{V(M.tenon_x):.0f} tenon", off=4); dim(ax, (tx + pk + 4.8, 1), (tx + pk + 4.8, L + 1), f"{L:.0f} long", off=2, horiz=False)
    leader(ax, (tx + V(M.hook_h) * 0.7, z0 + 3), (10.5, z0 + 14), f"hook {V(M.hook_h):.1f} h, {V(M.hook_lead):.0f} lead-in")
    leader(ax, (tx - 1.2, 18), (8, 24), f"tongue {V(M.tongue_t):.1f} x {V(M.tongue_len):.0f}")
    leader(ax, (tx + pk / 2, 30), (9.5, 33), f"collar +{V(M.rib_h):.2f}/side (crush)")
    # (c) sensor holder
    Vv, T = lmesh('sensor_mount'); o = np.array([-V(M.x_s), 0, -V(M.zf0)])
    it = [(Vv + o, T, (0.30, 0.50, 0.90), 1.0, True)]
    ax = fig.add_axes([0.04, 0.06, 0.20, 0.38]); R.draw_scene(ax, it, 'front'); ax.set_title('C  SENSOR HOLDER front\n(face plane z=0)', fontsize=9, fontweight='bold')
    ax.plot([-20, 40], [0, 0], 'r-', lw=0.8); ax.text(-20, 3, 'transducer face plane (beam goes DOWN)', fontsize=6.5, color='r')
    dim(ax, (-V(M.cup_ox) / 2, 0), (V(M.cup_ox) / 2, 0), f"{V(M.cup_ox):.1f}", off=-8)
    dim(ax, (V(M.x_bar) - V(M.x_s) + V(M.bar_t) / 2 + 3, 0), (V(M.x_bar) - V(M.x_s) + V(M.bar_t) / 2 + 3, V(M.bar_top)), f"{V(M.bar_top):.0f} bar", off=2, horiz=False)
    dim(ax, (-V(M.cup_ox) / 2 - 3, V(M.cup_skirt)), (-V(M.cup_ox) / 2 - 3, V(M.cup_top)), f"{V(M.cup_top) - V(M.cup_skirt):.0f}", off=-2, horiz=False)
    ax = fig.add_axes([0.27, 0.06, 0.20, 0.38]); R.draw_scene(ax, it, 'side'); ax.set_title('C  SENSOR HOLDER side', fontsize=9, fontweight='bold')
    dim(ax, (-V(M.cup_oy) / 2, 0), (V(M.cup_oy) / 2, 0), f"{V(M.cup_oy):.1f}", off=-8); ax.plot([-V(M.us_xdcr_pitch) / 2], [0], 'ko', ms=3); ax.plot([V(M.us_xdcr_pitch) / 2], [0], 'ko', ms=3)
    ax.text(0, -16, f"transducer pitch {V(M.us_xdcr_pitch):.0f}, cans Ø{V(M.us_xdcr_d):.0f} in Ø{V(M.us_xdcr_d) + 1:.0f} teardrop holes", ha='center', fontsize=6.5)
    # (d) reservoir ring + jar section
    ax = fig.add_axes([0.52, 0.06, 0.20, 0.38]); rp = [(V(a), V(b)) for a, b in M.make_ring().cs[0].pts]
    ax.add_patch(MPoly(rp, closed=True, fc='tab:blue', ec='k')); ax.add_patch(MPoly([(-x, z) for x, z in rp], closed=True, fc='tab:blue', ec='k'))
    jo = V(M.res_od) / 2; ax.add_patch(Rectangle((-jo, 0), 2 * jo, 40, fc=(0.7, 0.85, 0.95), ec='k', alpha=0.5)); ax.add_patch(Rectangle((-jo + V(M.res_wall), V(M.res_floor)), 2 * (jo - V(M.res_wall)), 40, fc='white', ec='none'))
    ax.add_patch(Rectangle((-70, -V(M.groove_d) - 1), 140, V(M.groove_d) + 1 - 0.0, fc='0.85', ec='k', zorder=0)); ax.set_aspect('equal'); ax.set_xlim(-70, 70); ax.set_ylim(-14, 48); ax.axis('off')
    ax.set_title('D/E  RING + JAR (section, base groove below)', fontsize=9, fontweight='bold')
    dim(ax, (-V(M.ring_ri) - V(M.ring_wall), V(M.ring_h)), (V(M.ring_ri) + V(M.ring_wall), V(M.ring_h)), f"Ø{2 * (V(M.ring_ri) + V(M.ring_wall)):.0f} ring OD", off=4)
    dim(ax, (-V(M.res_od) / 2, 40), (V(M.res_od) / 2, 40), f"jar Ø{V(M.res_od):.0f}", off=4); dim(ax, (-V(M.ring_ri), -3), (V(M.ring_ri), -3), f"ring ID Ø{2 * V(M.ring_ri):.0f}", off=-3)
    # (e) arm detail: slot + pawl
    ax = fig.add_axes([0.75, 0.06, 0.22, 0.38]); ax.axis('off')
    ax.text(0, 0.98, 'F  KEY FIT / CLEARANCE DATA', fontsize=10, fontweight='bold', va='top')
    lines = [f"press-fit pockets        +{V(M.clr_press):.2f} /side  (+ {V(M.crush):.2f} crush ribs)", f"sliding / removable fits +{V(M.clr_slide):.2f} /side", f"snap tongue              {V(M.tongue_t):.1f} thick x {V(M.tongue_len):.0f} long (>= 2.4 for PETG)",
             f"snap strain (3tδ/2L²)    ~{100 * 3 * V(M.tongue_t) * V(M.hook_h) / (2 * V(M.tongue_len) ** 2):.2f} %  (limit used: 2 %)", f"hanger bar               {V(M.bar_w):.0f} x {V(M.bar_t):.0f} in slot {V(M.bar_w) + 0.5:.1f} x {V(M.bar_t) + 0.5:.1f}",
             f"detent pitch             {V(M.detent):.0f} mm, {V(M.n_detent):.0f} positions", f"lift clearance jar rim -> lowest transducer face: {V(M.zf_min) - (V(M.base_t) + V(M.res_h) + V(M.ring_h) + 1):.0f} mm",
             f"funnel spout hole        teardrop r={V(M.spout_r) + V(M.clr_press):.2f} (spout r={V(M.spout_r):.0f} + 3 ribs)", f"drain insert             r={V(M.drain_ro):.2f} into bore r={V(M.bore_r):.0f}"]
    y = 0.88
    for l in lines: ax.text(0, y, l, fontsize=7.8, family='monospace', va='top'); y -= 0.085
    fig.text(0.5, 0.965, 'JalDrishti - PART DETAILS (dimensioned)   Sheet 2 / 2', ha='center', fontsize=15, fontweight='bold')
    fig.savefig(os.path.join(OUT, 'technical_drawing_sheet2.png'), facecolor='white'); fig.savefig(os.path.join(OUT, 'technical_drawing_sheet2.pdf'), facecolor='white'); plt.close(fig)

def renders():
    rd = os.path.join(OUT, 'renders')
    its = items(STATION, 0.0)
    for v, t in (('front', 'Front view'), ('side', 'Side view'), ('iso', 'Isometric view')):
        R.render(its, v, os.path.join(rd, f'assembly_{v}.png'), title=f'JalDrishti station - {t}', size=(7, 9) if v != 'side' else (6, 9), dpi=140)
    R.render(items(STATION, 1.0), 'iso', os.path.join(OUT, 'exploded_view_iso.png'), title='JalDrishti - exploded assembly (snap-fit parts)', size=(9, 11), dpi=140)
    R.render(items(STATION, 1.0), 'front', os.path.join(OUT, 'exploded_view_front.png'), title='Exploded view - front', size=(8, 11), dpi=140)
    R.render(items(['electronics_box', 'electronics_lid'], 0.0), 'iso', os.path.join(rd, 'electronics_enclosure_iso.png'), title='Electronics enclosure (body + lid)', size=(9, 5), dpi=140)
    R.render(items(['electronics_box', 'electronics_lid'], 0.0), 'iso', os.path.join(rd, 'electronics_enclosure_exploded.png'), title='', size=(9, 5), dpi=140) if False else None
    # sensor-beam illustration: front view with the 15 deg cone and the falling stream
    fig, ax = plt.subplots(figsize=(7, 9), dpi=140)
    R.draw_scene(ax, [(a, b, (0.75, 0.78, 0.85) if n != 'reservoir_jar' else (0.7, 0.85, 0.95), al, c) for (a, b, _, al, c), n in zip(its, STATION)], 'front', light=(0.2, -0.8, 0.5))
    zf = V(M.zf0); xs = V(M.x_s); floor_top = V(M.base_t) + V(M.res_floor); half = math.radians(15); d = zf - floor_top
    ax.fill([xs - 8 - 0, xs + 8, xs + 8 + d * math.tan(half), xs - 8 - d * math.tan(half)], [zf, zf, zf - d, zf - d], color='tab:red', alpha=0.25, label='HC-SR04 beam (+/-15 deg)')
    ax.fill_between([V(M.x_f) - V(M.drain_id) / 2, V(M.x_f) + V(M.drain_id) / 2], floor_top + 20, V(M.drain_z0), color='tab:blue', alpha=0.6, label='falling water')
    ax.legend(loc='upper right', fontsize=8); ax.set_title('Beam vs. water stream (empty reservoir, nominal height)', fontsize=11, fontweight='bold')
    fig.savefig(os.path.join(rd, 'beam_clearance.png'), bbox_inches='tight', facecolor='white'); plt.close(fig)

def run():
    renders(); sheet_assembly(); sheet_details(); print('drawings done')
if __name__ == '__main__':
    th = threading.Thread(target=run); th.start(); th.join()
