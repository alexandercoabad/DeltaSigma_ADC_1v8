"""Fault-injected copies of lvs/tile_sch.spice (each must fail the flat LVS): sampling phases swapped on the input switch, DAC comparator phases swapped, cap-array nodes b and t swapped,
vcm replica disabled, decimator clk or rst_n tied to ground, and (standard-cell clock generator) the late phase p1 and the early phase p1a exchanged at the clkgen_sc pins, clkgen_sc supply pins exchanged.  usage: python3 make_neg_tile.py (run in layout/tile2x2)"""
import os
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, 'lvs', 'tile_sch.spice')).read()
def put(n, a, b):
    assert s.count(a) == 1, (n, a); open(os.path.join(H, 'lvs', 'ref', f'neg_{n}.spice'), 'w').write(s.replace(a, b))
put('phase_swap', 'Xxsin ua[0] b p1 p1b', 'Xxsin ua[0] b p2 p2b')
put('dac_swap', 'Xxdp ua[1] dac q qb', 'Xxdp ua[1] dac qb q')
put('cap_nodes', 'Xxcap g t b ua[5]', 'Xxcap g b t ua[5]')
put('vcm_en', 'Xxvcm ua[3] VDPWR VGND VDPWR VGND', 'Xxvcm ua[3] VDPWR VGND VGND VDPWR')
put('clk_dec', 'Xxdec ua[4] ena rst_n ', 'Xxdec VGND ena rst_n ')
put('rst_n_gnd', 'Xxdec ua[4] ena rst_n ', 'Xxdec ua[4] ena VGND ')
put('clkgen_phase', 'Xxclk ua[4] p1a p1ab p1 p1b', 'Xxclk ua[4] p1 p1ab p1a p1b')
put('clkgen_supply', 'p2b cc VDPWR VGND clkgen_sc', 'p2b cc VGND VDPWR clkgen_sc')
print('8 negative references written')
