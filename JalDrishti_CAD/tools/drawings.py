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
COL = {'frame_base': (0.93, 0.93, 0.95), 'frame_arm': (0.93, 0.93, 0.95), 'funnel': (0.97, 0.97, 0.98), 'sensor_holder': (0.12, 0.33, 0.85),
       'reservoir_jar': (0.65, 0.82, 0.95), 'pcb_module': (0.1, 0.55, 0.25), 'purchased_box': (0.35, 0.37, 0.40), 'frame_onepiece': (0.93, 0.93, 0.95)}
EXPL = {'frame_base': (0, 0, 0), 'frame_arm': (0, 0, 60), 'sensor_holder': (0, 0, -40), 'pcb_module': (0, 0, -40), 'funnel': (0, 0, 120), 'reservoir_jar': (110, 0, 45), 'purchased_box': (0, 0, 0), 'frame_onepiece': (0, 0, 0)}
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
STATION = ['frame_base', 'frame_arm', 'funnel', 'sensor_holder', 'pcb_module', 'reservoir_jar']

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
    fig = plt.figure(figsize=(16.54, 11.69), dpi=110)
    its = items(STATION, 0.0, 0.25)
    gray = [(Vv, T, (0.80, 0.83, 0.88) if n not in ('reservoir_jar', 'pcb_module') else ((0.7, 0.85, 0.95) if n == 'reservoir_jar' else (0.3, 0.65, 0.4)), a, c) for (Vv, T, _, a, c), n in zip(its, STATION)]
    ax = fig.add_axes([0.03, 0.08, 0.40, 0.84]); R.draw_scene(ax, gray, 'front', light=(0.2, -0.8, 0.5)); ax.set_title('FRONT VIEW (looking along +Y)', fontsize=11, fontweight='bold')
    zt = V(M.station_h); xf = V(M.x_f); xs = V(M.x_s); cx = V(M.res_cx); rim = V(M.base_t) + V(M.res_h)
    dim(ax, (-90, 0), (90, 0), f"{V(M.base_l):.0f}", off=-22)
    dim(ax, (xf + V(M.funnel_r), 0), (xf + V(M.funnel_r), zt), f"{zt:.0f} overall", off=12, horiz=False)
    dim(ax, (xf - V(M.funnel_r), zt), (xf + V(M.funnel_r), zt), f"Ø{V(M.funnel_d):.0f} collection (A_f)", off=14)
    dim(ax, (cx - V(M.res_od) / 2, rim), (cx + V(M.res_od) / 2, rim), f"Ø{V(M.res_od):.0f} jar", off=-16)
    dim(ax, (cx + V(M.res_od) / 2, V(M.base_t)), (cx + V(M.res_od) / 2, rim), f"{V(M.res_h):.0f}", off=8, horiz=False)
    dim(ax, (cx, V(M.zf0) - 24), (xf, V(M.zf0) - 24), f"{V(M.e_o):.0f}  sensor axis -> drain axis", off=0)
    dim(ax, (V(M.col_x0), V(M.arm_b)), (V(M.col_x0), V(M.arm_top)), f"arm {V(M.arm_t):.0f}", off=-12, horiz=False)
    for xx, col, lab in ((cx, 'g', 'jar + sensor axis'), (xf, 'b', 'drain axis')):
        ax.axvline(xx, color=col, lw=0.6, ls='-.'); ax.text(xx, -8, lab, color=col, fontsize=7, ha='center')
    leader(ax, (xs, V(M.zf0)), (-95, 175), f"HC-SR04 face z={V(M.zf0):.0f} (detents {V(M.zf_min):.0f}-{V(M.zf_min) + V(M.detent) * (V(M.n_detent) - 1):.0f}, {V(M.detent):.0f} mm)\ntransducers face DOWN, on the jar axis")
    leader(ax, (xf, V(M.tip_z)), (96, 115), f"drain tip z={V(M.tip_z):.0f} (integral with funnel)")
    leader(ax, (cx + V(M.ring_ri) + 2, V(M.base_t) + V(M.ring_h) / 2), (96, 40), f"integral jar seat h={V(M.ring_h):.0f}")
    leader(ax, (V(M.col_cx), V(M.z_joint)), (-118, 150), f"snap joint z={V(M.z_joint):.0f}"); ax.set_xlim(-125, 165)
    ax2 = fig.add_axes([0.46, 0.08, 0.25, 0.84]); R.draw_scene(ax2, gray, 'side', light=(0.8, -0.2, 0.5)); ax2.set_title('SIDE VIEW (looking along -X)', fontsize=11, fontweight='bold')
    dim(ax2, (-V(M.base_w) / 2, 0), (V(M.base_w) / 2, 0), f"{V(M.base_w):.0f}", off=-22); dim(ax2, (V(M.base_w) / 2, 0), (V(M.base_w) / 2, zt), f"{zt:.0f}", off=14, horiz=False)
    dim(ax2, (-V(M.arm_w) / 2, V(M.arm_b) - 14), (V(M.arm_w) / 2, V(M.arm_b) - 14), f"{V(M.arm_w):.0f} arm width", off=0); ax2.set_xlim(-110, 110)
    ax3 = fig.add_axes([0.72, 0.42, 0.26, 0.5]); R.draw_scene(ax3, gray, 'top', light=(0.2, -0.3, 1)); ax3.set_title('TOP VIEW', fontsize=11, fontweight='bold')
    dim(ax3, (-90, -80), (90, -80), f"{V(M.base_l):.0f}", off=-12); dim(ax3, (90, -80), (90, 80), f"{V(M.base_w):.0f}", off=10, horiz=False)
    ax3.plot([cx], [0], 'g+', ms=10); ax3.plot([xf], [0], 'b+', ms=10)
    t = fig.add_axes([0.72, 0.06, 0.26, 0.32]); t.axis('off')
    rows = [('PROJECT', 'JalDrishti Smart Rainfall Station  (rev. 2)'), ('SHEET', '1 / 2  -  General arrangement'), ('UNITS', 'millimetres, NOT TO SCALE'),
            ('PRINTED PARTS', '4 : frame_base, frame_arm, funnel, sensor_holder'), ('MATERIAL', 'PETG; clear jar and electronics box purchased'), ('GENERAL TOL.', f'press {V(M.clr_press):.2f}/side, slide {V(M.clr_slide):.2f}/side'),
            ('RAINFALL', 'R = (A_r / A_f) x delta_h = %.4f x delta_h' % (V(M.res_id) ** 2 / V(M.funnel_d) ** 2)), ('NOTE', 'Sensor beam axis = jar axis; drain stream is %d mm off-axis.' % V(M.e_o))]
    y = 0.98
    for k, v in rows: t.text(0.0, y, k, fontsize=8, fontweight='bold', va='top'); t.text(0.30, y, v, fontsize=8, va='top'); y -= 0.12
    t.add_patch(Rectangle((0, 0), 1, 1, fill=False, lw=1.2)); t.set_xlim(0, 1); t.set_ylim(0, 1)
    fig.text(0.5, 0.965, 'JalDrishti - GENERAL ARRANGEMENT (dimensioned)', ha='center', fontsize=15, fontweight='bold')
    fig.savefig(os.path.join(OUT, 'technical_drawing_sheet1.png'), facecolor='white'); fig.savefig(os.path.join(OUT, 'technical_drawing_sheet1.pdf'), facecolor='white'); plt.close(fig)

def sheet_details():
    fig = plt.figure(figsize=(16.54, 11.69), dpi=110)
    ax = fig.add_axes([0.04, 0.46, 0.34, 0.46]); prof = [(V(a), V(b)) for a, b in M.make_funnel().cs[0].c.pts]
    ax.add_patch(MPoly(prof, closed=True, fc='0.85', ec='k', lw=1)); ax.add_patch(MPoly([(-x, z) for x, z in prof], closed=True, fc='0.85', ec='k', lw=1))
    ax.plot([0, 0], [-6, V(M.funnel_h) + 6], 'k-.', lw=0.5); ax.set_aspect('equal'); ax.set_xlim(-80, 80); ax.set_ylim(-14, V(M.funnel_h) + 16); ax.axis('off')
    ax.set_title('A  FUNNEL + INTEGRATED DRAIN - section (printed rim-down)', fontsize=10, fontweight='bold')
    dim(ax, (-V(M.funnel_r), V(M.funnel_h)), (V(M.funnel_r), V(M.funnel_h)), f"Ø{V(M.funnel_d):.0f} (A_f)", off=7)
    dim(ax, (V(M.funnel_r) + V(M.tw) + 2, 0), (V(M.funnel_r) + V(M.tw) + 2, V(M.funnel_h)), f"{V(M.funnel_h):.0f}", off=9, horiz=False)
    dim(ax, (-V(M.tube_r), -2), (V(M.tube_r), -2), f"Ø{2 * V(M.tube_r):.1f} drain", off=-8); dim(ax, (-V(M.neck_r), V(M.spout_len)), (V(M.neck_r), V(M.spout_len)), f"Ø{2 * V(M.neck_r):.0f} seat on arm", off=-16)
    leader(ax, (V(M.bore_r), 40), (28, 40), f"bore Ø{2 * V(M.bore_r):.1f}"); leader(ax, (V(M.spout_r), V(M.spout_len) - 15), (28, V(M.spout_len) - 25), f"Ø{2 * V(M.spout_r):.0f} in arm socket + 3 crush ribs")
    ax = fig.add_axes([0.42, 0.46, 0.27, 0.46]); tx = V(M.tenon_x) / 2; L = V(M.tenon_len); pk = V(M.clr_press)
    ax.add_patch(Rectangle((-tx - pk - 4.8, 0), 4.8, L + 6, fc='0.80', ec='k')); ax.add_patch(Rectangle((tx + pk, 0), 4.8, L + 6, fc='0.80', ec='k')); ax.add_patch(Rectangle((-tx, 1), 2 * tx, L, fc='0.62', ec='k', lw=1))
    z0 = V(M.hook_z0) + 1
    for s_ in (1, -1):
        pts = [(s_ * (tx - 0.2), z0), (s_ * tx, z0), (s_ * (tx + V(M.hook_h)), z0 + V(M.hook_lead)), (s_ * (tx + V(M.hook_h)), z0 + V(M.hook_lead) + V(M.hook_flat)), (s_ * tx, z0 + V(M.hook_total)), (s_ * (tx - 0.2), z0 + V(M.hook_total))]
        ax.add_patch(MPoly(pts, closed=True, fc='tab:blue', ec='k'))
        ax.add_patch(Rectangle((min(s_ * (tx - V(M.tongue_t) - V(M.tongue_gap)), s_ * (tx - V(M.tongue_t))), 1), V(M.tongue_gap), V(M.tongue_len), fc='white', ec='0.3', ls='--', lw=0.6))
    ax.set_aspect('equal'); ax.set_xlim(-16, 16); ax.set_ylim(-4, L + 12); ax.axis('off'); ax.set_title('B  SNAP-IN TENON in POCKET (section) - frame_arm into frame_base', fontsize=10, fontweight='bold')
    dim(ax, (-tx, L + 1), (tx, L + 1), f"{V(M.tenon_x):.0f}", off=4); dim(ax, (tx + pk + 4.8, 1), (tx + pk + 4.8, L + 1), f"{L:.0f}", off=2, horiz=False)
    leader(ax, (tx + V(M.hook_h) * 0.7, z0 + 3), (10.5, z0 + 14), f"hook {V(M.hook_h):.1f} h"); leader(ax, (tx - 1.2, 18), (8, 24), f"tongue {V(M.tongue_t):.1f} x {V(M.tongue_len):.0f}")
    Vv, T = lmesh('sensor_holder'); o = np.array([-V(M.x_s), 0, -V(M.zf0)]); it = [(Vv + o, T, (0.30, 0.50, 0.90), 1.0, True)]
    ax = fig.add_axes([0.72, 0.46, 0.14, 0.46]); R.draw_scene(ax, it, 'front'); ax.set_title('C  SENSOR HOLDER front', fontsize=9, fontweight='bold')
    ax.plot([-40, 30], [0, 0], 'r-', lw=0.8); ax.text(-40, 3, 'face plane, beam DOWN', fontsize=6.5, color='r')
    dim(ax, (-V(M.cup_ox) / 2, 0), (V(M.cup_ox) / 2, 0), f"{V(M.cup_ox):.1f}", off=-8); dim(ax, (-V(M.cup_ox) / 2 - 14, V(M.cup_skirt)), (-V(M.cup_ox) / 2 - 14, V(M.bar_top)), f"{V(M.bar_top):.0f} bar", off=0, horiz=False)
    ax = fig.add_axes([0.86, 0.46, 0.12, 0.46]); R.draw_scene(ax, it, 'side'); ax.set_title('C  side', fontsize=9, fontweight='bold'); dim(ax, (-V(M.cup_oy) / 2, 0), (V(M.cup_oy) / 2, 0), f"{V(M.cup_oy):.1f}", off=-8)
    ax = fig.add_axes([0.04, 0.06, 0.30, 0.34]); jo = V(M.res_od) / 2; ro = V(M.ring_ri) + V(M.ring_wall)
    ax.add_patch(Rectangle((-ro - 12, -V(M.base_t)), 2 * ro + 24, V(M.base_t), fc='0.85', ec='k')); ax.add_patch(Rectangle((-ro, 0), V(M.ring_wall), V(M.ring_h), fc='0.85', ec='k')); ax.add_patch(Rectangle((V(M.ring_ri), 0), V(M.ring_wall), V(M.ring_h), fc='0.85', ec='k'))
    ax.add_patch(Rectangle((-jo, 0), 2 * jo, 40, fc=(0.7, 0.85, 0.95), ec='k', alpha=0.5)); ax.add_patch(Rectangle((-jo + V(M.res_wall), V(M.res_floor)), 2 * (jo - V(M.res_wall)), 40, fc='white', ec='none'))
    ax.set_aspect('equal'); ax.set_xlim(-ro - 14, ro + 14); ax.set_ylim(-14, 48); ax.axis('off'); ax.set_title('D  INTEGRAL RESERVOIR SEAT + JAR (section)', fontsize=9, fontweight='bold')
    dim(ax, (-ro, V(M.ring_h)), (ro, V(M.ring_h)), f"seat OD {2 * ro:.0f}", off=5); dim(ax, (-V(M.ring_ri), 2), (V(M.ring_ri), 2), f"seat ID Ø{2 * V(M.ring_ri):.0f}", off=-0); dim(ax, (-jo, 40), (jo, 40), f"jar Ø{V(M.res_od):.0f}", off=4)
    ax = fig.add_axes([0.40, 0.06, 0.58, 0.34]); ax.axis('off'); ax.text(0, 0.98, 'E  KEY FIT / CLEARANCE DATA', fontsize=10, fontweight='bold', va='top')
    lines = [f"press-fit pockets        +{V(M.clr_press):.2f} /side  (+ {V(M.crush):.2f} crush ribs)", f"sliding / removable fits +{V(M.clr_slide):.2f} /side", f"snap tongue (joint)      {V(M.tongue_t):.1f} thick x {V(M.tongue_len):.0f} long, w {V(M.tongue_w):.0f}",
             f"detent pawl              {V(M.pawl_t):.1f} thick x {V(M.arm_t) - V(M.pawl_base):.0f} long, w {V(M.pawl_w):.0f};  {V(M.n_detent):.0f} detents x {V(M.detent):.0f} mm", f"hanger bar               {V(M.bar_w):.0f} x {V(M.bar_t):.0f} in slot {V(M.bar_w) + 0.5:.1f} x {V(M.bar_t) + 0.5:.1f}",
             f"jar lift to leave seat   {V(M.jar_lift):.0f} mm;  lifted rim -> lowest transducer face {V(M.lift_clear):.0f} mm", f"funnel spout hole        teardrop r={V(M.spout_r) + V(M.clr_press):.2f} (spout r={V(M.spout_r):.0f} + 3 ribs)",
             f"PCB retention            2 flexing tongues (+Y wall) + 2 rigid lips (-Y wall), lip {V(M.lip_in):.1f}", f"rainfall                 R = (A_r/A_f) x delta_h = {V(M.res_id) ** 2 / V(M.funnel_d) ** 2:.4f} x delta_h"]
    y = 0.88
    for l in lines: ax.text(0, y, l, fontsize=8.2, family='monospace', va='top'); y -= 0.095
    fig.text(0.5, 0.965, 'JalDrishti - PART DETAILS (dimensioned)   Sheet 2 / 2', ha='center', fontsize=15, fontweight='bold')
    fig.savefig(os.path.join(OUT, 'technical_drawing_sheet2.png'), facecolor='white'); fig.savefig(os.path.join(OUT, 'technical_drawing_sheet2.pdf'), facecolor='white'); plt.close(fig)

def print_layout():
    import json
    rep = json.load(open(os.path.join(ROOT, 'docs_stl_report.json')))
    fig, axs = plt.subplots(1, 4, figsize=(18, 5.2), dpi=120)
    for ax, n, title in zip(axs, ('frame_base', 'frame_arm', 'funnel', 'sensor_holder'), ('01 frame_base (upright)', '02 frame_arm (on its side)', '03 funnel (rim down)', '04 sensor_holder (on its end)')):
        Vv, T = read_stl(os.path.join(ROOT, rep[n]['file'])); R.draw_scene(ax, [(Vv, T, (0.3, 0.5, 0.9), 1, True)], (1.0, -1.25, 0.8))
        e = rep[n]['extent']; ax.set_title(f"{title}\n{e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm  (bed {V(M.bed_x):.0f}x{V(M.bed_y):.0f}x{V(M.bed_z):.0f})", fontsize=9, fontweight='bold')
    fig.suptitle('Printed parts in print orientation (as exported)', fontweight='bold'); fig.savefig(os.path.join(OUT, 'print_layout.png'), bbox_inches='tight', facecolor='white'); plt.close(fig)

def sensor_layout_figure():
    import sensor_study as S
    floor_top = V(M.base_t) + V(M.res_floor); R_ = V(M.res_id) / 2; rs = V(M.bore_r)
    cases = [('v1 layout: sensor 22 mm off the jar axis', -22, 0, 'y', (42, 0), 150, 138.0), ('v2 layout: sensor on the jar axis, line along the arm', 0, 0, 'x', (V(M.e_o), 0), V(M.zf0), V(M.zf0) - floor_top)]
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.6), dpi=120)
    for ax, (name, sx, sy, line, st, zf, dE) in zip(axs, cases):
        ax.add_patch(Circle((0, 0), R_, fc=(0.85, 0.93, 1), ec='k')); ax.add_patch(Circle(st, rs, fc='tab:blue', ec='k'))
        for al, col in ((10, 'tab:green'), (15, 'tab:orange'), (20, 'tab:red')):
            lens, uni = S.footprint(dE, al, sx, sy, line); ax.scatter(lens[:, 0], lens[:, 1], s=3, c=col, alpha=0.5, label=f'+/-{al} deg lens at empty-jar depth ({dE:.0f} mm)')
        ax.plot([sx], [sy], 'k+', ms=12); ax.set_aspect('equal'); ax.set_xlim(-62, 62); ax.set_ylim(-62, 62); ax.set_title(name, fontsize=11, fontweight='bold'); ax.legend(fontsize=7, loc='lower left')
        ax.text(0, -58, 'blue = falling-water column, circle = jar inner wall, + = sensor axis', ha='center', fontsize=7)
    fig.suptitle('Top view: footprint where BOTH cones overlap (the only place a return can come from) - geometric model only', fontweight='bold')
    fig.savefig(os.path.join(OUT, 'sensor_layout_comparison.png'), bbox_inches='tight', facecolor='white'); plt.close(fig)

def renders():
    rd = os.path.join(OUT, 'renders'); its = items(STATION, 0.0)
    for v, t in (('front', 'Front view'), ('side', 'Side view'), ('iso', 'Isometric view')):
        R.render(its, v, os.path.join(rd, f'assembly_{v}.png'), title=f'JalDrishti station - {t}', size=(7, 9) if v != 'side' else (6, 9), dpi=140)
    R.render(items(STATION, 1.0), 'iso', os.path.join(OUT, 'exploded_view_iso.png'), title='JalDrishti - exploded assembly (4 printed parts + jar)', size=(10, 11), dpi=140)
    R.render(items(STATION, 1.0), 'front', os.path.join(OUT, 'exploded_view_front.png'), title='Exploded view - front', size=(10, 10), dpi=140)
    R.render(items(['frame_onepiece']), 'iso', os.path.join(rd, 'alt_frame_onepiece.png'), title='ALTERNATIVE one-piece frame (supports required under the arm)', size=(7, 8), dpi=140)

def run():
    renders(); sheet_assembly(); sheet_details(); print_layout(); sensor_layout_figure(); print('drawings done')
if __name__ == '__main__':
    th = threading.Thread(target=run); th.start(); th.join()
