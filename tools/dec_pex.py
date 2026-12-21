#!/usr/bin/env python3
"""Decimated-output SNDR of the saved extracted-tile bit streams (layout/tile1x2/pex/results/*/*_bits.npy) through the bit-exact CIC2 model (model/cic_model.py, R = 128, 10-bit code).
Same rough method as tools/decimated_sndr.py (three-parameter sine fit on 30 codes after the 2 start-up codes), next to the SNDR of the modulator bit stream itself (Hann FFT, tone +-2 bins, 16 in-band bins; the flow's own figure is in the json).
usage: python3 tools/dec_pex.py [results_dir]"""
import sys, os, glob, json, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'model'), os.path.join(ROOT, 'tools')]
from decimated_sndr import dec_sndr
res = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'layout', 'tile1x2', 'pex', 'results')
print('%-14s %4s %8s %12s %14s %14s' % ('case', 'bin', 'ones', 'json SNDR', 'bits FFT SNDR', 'decimated SNDR'))
for f in sorted(glob.glob(os.path.join(res, '*', '*_bits.npy'))):
    d = os.path.dirname(f); case = os.path.basename(d); js = glob.glob(os.path.join(d, 'pex_*.json'))
    b = np.load(f); bb = [1 if x > 0 else 0 for x in b]
    M = int(os.path.basename(f).split('_M')[1].split('_')[0]); N = len(b)
    x = b.astype(float) - b.mean(); X = np.abs(np.fft.rfft(x * np.hanning(N))) ** 2
    sig = X[M - 2:M + 3].sum(); noi = X[1:N // 256 + 1].sum() - sig
    s, n, a = dec_sndr(bb, M)
    print('%-14s %4d %8.3f %12s %14.1f %14.1f' % (case, M, np.mean(bb), '%.2f' % json.load(open(js[0]))['SNDR_dB'] if js else '-', 10 * np.log10(sig / noi), s))
