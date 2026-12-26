"""Figure 1 of paper/paper_main.tex: routed tile (left) and floorplan to scale (right), both with the three vcm capacitors.
usage: python3 tools/fig_tile_vcmcap.py layout/tile1x2/tile.gds figures      (needs the klayout and matplotlib Python modules)"""
import sys, klayout.db as pya, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
gds, out = sys.argv[1], sys.argv[2]
ly = pya.Layout(); ly.read(gds); top = ly.top_cell()
LAY = [('diff', 65, 20, '#7fbf7f', .8), ('poly', 66, 20, '#d9534f', .8), ('li1', 67, 20, '#bbbbbb', .5), ('met1', 68, 20, '#4a7bd0', .35),
       ('met2', 69, 20, '#d6a030', .35), ('met3', 70, 20, '#a45ad0', .25), ('met4', 71, 20, '#3aa6a6', .25)]
caps = [(i.cell.name, i.bbox()) for i in top.each_inst() if i.cell.name.startswith('vcm_cap')]
fig = plt.figure(figsize=(8.72, 12.18), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
for n, a, b, c, al in LAY:
    li = ly.find_layer(a, b)
    for p in pya.Region(top.begin_shapes_rec(li)).merged().each():
        ax.add_patch(Polygon([(q.x / 1000, q.y / 1000) for q in p.each_point_hull()], closed=True, fc=c, ec='none', alpha=al, lw=0))
for n, b in caps: ax.add_patch(Rectangle((b.left / 1000, b.bottom / 1000), b.width() / 1000, b.height() / 1000, fc='none', ec='#e00000', lw=2.5))
ax.add_patch(Rectangle((0, 0), 161, 225.76, fc='none', ec='k', lw=2)); ax.set_xlim(-2, 163); ax.set_ylim(-2, 228); ax.set_aspect('equal'); ax.axis('off')
fig.savefig(out + '/tile1x2c_vcmcap.png'); plt.close(fig)
# floorplan: device extent (diff, poly, MIM, well) of each block, as measured on the tile
def ext(inst):
    r = pya.Region()
    for a, b in ((65, 20), (66, 20), (89, 44), (64, 20)):
        li = ly.find_layer(a, b)
        if li is not None: r += pya.Region(inst.cell.begin_shapes_rec(li))
    return r.bbox().transformed(inst.trans)
COL = {'comp18': ('comparator', '#f2d9a6'), 'vcm_replica': ('Vcm\nreplica', '#d9c8e8'), 'ota_core': ('OTA', '#f2b8b8'), 'cap_array': ('Cs / Ci\n6 MIM units', '#bdd7ee')}
fig = plt.figure(figsize=(6.06, 8.55), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
m = [i for i in top.each_inst() if i.cell.name.startswith('tt_um_cic2')][0].bbox()
ax.add_patch(Rectangle((0, m.bottom / 1000), 161, m.height() / 1000, fc='#cfe2c6', ec='k', lw=1)); ax.text(80, (m.bottom + m.top) / 2000, 'CIC2 decimator +\nclock generator\n(hardened macro)', ha='center', va='center', fontsize=9)
for i in top.each_inst():
    n = i.cell.name
    if n in COL:
        b = ext(i); ax.add_patch(Rectangle((b.left / 1000, b.bottom / 1000), b.width() / 1000, b.height() / 1000, fc=COL[n][1], ec='k', lw=1))
        ax.text((b.left + b.right) / 2000, (b.bottom + b.top) / 2000, COL[n][0].replace('\n', ' ') if b.width() < 10000 else COL[n][0], ha='center', va='center', fontsize=9, rotation=90 if b.width() < 10000 else 0)
    elif n.startswith('tg_'):
        b = i.bbox(); ax.add_patch(Rectangle((b.left / 1000, b.bottom / 1000), b.width() / 1000, b.height() / 1000, fc='#ecec9a', ec='k', lw=.8))
    elif n.startswith('vcm_cap'):
        b = ext(i); ax.add_patch(Rectangle((b.left / 1000, b.bottom / 1000), b.width() / 1000, b.height() / 1000, fc='#f7c6c6', ec='#e00000', lw=1.6))
        pf = 'vcm cap 6.7 pF' if b.width() > b.height() else 'vcm\ncap\n4.2 pF'
        ax.text((b.left + b.right) / 2000, (b.bottom + b.top) / 2000, pf, ha='center', va='center', fontsize=7.5, color='#a00000')
ax.text(112, 96.5, '6 transmission gates', ha='center', fontsize=8)
for x, c in ((156.5, '#d9706a'), (159.2, '#4a6fd0')): ax.add_patch(Rectangle((x - .9, 1), 1.8, 215, fc=c, ec='none'))
ax.add_patch(Rectangle((0, 0), 161, 225.76, fc='none', ec='k', lw=2)); ax.set_xlim(-2, 163); ax.set_ylim(-2, 228); ax.set_aspect('equal'); ax.axis('off')
fig.savefig(out + '/tile1x2_floorplan_vcmcap.png')
