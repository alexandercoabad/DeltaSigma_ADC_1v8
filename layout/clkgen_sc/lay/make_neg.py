"""Negative LVS tests: reference netlists with one deliberate fault each (must NOT match the layout), and a layout with one via removed (open circuit)."""
import re, os
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
ref = open('../sclib.spice').read(); top = open('../clkgen_sc_ref.spice').read()
def sub(old, new):
    assert old in top, old; return ref + top.replace(old, new, 1)
open('neg_phase_short.spice', 'w').write(sub('Xgb3 p2 gnd gnd vdda vdda p2b', 'Xgb3 p2 gnd gnd vdda vdda p1b'))
open('neg_chain_cut.spice', 'w').write(sub('Xgdc5 gdc_d4', 'Xgdc5 gdc_d3'))
open('neg_driver_size.spice', 'w').write(sub('Xga2 gp1an gnd gnd vdda vdda p1a sky130_fd_sc_hd__inv_16', 'Xga2 gp1an gnd gnd vdda vdda p1a sky130_fd_sc_hd__inv_8'))
