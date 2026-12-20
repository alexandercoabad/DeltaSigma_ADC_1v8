"""1.8 V OTA sizing sweep: open-loop gain / GBW / PM / supply current / bias point of the self-biased inverter (01v8 devices, header+footer), unity-feedback bench.
usage: DEVSET=1v8 SKY130PR=... python3 analog/ota_sweep18.py"""
import os, sys, itertools, numpy as np
os.environ['DEVSET'] = '1v8'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common')); import simlib, amp_core
def run(wn, wp, L, hdr, ftr, corner='tt', temp=27, vdd=1.8, cl=2e-12):
    amp_core.WN, amp_core.WP, amp_core.L, amp_core.HDR_W, amp_core.FTR_W = wn, wp, L, hdr, ftr
    s = f"Vdda vdda 0 {vdd}\n" + amp_core.mos("hp", 'p', 'vcp', '0', 'vdda', 'vdda', hdr, 0.5) + amp_core.mos("p", 'p', 'out', 'inn', 'vcp', 'vcp', wp, L) \
        + amp_core.mos("n", 'n', 'out', 'inn', 'vcn', '0', wn, L) + amp_core.mos("hn", 'n', 'vcn', 'vdda', '0', '0', ftr, 0.5)
    b = s + f"Rfb out inn 1e9\nCfb inn gin 1\nVin gin 0 dc 0 ac 1\nCl out 0 {cl}\n.control\nop\nprint i(Vdda) v(out)\nac dec 60 10 5G\nwrdata OUT vdb(out) vp(out)\n.endc\n"
    a, so = simlib.run(b, corner, temp, tag='ota18'); p = simlib.parse(so)
    f = a[:, 0]; g = a[:, 1]; ph = np.unwrap(a[:, 3])*180/np.pi; i = np.argmax(g < 0) if (g < 0).any() else len(g)-1
    return dict(gain=round(float(g[0]), 1), gbw=round(float(f[i]/1e6), 1), pm=round(float(180-abs(ph[0]-ph[i])), 1), idd=round(-p.get('i(vdda)', 0)*1e6, 1), vbias=round(p.get('v(out)', 0), 3))
if __name__ == '__main__':
    for L in (0.15, 0.25, 0.5, 1.0):
        for wn, wp in ((10, 30), (20, 60), (20, 40)):
            print(L, wn, wp, run(wn, wp, L, 3*wn, wn), flush=True)
