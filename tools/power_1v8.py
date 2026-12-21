#!/usr/bin/env python3
"""Average supply current / power of the 1.8 V modulator schematic (current of source Vdda, mean over whole clock cycles after 64 settling cycles).
usage: python3 tools/power_1v8.py <corner> <temp> <vdd> <ncyc> <ideal|real>   e.g. tt 27 1.8 192 ideal
  ideal: ideal comparator and clock phases (power of OTA, bias and switches only)
  real : transistor-level comparator and clock generator in the loop (needs Gear and reltol 1e-4, slow)
Writes results/1v8/more/power_<corner>_<temp>_<vdd>_<mode>.json (called by tools/more_1v8.sh power_*)."""
import os, sys, json
os.environ['DEVSET'] = '1v8'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'dsm1', 'sim')]
import numpy as np, dsm1, simlib
corner, temp, vdd, ncyc, mode = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
fclk = 1.024e6; T = 1 / fclk; skip = 64
kw = dict(fclk=fclk, vdd=vdd, vref=0.4, vin_amp=0.2, fin=7 * fclk / 4096)
if mode == 'real': kw.update(ideal_clk=0, real_clk=1, real_comp=1)
net = dsm1.netlist(**kw)
opt = ".options reltol=1e-4\n.options method=gear\n" if mode == 'real' else ""
body = net + opt + ".save i(vdda)\n" + f".control\ntran {T/40:.4g} {ncyc*T:.6g} 0 {T/40:.4g}\nwrdata OUT i(vdda)\n.endc\n"
a, so = simlib.run(body, corner, temp, tag='pwr', timeout=40000)
t, i = a[:, 0], -a[:, 1]                                   # current out of the supply is -i(vdda)
assert t[-1] >= 0.999 * ncyc * T, 'ngspice aborted at cycle %.1f' % (t[-1] / T)
m = (t >= skip * T) & (t <= ncyc * T); tt, ii = t[m], i[m]
iavg = (np.trapezoid if hasattr(np, "trapezoid") else np.trapz)(ii, tt) / (tt[-1] - tt[0])
r = dict(corner=corner, temp=temp, vdd=vdd, ncyc=ncyc, mode=mode, I_avg_uA=iavg * 1e6, P_uW=iavg * vdd * 1e6, I_max_uA=ii.max() * 1e6, I_min_uA=ii.min() * 1e6)
os.makedirs(os.path.join(ROOT, 'results', '1v8', 'more'), exist_ok=True)
json.dump(r, open(os.path.join(ROOT, 'results', '1v8', 'more', 'power_%s_%g_%g_%s.json' % (corner, temp, vdd, mode)), 'w'), indent=1)
print(json.dumps(r))
