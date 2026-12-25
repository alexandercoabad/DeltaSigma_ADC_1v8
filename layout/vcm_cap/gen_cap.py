"""Wires the PDK MOS-capacitor cell (fet_<v>.gds from gen.tcl) into the block vcm_cap_<v>: every source/drain met1 strip and the guard-ring met1 strips go to one met2 bar (pin gnd),
the gate met1 bar is pin vcm.  Only li1/met1/met2 are used, so the tile router can run met3/met4 over the cell.  run: klayout -b -r gen_cap.py -rd v=a"""
import pya, os
v = globals().get('v', 'a')
ROT = v == 'c'      # cell c is turned by 90 degrees (fits the free column on the right edge of the tile)
H = os.path.dirname(os.path.abspath(__file__))
src = pya.Layout(); src.read(os.path.join(H, 'build', 'fet_%s.gds' % v)); sc = src.top_cell()
ly = pya.Layout(); ly.dbu = 0.001
top = ly.create_cell('vcm_cap_' + v); dev = ly.create_cell(sc.name); dev.copy_tree(sc)
top0 = ly.create_cell('vcm_cap_%s_flat' % v)
top0.insert(pya.CellInstArray(dev.cell_index(), pya.Trans(0, 0)))
top_final = top; top = top0
L = lambda a, b: ly.layer(a, b)
m1, via1, m2 = L(68, 20), L(68, 44), L(69, 20)
reg = pya.Region(dev.begin_shapes_rec(src.find_layer(68, 20)))
reg = reg.merged()
strips = [p.bbox() for p in reg.each() if p.bbox().height() > 5000 and p.bbox().width() < 400]      # S/D strips and the two guard-ring strips
bars = [p.bbox() for p in reg.each() if p.bbox().width() > 10000 and p.bbox().height() < 1000]                                    # gate bars (top and bottom)
assert len(strips) >= 4 and len(bars) == 2, (len(strips), len(bars))
xs = sorted((b.left + b.right) // 2 for b in strips)
for x in xs:
    top.shapes(via1).insert(pya.Box(x - 75, -75, x + 75, 75))
    top.shapes(m1).insert(pya.Box(x - 170, -200, x + 170, 200))             # met1 pad: via1 enclosure on a 0.23 um strip
top.shapes(m2).insert(pya.Box(xs[0] - 200, -250, xs[-1] + 200, 250))        # gnd bar
gate = max(bars, key=lambda b: b.top)                                        # upper gate bar
top.shapes(ly.layer(68, 5)).insert(pya.Text('vcm', pya.Trans((gate.left + gate.right) // 2, (gate.bottom + gate.top) // 2)))
top.shapes(ly.layer(69, 5)).insert(pya.Text('gnd', pya.Trans(xs[0], 0)))
top_final.insert(pya.CellInstArray(top0.cell_index(), pya.Trans(1 if ROT else 0, False, 0, 0)))    # R90 for cell c
top_final.flatten(True)
for s in list(top_final.shapes(ly.layer(67, 5)).each()): s.delete()      # drop the generator's own terminal labels (G, B, D0, S1 ...): only vcm and gnd are pins      # one flat cell: the pin labels sit in the top cell like in every other block
for c in [c for c in ly.each_cell() if c.cell_index() != top_final.cell_index()]: c.delete()
ly.write(os.path.join(H, 'build', 'vcm_cap_%s.gds' % v)); print('vcm_cap_%s' % v, top_final.bbox(), 'strips', len(xs))
