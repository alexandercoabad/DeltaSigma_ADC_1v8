#!/usr/bin/env python3
"""SFDR and harmonics of the saved extracted-tile bit streams (layout/tile1x2/pex/results/*/*_bits.npy), no simulation.  Hann FFT, tone +-3 bins, 16 in-band bins (0-4 kHz of N = 4096).
Per case: tone level (dBFS), worst in-band spur (bin, dBc), HD2 and HD3 (dBc, bins 2M and 3M, shown only when below bin 16 or marked 'out of band'), and the SNDR from the same FFT.
usage: python3 tools/sfdr_pex.py [results_dir]"""
import sys, os, glob, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
res = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'layout', 'tile1x2', 'pex', 'results')
print('%-14s %4s %9s %8s %12s %10s %10s' % ('case', 'bin', 'tone dBFS', 'SNDR dB', 'worst spur', 'HD2 dBc', 'HD3 dBc'))
for f in sorted(glob.glob(os.path.join(res, '*', '*_bits.npy'))):
    case = os.path.basename(os.path.dirname(f)); M = int(os.path.basename(f).split('_M')[1].split('_')[0]); b = np.load(f).astype(float); N = len(b)
    w = np.hanning(N); P = np.abs(np.fft.rfft((b - b.mean()) * w)) ** 2; P[0] = 0; nb = N // 256
    sig = P[M - 3:M + 4].sum(); noise = P[1:nb + 1].sum() - sig; amp = 2 * np.sqrt(sig / (N * np.sum(w ** 2)))
    m = np.ones(nb + 1, bool); m[0] = False; m[M - 3:M + 4] = False; sp = np.where(m, P[:nb + 1], 0); k = int(sp.argmax())
    def hd(h):
        if h * M > N // 2: return 'n/a'
        a = P[h * M - 1:h * M + 2].sum(); return '%.1f%s' % (10 * np.log10(a / sig), '' if h * M <= nb else ' (oob)')
    print('%-14s %4d %9.1f %8.1f %6.1f@%-4d %10s %10s' % (case, M, 20 * np.log10(amp), 10 * np.log10(sig / noise), 10 * np.log10(sp[k] / sig), k, hd(2), hd(3)))
