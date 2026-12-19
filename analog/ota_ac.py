"""Open-loop gain / GBW / phase margin / supply current of the candidate integrator opamps, over corners.
usage: SKY130PR=<skywater-pdk-libs-sky130_fd_pr> python3 analog/ota_ac.py [miller|thesis]   (unity-feedback bench via 1 GOhm + 1 F, 4 pF load, input common mode = VDD/2)"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common')); import simlib, ota_miller, ota_thesis, ota_inv
def run(O, corner='tt', temp=27, vdd=3.3, cl=4e-12):
    b = f"Vdda vdda 0 {vdd}\nVp inp 0 {vdd/2}\n" + O.core('inp', 'inn', 'out', 'vdda') + f"Rfb out inn 1e9\nCfb inn gin 1\nVin gin 0 dc 0 ac 1\nCl out 0 {cl}\n.control\nop\nprint i(Vdda)\nac dec 60 10 2G\nwrdata OUT vdb(out) vp(out)\n.endc\n"
    a, so = simlib.run(b, corner, temp, tag='ota'); p = simlib.parse(so)
    f = a[:, 0]; g = a[:, 1]; ph = np.unwrap(a[:, 3])*180/np.pi; i = np.argmax(g < 0) if (g < 0).any() else len(g)-1
    return dict(gain_dB=round(float(g[0]), 1), gbw_MHz=round(float(f[i]/1e6), 2), pm_deg=round(float(180-abs(ph[0]-ph[i])), 1), Idd_uA=round(-p.get('i(vdda)', 0)*1e6, 1))
if __name__ == '__main__':
    O = {'thesis': ota_thesis, 'inverter': ota_inv}.get(sys.argv[1] if len(sys.argv) > 1 else '', ota_miller)
    for corner, temp, vdd in (('tt', 27, 3.3), ('ss', 125, 3.0), ('ff', -40, 3.6), ('sf', 27, 3.3), ('fs', 27, 3.3)):
        print(O.__name__, corner, temp, vdd, run(O, corner, temp, vdd))
