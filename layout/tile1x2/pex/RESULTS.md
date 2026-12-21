# Extracted 1x2 tile: closed-loop SNDR (GitHub Actions `pex-1x2`, 4 cases)

What was simulated: `tile.gds` of the 1x2 tile without the hardened decimator macro, Magic flat extraction with substrate and coupling capacitance (303 capacitors, no wire resistance), the standard-cell clock generator as a **schematic** on the phase nets, ideal vin/vrp/vrn, 10 GOhm out-g leak, 4096 samples, 0.2 V sine (-6 dBFS), OSR 128, 1.024 MHz. See `README.md` in this folder for the exact setup and what is not modelled. Raw files: `results/<case>/` (json, spectrum `_P.npy`, 120-cycle sanity log, cap report).

| case | corner / T / VDD | tone bin (Hz) | SNDR (dB) | SFDR (dB) | ENOB | amp (dBFS) | vcm (V) |
|---|---|---|---|---|---|---|---|
| tt_7 | tt / 27 C / 1.8 V | 7 (1750) | 55.50 | 57.41 | 8.93 | -6.04 | 0.695 |
| tt_9 | tt / 27 C / 1.8 V | 9 (2250) | **41.64** | 48.18 | 6.62 | -6.05 | 0.695 |
| ss_9 | ss / 125 C / 1.62 V | 9 (2250) | 60.05 | 65.08 | 9.68 | -6.09 | 0.658 |
| fs_9 | fs / 27 C / 1.8 V | 9 (2250) | 60.09 | 65.02 | 9.69 | -6.04 | 0.742 |

The loop runs in all four cases: bit density 0.66 over the first 120 cycles (the input is on the rising part of the tone, expected 0.5 + 0.25 sin), `out` 0.22 to 1.13 V, vcm 0.66 to 0.74 V over these corners.

## Read this before quoting the numbers
* **tt_9 is 14 to 18 dB below the other three runs and the cause is not known.** The netlist is the same as in tt_7, and ss_9 and fs_9 at the same tone are about 60 dB. The spectrum file shows more noise spread over the band (no single large spur), and I could not reproduce the 18 dB gap from the saved spectrum with a simple bin sum, so I cannot say whether it is a real property of this loop at that tone and corner or a bad single run of a loop that is known to be chaotic (earlier schematic runs spread by several dB). It is **not** averaged away or removed here. It needs more tones at tt (bins 5 to 13) or a second start phase to judge.
* Single runs. Several dB of run-to-run spread is normal for this loop in the earlier work, so do not rank 60.05 against 60.09 dB, and do not read the ss/fs results as a corner guarantee. sf, ff, -40 C and 110 C were not run here.
* Capacitance only: no wire resistance, no mismatch, no noise, no supply bounce. The decimator and the clock generator's own layout are not in the extracted loop (clock generator = schematic).
* Nothing here is silicon.

## What the extraction says about the layout (`results/*/cap_report.txt`, identical in all four)
* Summing node g: 27 fF to substrate, 194 fF to out (parallel to Ci = 4 pF, +4.8 %).
* t to b (Cs = 2 pF): 96 fF (+4.8 %), the same percentage, so Cs/Ci is unchanged to first order.
* out: 67 fF to substrate; b 28 fF; t 12 fF; vcm 12 fF; the largest clock-to-signal coupling is cc to vcm, 4.3 fF.
