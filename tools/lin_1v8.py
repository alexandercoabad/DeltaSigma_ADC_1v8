#!/usr/bin/env python3
"""Linearity tests of the 1.8 V modulator schematic (called by tools/more_1v8.sh lin_*).  usage: python3 tools/lin_1v8.py <mode>
  twotone    TT, two equal tones at bins 7 and 9 (0.1 V each, 0.2 V peak total): tone levels, IM3 at bins 5 and 11, IM2 at bins 2 and 16 (N = 4096, 1.024 MHz clock)
  ampsweep   TT, bin 5, amplitude 0.025 .. 0.35 V (-24 .. -1 dBFS): SNDR, SFDR, HD2 (bin 10) and HD3 (bin 15) in dBc  (bin 5 so both harmonics are in the 16 in-band bins)
  inlcode    TT, DC sweep (17 levels, +-0.39 V, 1280 clocks each) through the bit-exact CIC2 model (model/cic_model.py): 10-bit output code against input, gain error and INL in output LSB
Results: results/1v8/more/lin_<mode>.json.  Default solver first, Gear if ngspice aborts."""
import os, sys, json
os.environ['DEVSET'] = '1v8'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'dsm1', 'sim'), os.path.join(ROOT, 'model')]
import numpy as np, dsm1, run_dsm, analyze
R = os.path.join(ROOT, 'results', '1v8', 'more'); os.makedirs(R, exist_ok=True)
VDD, VREF, N, SKIP, FCLK = 1.8, 0.4, 4096, 256, 1.024e6
mode = sys.argv[1]; NN = int(os.environ.get('NPTS', N))

def run(ncyc, patch=None, **kw):
    orig = dsm1.netlist
    if patch: dsm1.netlist = lambda **k: patch(orig(**k))
    try:
        for opt in (None, 'method=gear'):
            if opt: os.environ['SOLVEROPT'] = opt
            try: return run_dsm.run(ncyc=ncyc, corner='tt', temp=27, vdd=VDD, vref=VREF, **kw)
            except Exception as e: print('solver failed (%s)' % str(e)[:80], flush=True)
        raise RuntimeError('both solvers failed')
    finally:
        dsm1.netlist = orig; os.environ.pop('SOLVEROPT', None)

def spec(b, n):
    w = np.hanning(n); P = np.abs(np.fft.rfft((b - b.mean()) * w)) ** 2; P[0] = 0
    return P, (lambda k, s=1: 2 * np.sqrt(P[max(k - s, 0):k + s + 1].sum() / (n * np.sum(w ** 2))))   # amplitude (full scale = 1) of the line at bin k, +-s bins
def dB(x): return float(20 * np.log10(x + 1e-30))

if mode == 'twotone':
    n = NN; a = 0.1; f1, f2 = 7 * FCLK / N, 9 * FCLK / N
    def patch(s):
        k = [l for l in s.split('\n') if l.startswith('Bvin ')]; assert len(k) == 1, 'input source line not found'
        return s.replace(k[0], f"Bvin vin 0 V = v(vcm) + {a}*sin(2*3.14159265358979*{f1}*time) + {a}*sin(2*3.14159265358979*{f2}*time)")
    t, c, T = run(n + SKIP + 2, patch=patch)
    b = analyze.bits_from(t, c['q'], T, VDD, n, SKIP); P, A = spec(b, n)
    A7, A9 = A(7), A(9); nb = n // 256
    np.save(os.path.join(R, 'lin_twotone_bits.npy'), b); top = np.argsort(P[:nb + 1])[::-1][:8]; print('strongest in-band bins', [(int(k), round(dB(A(int(k), 0)), 1)) for k in top], flush=True)
    inband = P[1:nb + 1].sum(); sig = P[6:11].sum()          # bins 6-10 cover both tones (+-1 bin each; the windows overlap at 8)
    res = dict(tone7_dBFS=dB(A7), tone9_dBFS=dB(A9), IM3_5_dBc=dB(A(5, 0) / A(7, 0)), IM3_11_dBc=dB(A(11, 0) / A(9, 0)), IM2_2_dBc=dB(A(2, 0) / A(7, 0)), IM2_16_dBc=dB(A(16, 0) / A(9, 0)),
               SNDR_dB=float(10 * np.log10(sig / (inband - sig))), note='two tones 0.1 V each; IM and tone read on single coherent bins (a +-1 bin window would pick up the Hann skirt of the neighbouring tone); dBc relative to the tone')
elif mode == 'ampsweep':
    n = NN; res = {}
    for amp in (0.025, 0.05, 0.1, 0.2, 0.283, 0.35):
        t, c, T = run(n + SKIP + 2, fin=5 * FCLK / N, vin_amp=amp)
        b = analyze.bits_from(t, c['q'], T, VDD, n, SKIP); r = analyze.sndr(b, 5, n, 128); P, A = spec(b, n)
        res['%.3f' % amp] = dict(amp_dBFS=float(r['amp_dBFS']), SNDR_dB=float(r['SNDR']), SFDR_dB=float(r['SFDR']), HD2_dBc=dB(A(10, 0) / A(5, 0)), HD3_dBc=dB(A(15, 0) / A(5, 0)))
        print(amp, res['%.3f' % amp], flush=True)
elif mode == 'inlcode':
    from cic_model import cic2, code10
    lev = np.linspace(-0.39, 0.39, 17); cod = []; sd = []; H = NN // 4 + 256 if 'NPTS' in os.environ else 1280
    for v in lev:
        t, c, T = run(H, vin_levels=[float(v)], hold_cycles=H)
        b = (np.interp((np.arange(H) + 0.4) * T, t, c['q']) > VDD / 2).astype(int).tolist()
        k = np.array([code10(w) for w in cic2(b)], float)[2:]; cod.append(float(k.mean())); sd.append(float(k.std())); print(round(v, 3), cod[-1], sd[-1], flush=True)
    p = np.polyfit(lev, cod, 1); inl = np.array(cod) - np.polyval(p, lev)
    res = dict(levels=lev.tolist(), code_mean=cod, code_std=sd, code_per_V=float(p[0]), gain_vs_ideal_pct=float((p[0] * 2 * VREF / 1023 - 1) * 100),   # ideal: +-VREF spans codes 0..1023
               inl_lsb=inl.tolist(), max_abs_inl_lsb=float(np.abs(inl).max()), note='codes after CIC2 (R=128), first 2 start-up codes dropped; INL against the best straight line')
else: sys.exit('unknown mode ' + mode)
json.dump(res, open(os.path.join(R, 'lin_%s.json' % mode), 'w'), indent=1); print(json.dumps(res)[:1500])
