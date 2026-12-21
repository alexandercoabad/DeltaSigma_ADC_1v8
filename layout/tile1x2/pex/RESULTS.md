# Extracted 1x2 tile: closed-loop SNDR (GitHub Actions `pex-1x2`, 8 results + 1 without result)

What was simulated: `tile.gds` of the 1x2 tile without the hardened decimator macro, Magic flat extraction with substrate and coupling capacitance (303 capacitors, no wire resistance), the standard-cell clock generator as a **schematic** on the phase nets, ideal vin/vrp/vrn, 10 GOhm out-g leak, 4096 samples, 0.2 V sine (-6 dBFS), OSR 128, 1.024 MHz. See `README.md` in this folder for the exact setup and what is not modelled. Raw files: `results/<case>/` (json, spectrum `_P.npy`, 120-cycle sanity log, cap report).

| case | corner / T / VDD | tone bin (Hz) | SNDR (dB) | SFDR (dB) | note |
|---|---|---|---|---|---|
| tt_5 | tt / 27 C / 1.8 V | 5 (1250) | 55.31 | 58.53 | clean spectrum |
| tt_7 | tt / 27 C / 1.8 V | 7 (1750) | 55.50 | 57.41 | |
| tt_8 | tt / 27 C / 1.8 V | 8 (2000) | 49.70 | | limited by the 2nd harmonic at bin 16 (band edge) |
| tt_9 | tt / 27 C / 1.8 V | 9 (2250) | **41.64** | 48.18 | **repeated exactly on a second runner run (41.64, same default solver)** |
| tt_10 | tt / 27 C / 1.8 V | 10 (2500) | 58.97 | 62.91 | clean |
| ss_9 | ss / 125 C / 1.62 V | 9 (2250) | 60.05 | 65.08 | |
| fs_9 | fs / 27 C / 1.8 V | 9 (2250) | 60.09 | 65.02 | |
| sf_9 | sf / 27 C / 1.8 V | 9 (2250) | 57.85 | 61.23 | |
| ff_9 | ff / 27 C / 1.8 V | 9 (2250) | no result | | hit the run limit; only the 120-cycle sanity log exists |

The loop ran in the first four cases: bit density 0.66 over the first 120 cycles (the input is on the rising part of the tone, expected 0.5 + 0.25 sin), `out` 0.22 to 1.13 V, vcm 0.66 to 0.74 V over these corners.

## Read this before quoting the numbers
* **tt bin 9 (41.64 dB) is reproducible, so it is not a bad random run.** A second runner run, default solver, gave exactly the same 41.64 dB, and the Gear fallback was not involved (`_solver.txt` = default). The loop is deterministic, so the result is a property of this netlist and tone. The bit stream shows no burst: the in-band error is spread over the whole run and the whole band (about 10 times the noise power of the other runs), with a cluster of spectral content near bins 540 to 567 (about 135 to 142 kHz, a limit-cycle-like pattern) that mixes with the tone. The sf run has a similar cluster at 583 to 598 and is clean. I did not identify the mechanism; the working hypothesis is deterministic chaos of the first-order loop (a tone and start phase for which the loop settles into an unlucky pattern), not a layout fault. It is **not** proven. Nothing in the layout points at it and the other tones and corners do not show it, but it was found only at tt bin 9.
* Single runs. Several dB of run-to-run spread is normal for this loop in the earlier work, so do not rank 60.05 against 60.09 dB, and do not read the ss/fs results as a corner guarantee. ff (no result: run limit), -40 C and 110 C were not usable or not run.
* Capacitance only: no wire resistance, no mismatch, no noise, no supply bounce. The decimator and the clock generator's own layout are not in the extracted loop (clock generator = schematic).
* Nothing here is silicon.

## What the extraction says about the layout (`results/*/cap_report.txt`, identical in all four)
* Summing node g: 27 fF to substrate, 194 fF to out (parallel to Ci = 4 pF, +4.8 %).
* t to b (Cs = 2 pF): 96 fF (+4.8 %), the same percentage, so Cs/Ci is unchanged to first order.
* out: 67 fF to substrate; b 28 fF; t 12 fF; vcm 12 fF; the largest clock-to-signal coupling is cc to vcm, 4.3 fF.

## Not yet run on the extracted tile
Extracted-tile runs of the new tests: INL, two-tone, amplitude sweep (HD2/HD3), power and the clock-frequency/sensitivity tests (`tools/more_1v8.sh`, workflow `more-tests`) have not been run on the extracted tile, and the full schematic-level runs are still pending (the scripts were only smoke-tested locally; results will come from workflow `all-tests`). Running them on the extracted tile needs the `pex-1x2` workflow (extended with these stimuli); until then no INL, IM3 or power figure applies to the layout. Only `sfdr_pex` and `dec_pex` use extracted-tile data (the saved bit streams of the pex runs), and they need no new simulation.
