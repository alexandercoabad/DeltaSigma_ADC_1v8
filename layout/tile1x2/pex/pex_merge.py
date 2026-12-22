#!/usr/bin/env python3
"""Merge the inl_0..inl_5 jobs of pex_tests.py into one INL table (decimated 10-bit code vs input).  usage: python3 pex_merge.py [sim_dir]"""
import sys, os, glob, json, numpy as np
d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sim')
L = sorted([x for f in glob.glob(os.path.join(d, '**', 'ptest_inl_*.json'), recursive=True) for x in json.load(open(f))['levels']], key=lambda x: x['index'])
if len(L) < 4: sys.exit('only %d levels found' % len(L))
v = np.array([x['level'] for x in L]); c = np.array([x['code_mean'] for x in L]); p = np.polyfit(v, c, 1); inl = c - np.polyval(p, v)
print('levels found %d of 17; code per V %.1f (ideal 1279.8 for +-0.4 V over 1023 codes); gain error %.2f %%; max |INL| %.2f LSB (output code)' % (len(L), p[0], (p[0] * 0.8 / 1023 - 1) * 100, np.abs(inl).max()))
for x, e in zip(L, inl): print('%2d %+.3f V  code %8.2f  INL %+.2f' % (x['index'], x['level'], x['code_mean'], e))
json.dump(dict(levels=len(L), code_per_V=float(p[0]), gain_error_pct=float((p[0] * 0.8 / 1023 - 1) * 100), max_abs_inl_lsb=float(np.abs(inl).max()), inl=[float(e) for e in inl], level=v.tolist()), open(os.path.join(d, 'ptest_inl_merged.json'), 'w'), indent=1)
