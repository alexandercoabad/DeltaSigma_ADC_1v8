# Extracted 1x2 tile: closed-loop SNDR (GitHub Actions `pex-1x2`, 15 results and 1 case without result)

What was simulated: `tile.gds` of the 1x2 tile without the hardened decimator macro, Magic flat extraction with substrate and coupling capacitance (303 capacitors, no wire resistance), the standard-cell clock generator as a **schematic** on the phase nets, ideal vin/vrp/vrn, 10 GOhm out-g leak, 4096 samples, 0.2 V sine (-6 dBFS), OSR 128, 1.024 MHz. See `README.md` in this folder for the exact setup and what is not modelled. Raw files: `results/<case>/` (json, spectrum `_P.npy`, 120-cycle sanity log, cap report).

| case | corner / T / VDD | tone bin (Hz) | SNDR (dB) | SFDR (dB) | note |
|---|---|---|---|---|---|
| tt_3 | tt / 27 C / 1.8 V | 3 (750) | 43.14 | 51.00 | broadband in-band noise, no single spur |
| tt_5 | tt / 27 C / 1.8 V | 5 (1250) | 55.31 | 58.53 | clean spectrum |
| tt_6 | tt / 27 C / 1.8 V | 6 (1500) | 44.89 | 51.61 | broadband |
| tt_7 | tt / 27 C / 1.8 V | 7 (1750) | 55.50 | 57.41 | |
| tt_8 | tt / 27 C / 1.8 V | 8 (2000) | 49.70 | | limited by the 2nd harmonic at bin 16 (band edge) |
| tt_9 | tt / 27 C / 1.8 V | 9 (2250) | **41.64** | 48.18 | **repeated exactly on a second runner run (41.64, same default solver)** |
| tt_10 | tt / 27 C / 1.8 V | 10 (2500) | 58.97 | 62.91 | clean |
| tt_11 | tt / 27 C / 1.8 V | 11 (2750) | 40.76 | 49.09 | broadband, highest at bins 13 to 16 |
| tt_12 | tt / 27 C / 1.8 V | 12 (3000) | 48.97 | 57.49 | |
| tt_13 | tt / 27 C / 1.8 V | 13 (3250) | 65.05 | 66.83 | cleanest run so far |
| tt_14 | tt / 27 C / 1.8 V | 14 (3500) | 62.23 (recomputed, see note; the json says NaN) | 67.54 | band-edge tone, see note below |
| ss_9 | ss / 125 C / 1.62 V | 9 (2250) | 60.05 | 65.08 | |
| fs_9 | fs / 27 C / 1.8 V | 9 (2250) | 60.09 | 65.02 | |
| sf_9 | sf / 27 C / 1.8 V | 9 (2250) | 57.85 | 61.23 | |
| ff_9 | ff / -40 C / 1.98 V | 9 (2250) | 58.59 | 62.22 | second run (artifacts `pex-ff_9`, two identical copies; the first attempt had hit the run limit, `results/ff_9_noresult`) |
| tt_9_n | tt / 27 C / 1.8 V | 9 (2250) | **56.87** | 60.56 | same netlist **without the 303 parasitic capacitors** (`results/tt_9_n`) |
| tt_11_n | tt / 27 C / 1.8 V | 11 (2750) | **62.21** | 67.03 | same netlist without the 303 parasitic capacitors (`results/tt_11_n`) |

The loop ran in the first four cases: bit density 0.66 over the first 120 cycles (the input is on the rising part of the tone, expected 0.5 + 0.25 sin), `out` 0.22 to 1.13 V, vcm 0.66 to 0.74 V over these corners.

## Read this before quoting the numbers
* **tt SNDR depends strongly on the tone: 11 tones from bin 3 to 14 give 40.8 to 65.1 dB (median 49.7, mean 51.5).** Bins 9 (41.64, reproduced exactly on a second run), 11 (40.76), 3 (43.14) and 6 (44.89) are all low, bins 13 (65.05), 14 (62.2, band edge), 10 (58.97) and 5/7 (55.3/55.5) are high or moderate. So bin 9 is **not an isolated outlier**: the extracted tile's tt SNDR is, at this level of testing, a wide distribution over tones and not a single number. All runs used the default solver. The low cases show extra noise spread over the band, not a single spur, and I have not found the mechanism. For comparison, the schematic of the same loop at a 1 MHz clock gives 59.9 / 59.1 / 60.6 / 62.5 dB at bins 5 / 7 / 9 / 11 (`docs/MORE_TESTS_RESULTS.md`), against 55.3 / 55.5 / 41.6 / 40.8 on the extracted tile, so at some tones the extracted tile is 5 to 20 dB worse than its schematic. The schematic's own sensitivity to a 0.5 % change of the stimulus (SD 2.6 dB) is far smaller than this tone-to-tone spread of the extracted tile (SD about 8 dB), so chaos alone, as measured at the schematic, does not explain it. Candidate causes inside the capacitance set (untested): the clock coupling into vcm (cc to vcm 4.3 fF) and the 194 fF g-to-out coupling. **Update 22 Dec, `pex-tests` and the no-capacitor runs (`TESTS_RESULTS.md`): without the 303 parasitic capacitors bins 9 and 11 give 56.87 and 62.21 dB (41.64 and 40.76 with them), so the extracted capacitance causes the two low tones, not the comparator, the clock-generator netlist or the solver; which capacitor is not known. The extracted tile is also much more sensitive than the schematic: bin 9 with amplitude 0.1995 / 0.2005 V or vref 0.399 / 0.401 V gives 63.0 / 50.9 / 42.1 / 44.3 dB (with the nominal 41.64: SD 9.0 dB, schematic 2.6).** The 10 GOhm leak is not the limit (bin 7: 53.3 and 51.6 dB with 1 and 100 TOhm, against 55.5).
* **tt_14's json SNDR is NaN.** `analyze.sndr` subtracted the full 7-bin tone window from the in-band power, but for a tone at bin 14 the window reaches bin 17, above the 16-bin band, so the noise came out negative. Fixed in `dsm1/sim/analyze.py` (the tone window is cut at the band edge for the noise sum); results for tones up to bin 13 are unchanged (tt_13 still 65.05 dB). Recomputed from the saved bits: tt_14 = 62.23 dB, SFDR 67.54 dB. A tone at the band edge loses the part of its Hann skirt above the band, so treat this value as less reliable than the others (my earlier hand bin sum gave 58.5 dB, with another window convention).
* Single runs. Several dB of run-to-run spread is normal for this loop in the earlier work, so do not rank 60.05 against 60.09 dB, and do not read the ss/fs results as a corner guarantee. -40 C and 110 C were not run.
* Capacitance only: no wire resistance, no mismatch, no noise, no supply bounce. The decimator and the clock generator's own layout are not in the extracted loop (clock generator = schematic).
* Nothing here is silicon.

## What the extraction says about the layout (`results/*/cap_report.txt`, identical in all four)
* Summing node g: 27 fF to substrate, 194 fF to out (parallel to Ci = 4 pF, +4.8 %).
* t to b (Cs = 2 pF): 96 fF (+4.8 %), the same percentage, so Cs/Ci is unchanged to first order.
* out: 67 fF to substrate; b 28 fF; t 12 fF; vcm 12 fF; the largest clock-to-signal coupling is cc to vcm, 4.3 fF.

## Extracted tile against the schematic, tone by tone (tt, 27 C, 1.8 V)
| tone bin | extracted tile (`pex-1x2`) | schematic, ideal comparator and clock |
|---|---|---|
| 5 | 55.31 | 59.9 (1.0 MHz clock, `fclk_1000`) |
| 6 | 44.89 | 61.6 (`retest_tones`, Gear) |
| 7 | 55.50 | 59.1 (1.0 MHz clock) |
| 8 | 49.70 | 60.5 (`retest_tones`) |
| 9 | 41.64 | 60.6 (1.0 MHz clock) |
| 10 | 58.97 | 61.4 (`retest_tones`) |
| 11 | 40.76 | 62.5 (1.0 MHz clock) |
| 12 | 48.97 | 63.5 (`retest_tones`) |
| 13 | 65.05 | 50.6 (`retest_tones`) |
| mean of these nine | 51.2 | 60.0 |

The extracted tile is lower on average by about 9 dB and lower at 8 of the 9 tones (bin 13 is the exception, and 10, 5 and 7 are within 2 to 4.6 dB). The schematic column mixes a 1.0 MHz clock (not the 1.024 MHz of the tile runs) and the Gear solver, so it is indicative. The ideal first-order loop alone spreads by SD 2.2 to 3.4 dB over 300 random starts (`aux_spread`), and the schematic's tt bin 9 moves by 6.9 dB for a 0.5 % stimulus change (`sens_tt9`); neither comes near a 20 dB difference at bins 9 and 11. Candidate causes that would need a test (none has been run): the extracted wiring capacitance (4.8 % more on g/out and on Cs), the phase-to-signal coupling, the standard-cell clock generator's timing against the schematic custom clock (the schematic with the standard-cell clock gives 58.5 dB at tt bin 9, `std_tt_9`, so the clock alone is not it). `layout/tile1x2/pex/pex_tests.py` has a `sens_*` and a 4-case `fclk_*` set for the extracted tile to look at this.

## Tests on the extracted tile
INL, two-tone, amplitude sweep, level, clock frequency, leak, power, PSRR, idle and the stimulus sensitivity have run (workflow `pex-tests`): see `TESTS_RESULTS.md` (raw files `results/tests/`). Extracted tile INL: gain error -0.28 %, max 1.93 LSB at 0 V; two-tone IM3 -72 / -56 dBc; amplitude sweep flat near 50 dB above -12 dBFS; -40 dBFS 14 dB; 48.6 uA, 87.5 uW.

## Not yet run on the extracted tile
The hardened clock generator in the loop, -40 C and 110 C, power and the tests above at other corners, and the search for the capacitor that causes the low tones (remove the 303 in groups). Schematic-level results of the same tests: `docs/ALL_TESTS_RESULTS.md`.
