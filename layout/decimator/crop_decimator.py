"""Crop the empty bottom rows (only fill/tap cells and PDN straps, no logic) off the hardened CIC2 decimator macro.
usage: klayout -b -r crop_decimator.py -rd src=tt_um_cic2_decimator.gds -rd dst=tt_um_cic2_decimator_crop.gds [-rd y0=35.36]
Keeps the rows from y0 up (default 35.36 um = the fill row just below the first row of logic cells), moves the macro down so its lower-left corner is (0, 0),
and sets the prBoundary to the new rectangle.  Only fill and tap cells and PDN shapes are removed, so the netlist does not change."""
import pya
Y0 = float(globals().get('y0', 35.36)); S = 1000
l = pya.Layout(); l.read(src); t = l.top_cell(); bb = t.bbox(); W, H = bb.right, bb.top
y0 = int(round(Y0 * S))
rm = 0
for inst in list(t.each_inst()):
    b = inst.bbox()
    if b.center().y < y0:
        name = inst.cell.name
        assert 'fill' in name or 'tap' in name or 'decap' in name, ('logic cell below the cut', name, b)
        inst.delete(); rm += 1
box = pya.Box(0, y0, W, H)
VIAS = {(67, 44), (68, 44), (69, 44), (70, 44), (71, 44)}       # mcon, via, via2, via3, via4: never cut, and none within MARGIN of the cut (enclosure of the clipped metal)
MARGIN = 600; LONG = 20000                                       # nm; shapes crossing the cut that are taller than LONG (the PDN stripes) are clipped, shorter ones dropped
dropped = clipped = 0
for li in l.layer_indexes():
    info = l.get_info(li); isvia = (info.layer, info.datatype) in VIAS
    sh = t.shapes(li); keep = []; tex = []
    for x in list(sh.each()):
        if x.is_text():
            if x.text.y >= y0: tex.append(x.text)
            continue
        b = x.bbox()
        if b.bottom >= y0 + (MARGIN if isvia else 0): keep.append(x.polygon.dup() if not x.is_box() else x.box.dup()); continue
        if b.top <= y0 or isvia or b.height() < LONG: dropped += 1; continue
        reg = pya.Region(x.polygon) & box; clipped += 1
        keep += [pp for pp in reg.each()]
    sh.clear()
    for k in keep: sh.insert(k)
    for tx in tex: sh.insert(tx)
print('top-cell shapes: %d dropped, %d clipped' % (dropped, clipped))
t.transform(pya.Trans(0, -y0))
H2 = H - y0
li = l.find_layer(235, 4)
if li is not None:
    t.shapes(li).clear(); t.shapes(li).insert(pya.Box(0, 0, W, H2))
l.write(dst)
print('removed %d fill/tap instances; macro now %.2f x %.2f um (was %.2f x %.2f)' % (rm, W / S, H2 / S, W / S, H / S))
