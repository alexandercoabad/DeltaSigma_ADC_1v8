"""Second harmonic of the extracted-tile runs: HD2 bin 2M against the signal, against the local floor, and against the amplitude.
usage: python3 tools/hd2_cold.py DIR [DIR ...]     (DIRs hold pex_*_P.npy and pex_*.json; the power spectrum is the 2049-bin rfft of the 4096-clock bitstream, 250 Hz per bin)
HD2 = sum of bins 2M-1..2M+1 (Hann leakage), floor = median of bins 2M-6..2M+6 without 2M-1..2M+1, times 3."""
import sys, glob, json, numpy as np
rows = []
for d in sys.argv[1:]:
    for p in sorted(glob.glob(d + '/**/pex_*_P.npy', recursive=True)):
        j = json.load(open(p.replace('_P.npy', '.json'))); P = np.load(p); M = j['M']; A = j['vin_amp']; k = 2 * M
        sig = P[M - 1:M + 2].sum(); pk = P[k - 1:k + 2].sum()
        fl = np.median(P[[x for x in range(k - 6, k + 7) if abs(x - k) > 1 and x > 0]]) * 3
        db = lambda x: 10 * np.log10(x / sig)
        rows.append((j['temp'], M, A, j['SNDR_dB'], k, db(pk), db(fl), db(pk) - db(fl), db(pk) + 20 * np.log10(A / 0.2)))
print('T[C]  bin  amp[V]  SNDR  HD2bin  HD2[dBc]  floor[dBc]  prominence[dB]  HD2 re 0.2 V signal [dB]')
for r in sorted(set(rows)): print('%5.0f %4d %7.4f %6.1f %6d %9.1f %10.1f %14.1f %12.1f' % r)
