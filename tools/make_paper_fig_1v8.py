"""Fig. 2 of the 1.8 V port paper: schematic-level SNDR of single runs (tt/ss/ff/sf/fs/110C/-40C, bins 5,7,9,11) against the
ideal first-order loop spread (300 random starts, results/1v8/extra/aux_spread.json). Inputs: results/1v8/extra/* (CI artifacts)."""
import json, glob, re, os, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ex = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'results/1v8/extra')
sp = json.load(open(os.path.join(ex, 'aux_spread.json')))
R = {}
for f in glob.glob(os.path.join(ex, '**/corner_*_M*.json'), recursive=True) + glob.glob(os.path.join(ex, '**/vdd_*_M*.json'), recursive=True):
    m = re.search(r'((?:corner|vdd)_[a-z0-9]+)_M(\d+)\.json$', f); R.setdefault(m.group(1), {})[int(m.group(2))] = json.load(open(f))['SNDR_dB']
bins = [5, 7, 9, 11]
fig, ax = plt.subplots(figsize=(3.45, 2.35))
x = range(4)
ax.fill_between(x, [sp['bin%d' % b]['p5'] for b in bins], [sp['bin%d' % b]['p95'] for b in bins], color='0.85', label='ideal loop 5--95 %')
ax.plot(x, [sp['bin%d' % b]['min'] for b in bins], 'k_', ms=14, label='ideal loop min')
names = [('corner_ss', 'SS 125C 1.62V', 'tab:blue', 'v'), ('corner_ff', 'FF -40C 1.98V', 'tab:red', '^'), ('corner_sf', 'SF', 'tab:green', 's'), ('corner_fs', 'FS', 'tab:purple', 'D'),
         ('corner_t110', 'TT 110C', 'tab:orange', 'o'), ('corner_tm40', 'TT -40C', 'tab:brown', 'P')]
for k, lab, c, mk in names:
    ax.plot([i + (names.index((k, lab, c, mk)) - 2.5) * 0.06 for i in x], [R[k][b] for b in bins], mk, color=c, ms=4, label=lab)
ax.set_xticks(list(x)); ax.set_xticklabels(['5', '7', '9', '11']); ax.set_xlabel('tone bin (1 bin = 250 Hz)'); ax.set_ylabel('SNDR (dB)')
ax.set_xlim(-0.4, 3.4); ax.set_ylim(31, 70); ax.legend(fontsize=5, ncol=3, loc='lower center', frameon=True); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(os.path.join(root, 'figures/paper_1v8_sndr.pdf'))
