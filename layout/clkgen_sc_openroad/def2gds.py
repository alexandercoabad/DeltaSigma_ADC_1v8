"""DEF + sky130_fd_sc_hd GDS -> clkgen_sc.gds (KLayout).  The cells are the library's own GDS, the wiring, vias, power stripes and pins come from the DEF.
usage: klayout -b -r def2gds.py -rd plat=PLAT -rd deff=clkgen_sc.def -rd out=clkgen_sc.gds -rd top=clkgen_sc"""
import pya
# -rd variables arrive as globals: plat (platform dir), deff (DEF), out (GDS to write), top (top cell name)
ly = pya.Layout(); ly.read(f"{plat}/gds/sky130_fd_sc_hd.gds")
cfg = pya.LEFDEFReaderConfiguration()
cfg.lef_files = [f"{plat}/lef/sky130_fd_sc_hd.tlef", f"{plat}/lef/sky130_fd_sc_hd_merged.lef"]
cfg.read_lef_with_def = False
GL = {'li1': (67, 20, 67, 16, 67, 5), 'met1': (68, 20, 68, 16, 68, 5), 'met2': (69, 20, 69, 16, 69, 5), 'met3': (70, 20, 70, 16, 70, 5), 'met4': (71, 20, 71, 16, 71, 5), 'met5': (72, 20, 72, 16, 72, 5)}
CUT = {'mcon': (67, 44), 'via': (68, 44), 'via2': (69, 44), 'via3': (70, 44), 'via4': (71, 44)}
lm = []
for n, (d, dt, p, pt, l, lt) in GL.items():
    lm += [f"{n} : {d}/{dt}", f"{n}.PIN : {p}/{pt}", f"{n}.LABEL : {l}/{lt}"]
for n, (d, dt) in CUT.items(): lm.append(f"{n} : {d}/{dt}")
cfg.layer_map = pya.LayerMap.from_string("\n".join(lm)); cfg.create_other_layers = False
cfg.produce_cell_outlines = False; cfg.produce_obstructions = False; cfg.produce_blockages = False
cfg.produce_pins = True; cfg.produce_labels = True; cfg.produce_routing = True; cfg.produce_via_geometry = True; cfg.produce_regions = False
cfg.pins_suffix = '.PIN'; cfg.labels_suffix = '.LABEL'; cfg.routing_suffix = ''; cfg.special_routing_suffix = ''; cfg.via_geometry_suffix = ''
cfg.macro_resolution_mode = 0
opt = pya.LoadLayoutOptions(); opt.lefdef_config = cfg
ly.read(deff, opt)
tc = ly.cell(top)
# pin shapes are also drawn metal: copy the pin layer onto the drawing layer (the DEF pin rectangle sits on top of routed metal of the same net)
for n, (d, dt, p, pt, l, lt) in GL.items():
    lp = ly.find_layer(p, pt); ld = ly.layer(d, dt)
    if lp is not None: tc.shapes(ld).insert(pya.Region(tc.begin_shapes_rec(lp)).merged())
tc.write(out)
r = pya.Layout(); r.read(out); t = r.top_cell()
print('top', t.name, 'bbox um', t.dbbox().width(), t.dbbox().height(), 'cells', r.cells())
used = {}
for li in r.layer_indexes():
    i = r.get_info(li); n = t.begin_shapes_rec(li); c = 0
    while not n.at_end(): c += 1; n.next()
    if c: used[(i.layer, i.datatype)] = c
print('layers', used)
