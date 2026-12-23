#!/usr/bin/env python3
"""DNL / INL of the decimated code by a ramp histogram: ideal first-order loop (random start, optional comparator offset and out-of-band dither) -> bit-exact CIC2 (R=128, triangular window, code = w>>4 saturated at 1023; checked against rtl/cic_adc_out.v on a 4096-bit stream, 28 of 28 codes equal) -> histogram of the codes over a ramp of +-0.975 Vref, 64 output samples per code (8.4 M clocks).
This is the loop and filter ARCHITECTURE only: no OTA, no switches, no extracted parasitics. DNL_k = hits_k / mean hits - 1 for codes 20..1000.
usage: python3 tools/dnl_ideal.py  (needs gcc) -> results/1v8/extra/dnl_ideal.json"""
import os, subprocess, json, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); exe = '/tmp/dnl_ideal'
subprocess.run(['gcc', '-O2', '-o', exe, os.path.join(ROOT, 'tools/dnl_ideal.c'), '-lm'], check=True)
res = {}
for name, off, dith in (('ideal', 0, 0), ('offset6.25mV', 6.25, 0), ('offset6.25mV+dither5mV', 6.25, 5)):
    rows = []
    for seed in (1, 2, 3):
        h = np.array([int(x) for x in subprocess.run([exe, str(seed), '64', str(off), str(dith)], capture_output=True, text=True, check=True).stdout.split()])
        c = h[20:1001].astype(float); d = c/c.mean() - 1; cum = np.cumsum(d); x = np.arange(len(cum)); inl = cum - np.polyval(np.polyfit(x, cum, 1), x)
        rows.append(dict(seed=seed, mean_hits=round(float(c.mean()), 1), dnl_max=round(float(d.max()), 2), dnl_min=round(float(d.min()), 2), dnl_sd=round(float(d.std()), 3), missing=int((c == 0).sum()), inl_max=round(float(np.abs(inl).max()), 2),
                         worst_codes=[(int(i) + 20, round(float(d[i]), 2)) for i in np.argsort(-np.abs(d))[:4]]))
    res[name] = rows; print(name, rows)
json.dump(res, open(os.path.join(ROOT, 'results/1v8/extra/dnl_ideal.json'), 'w'), indent=1)
