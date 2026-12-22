#!/usr/bin/env python3
"""Fig. 2 of the paper (1.8 V): (a) INL, 17 DC points, schematic and extracted tile; (b) spectra of two extracted-tile runs; (c) SNDR vs input level: schematic points,
extracted points (bin 7: -40, -20, -6, -3 dBFS) and an ideal first-order model; (d) all extracted-tile single runs at -6 dBFS against the 5 to 95 % range of ideal first-order runs.
Inputs: results/1v8/extra/aux_inl.json, layout/tile1x2/pex/results/tests/ptest_inl_merged.json and ptest_level_*.json, layout/tile1x2/pex/results/tt_{9,11}_n/, aux_level.json; results/1v8/more/fclk_1000_M7.json; layout/tile1x2/pex/results/*/pex_*.json and *_P.npy.
The ideal model is the first-order loop y[n+1] = y[n] + x[n] - d[n], d = sign(y - offset), random start in (-1, 1), comparator offset sigma 6.25 mV / Vref, 64 start-up clocks, same analysis as the tile runs (dsm1/sim/analyze.py).
usage: python3 tools/fig2_1v8.py -> figures/paper_1v8_fig2.pdf/.png"""
import os, sys, glob, json, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'dsm1', 'sim')]
import analyze
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
N, VREF, NR = 4096, 0.4, 300
rng = np.random.default_rng(3)
def ideal(M, amp, runs=NR):
    """SNDR of `runs` ideal-loop runs (vectorised over runs)."""
    n = np.arange(N + 64); x = amp*np.sin(2*np.pi*M*n/N)/VREF
    y = rng.uniform(-1, 1, runs); off = rng.normal(0, 0.00625/VREF, runs); b = np.empty((N + 64, runs))
    for i in range(N + 64):
        d = np.where(y > off, 1.0, -1.0); b[i] = d; y = y + x[i] - d
    return np.array([analyze.sndr(b[64:, k], M, N, 128)['SNDR'] for k in range(runs)])
plt.rcParams.update({'font.size': 6.5, 'axes.linewidth': 0.6, 'lines.linewidth': 0.9})
fig, ax = plt.subplots(1, 4, figsize=(7.16, 2.05), constrained_layout=True)
# (a) INL, schematic
d = json.load(open(os.path.join(ROOT, 'results/1v8/extra/aux_inl.json')))
ax[0].axhspan(-1, 1, color='0.9', label='$\\pm$1 LSB')
ax[0].plot(d['levels'], d['inl_lsb10'], 'o-', ms=2.5, color='C0', label='schematic'); em = json.load(open(os.path.join(ROOT, 'layout/tile1x2/pex/results/tests/ptest_inl_merged.json'))); ax[0].plot(em['level'], em['inl'], 's-', ms=2.5, color='C3', label='extracted'); ax[0].set_ylim(-3, 3); ax[0].set_xlabel('DC input relative to $V_{cm}$ (V)'); ax[0].set_ylabel('INL (LSB$_{10}$)')
ax[0].set_title('(a) INL, 17 DC points', fontsize=6.5); ax[0].legend(fontsize=4.6, loc='lower right', frameon=False, ncol=1, bbox_to_anchor=(1.0, 0.1))
ax[0].text(0.03, 0.04, 'gain error: schem. %.2f %%, extr. %.2f %%\nschem. offset %.1f mV' % (d['gain_error_pct'], em['gain_error_pct'], d['offset_V']*1e3), transform=ax[0].transAxes, fontsize=4.6)
# (b) spectra, extracted
for case, col, lab in (('tt_10', 'C0', 'bin 10, 58.97 dB'), ('tt_9_rerun', 'C3', 'bin 9, 41.64 dB')):
    f = glob.glob(os.path.join(ROOT, 'layout/tile1x2/pex/results', case, 'pex_tt_M*_P.npy'))[0]; P = np.load(f); k = np.arange(len(P))[1:]
    ax[1].semilogx(k*0.25, 10*np.log10(P[1:]/P.max() + 1e-14), color=col, lw=0.5, label=lab)
ax[1].axvline(4, color='k', ls=':', lw=0.6); ax[1].set_xlim(0.25, 512); ax[1].set_ylim(-110, 5); ax[1].set_xlabel('frequency (kHz)'); ax[1].set_ylabel('dB rel. tone')
ax[1].set_title('(b) extracted tile, $-6$ dBFS', fontsize=6.5); ax[1].legend(fontsize=5.2, loc='lower left', frameon=False)
# (c) SNDR vs level
lv = json.load(open(os.path.join(ROOT, 'results/1v8/extra/aux_level.json'))); s7 = json.load(open(os.path.join(ROOT, 'results/1v8/more/fclk_1000_M7.json')))
amps = np.array([0.283, 0.2, 0.1, 0.04, 0.02, 0.01, 0.004]); lev = 20*np.log10(amps/VREF)
med = []; lo = []; hi = []
for a in amps:
    s = ideal(7, a, 60); med.append(np.median(s)); lo.append(np.percentile(s, 5)); hi.append(np.percentile(s, 95))
ax[2].fill_between(lev, lo, hi, color='0.88', label='ideal loop, 5 to 95 %'); ax[2].plot(lev, med, 'k--', lw=0.7, label='ideal, median')
sch = [(lv['m3dBFS']['amp_dBFS'], lv['m3dBFS']['SNDR_dB']), (s7['amp_dBFS'], s7['SNDR_dB']), (lv['m20dBFS']['amp_dBFS'], lv['m20dBFS']['SNDR_dB']), (lv['m40dBFS']['amp_dBFS'], lv['m40dBFS']['SNDR_dB'])]
ax[2].plot(*zip(*sch), 's', color='C0', ms=3, label='schematic, bin 7')
e7 = json.load(open(os.path.join(ROOT, 'layout/tile1x2/pex/results/tt_7/pex_tt_M7.json')))
ex = [(e7['amp_dBFS'], e7['SNDR_dB'])] + [(j['amp_dBFS'], j['SNDR_dB']) for j in (json.load(open(f)) for f in glob.glob(os.path.join(ROOT, 'layout/tile1x2/pex/results/tests/ptest_level_*.json')))]
ex.sort(); ax[2].plot(*zip(*ex), 'o-', color='C3', ms=3, lw=0.6, label='extracted tile, bin 7')
ax[2].set_xlabel('input level (dBFS)'); ax[2].set_ylabel('SNDR, 4 kHz band (dB)'); ax[2].set_title('(c) SNDR vs level', fontsize=6.5); ax[2].legend(fontsize=5, loc='upper left', frameon=False); ax[2].set_ylim(0, 92)
# (d) all extracted single runs at -6 dBFS vs ideal range
runs = []
for f in sorted(glob.glob(os.path.join(ROOT, 'layout/tile1x2/pex/results/*/pex_*_M*.json'))):
    if f.endswith('_n.json'): continue
    j = json.load(open(f)); s = j['SNDR_dB']
    if s != s: s = 58.5            # tt_14: json NaN (band-edge bug), own bin sum
    runs.append((os.path.basename(os.path.dirname(f)), j['corner'], j['M'], s, os.path.basename(os.path.dirname(f)) == 'tt_14'))
rng2 = {M: np.percentile(ideal(M, 0.2, 300), [5, 95]) for M in range(4, 14)}
runs = [r for r in runs if r[0] != 'tt_9' and 4 <= r[2] <= 13]   # tt_9 = tt_9_rerun (same run twice); bins 3 and 14 are outside the 4..13 the SNDR script measures correctly
tt = sorted([r for r in runs if r[1] == 'tt'], key=lambda r: r[2]); co = sorted([r for r in runs if r[1] != 'tt'], key=lambda r: ['ss', 'sf', 'fs', 'ff'].index(r[1]))
xt = list(range(len(tt))); xc = [len(tt) + i for i in range(len(co))]
ax[3].fill_between(xt, [rng2[r[2]][0] for r in tt], [rng2[r[2]][1] for r in tt], color='0.85', step='mid', label='ideal loop, 5 to 95 % (per bin)')
for x_ in xc: ax[3].plot([x_, x_], rng2[9], color='0.7', lw=3, solid_capstyle='butt')
ax[3].plot(xt, [r[3] for r in tt], 'o', color='C3', ms=3.5, label='extracted, TT (one run per bin)')
ax[3].plot(xc, [r[3] for r in co], 's', color='C2', ms=3.5, label='extracted, corners, bin 9')
nc = [(xt[[r[2] for r in tt].index(int(f.split('_M')[1].split('_')[0]))], json.load(open(f))['SNDR_dB']) for f in sorted(glob.glob(os.path.join(ROOT, 'layout/tile1x2/pex/results/tt_*_n/pex_tt_M*_n.json')))]
ax[3].plot(*zip(*nc), 'D', color='C1', ms=3.5, label='no parasitic C')
ax[3].set_xticks(xt + xc); ax[3].set_xticklabels([str(r[2]) for r in tt] + [r[1] for r in co], rotation=90, fontsize=5)
ax[3].set_ylabel('SNDR (dB)'); ax[3].set_xlabel('tone bin (TT) / corner'); ax[3].set_title('(d) all tile runs, $-6$ dBFS', fontsize=6.5); ax[3].set_ylim(35, 95); ax[3].legend(fontsize=5, loc='upper left', frameon=False)
for e in ('pdf', 'png'): fig.savefig(os.path.join(ROOT, 'figures/paper_1v8_fig2.' + e), dpi=300)
print({M: [round(v,1) for v in r] for M, r in rng2.items()}); print('level ideal med', [round(x, 1) for x in med]); print('runs', [(r[0], round(r[3], 1)) for r in runs])
