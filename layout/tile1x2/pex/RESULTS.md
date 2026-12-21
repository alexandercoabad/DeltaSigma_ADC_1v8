# Extracted 1x2 tile: closed-loop SNDR (GitHub Actions `pex-1x2`, 4 cases)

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
| tt_14 | tt / 27 C / 1.8 V | 14 (3500) | json: NaN (script bug at the band edge), 58.5 from my own bin sum | 67.54 | see note below |
| ss_9 | ss / 125 C / 1.62 V | 9 (2250) | 60.05 | 65.08 | |
| fs_9 | fs / 27 C / 1.8 V | 9 (2250) | 60.09 | 65.02 | |
| sf_9 | sf / 27 C / 1.8 V | 9 (2250) | 57.85 | 61.23 | |
| ff_9 | ff / 27 C / 1.8 V | 9 (2250) | no result | | hit the run limit; only the 120-cycle sanity log exists |

The loop runs in all four cases: bit density 0.66 over the first 120 cycles (the input is on the rising part of the tone, expected 0.5 + 0.25 sin), `out` 0.22 to 1.13 V, vcm 0.66 to 0.74 V over these corners.

## Read this before quoting the numbers
* **tt SNDR depends strongly on the tone: 11 tones from bin 3 to 14 give 40.8 to 65.1 dB (median 49.7, mean 51.1).** Bins 9 (41.64, reproduced exactly on a second run), 11 (40.76), 3 (43.14) and 6 (44.89) are all low, bins 13 (65.05), 10 (58.97) and 14 (about 58.5) are high. So bin 9 is **not an isolated outlier**: the extracted tile's tt SNDR is, at this level of testing, a wide distribution over tones and not a single number. All runs used the default solver. The low cases show extra noise spread over the band, not a single spur, and I have not found the mechanism. For comparison, the schematic of the same loop at a 1 MHz clock gives 59.9 / 59.1 / 60.6 / 62.5 dB at bins 5 / 7 / 9 / 11 (`docs/MORE_TESTS_RESULTS.md`), against 55.3 / 55.5 / 41.6 / 40.8 on the extracted tile, so at some tones the extracted tile is 5 to 20 dB worse than its schematic. The schematic's own sensitivity to a 0.5 % change of the stimulus (SD 2.6 dB) is far smaller than this tone-to-tone spread of the extracted tile (SD about 8 dB), so chaos alone, as measured at the schematic, does not explain it. Candidate causes (none tested): the clock coupling into vcm (cc to vcm 4.3 fF), the 194 fF g-to-out coupling, the 10 GOhm leak and a start-up transient of the extracted netlist. The amplitude-perturbation cases (`tt_9_a0.199` and so on) are the next test.
* **tt_14's json SNDR is NaN.** A bug in the SNDR calculation when the tone is near the band edge; the SFDR (67.54 dB) is valid, and my own bin sum gives about 58.5 dB. The script should be fixed before this number is quoted.
* Single runs. Several dB of run-to-run spread is normal for this loop in the earlier work, so do not rank 60.05 against 60.09 dB, and do not read the ss/fs results as a corner guarantee. ff (no result: run limit), -40 C and 110 C were not usable or not run.
* Capacitance only: no wire resistance, no mismatch, no noise, no supply bounce. The decimator and the clock generator's own layout are not in the extracted loop (clock generator = schematic).
* Nothing here is silicon.

## What the extraction says about the layout (`results/*/cap_report.txt`, identical in all four)
* Summing node g: 27 fF to substrate, 194 fF to out (parallel to Ci = 4 pF, +4.8 %).
* t to b (Cs = 2 pF): 96 fF (+4.8 %), the same percentage, so Cs/Ci is unchanged to first order.
* out: 67 fF to substrate; b 28 fF; t 12 fF; vcm 12 fF; the largest clock-to-signal coupling is cc to vcm, 4.3 fF.

## Not yet run on the extracted tile
The new tests (`more-tests`, results in `docs/MORE_TESTS_RESULTS.md`) ran on the schematic, except `dec_pex` which uses the bit streams above. INL, two-tone, amplitude sweep, power and the stimulus-sensitivity test (amplitude 0.1990 to 0.2010 V at tt bin 9) have not been run on the extracted tile; that needs the `pex-1x2` workflow extended with these stimuli.
