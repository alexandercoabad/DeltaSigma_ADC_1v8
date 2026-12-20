"""Data for the router on the standard-cell clock generator macro (written by ../build_sc.py into topdef_data.json).  Same interface as layout/tile1v8/topdef.py."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, 'topdef_data.json')))
BASE = os.path.join(HERE, 'cells'); TOPNAME = 'clkgen_sc_routed'
DIE = tuple(D['DIE']); GRID = 0.34; PNM = 340; NXY = (int(math.ceil(DIE[0] / 0.34)) + 1, int(math.ceil(DIE[1] / 0.34)) + 1)
BLOCKS = {c: (c + '.gds', None) for c in set(D['TYPES'])}
TOPLEVEL_LABELS = set()
FLOORPLAN = {k: (c, x, y) for k, (c, x, y) in D['FLOORPLAN'].items()}
STRIPES = {}; STRIPE_Y = (0, 0); TIED = ()
ALLPINS = {k: tuple(v) for k, v in D['PORTS'].items()}
TOP_PINS = {k: [v] for k, v in ALLPINS.items()}
NETS = {n: [tuple(p) for p in l] for n, l in D['NETS'].items()}
POWER = ()
