# Extracted 1x2 tile: new tests (workflow `pex-tests`, run 22 Dec 2026)

Raw files: `results/tests/ptest_*.json` (29 files) in this folder. Same extracted netlist as `RESULTS.md` (303 parasitic capacitors, real extracted comparator, standard-cell clock generator as a schematic, ideal sources, hardened macro not in the loop), tt 27 C 1.8 V, N = 4096, single runs, rleak 10 GOhm unless stated. Workflow `.github/workflows/pex-tests.yml`, script `layout/tile1x2/pex/pex_tests.py` (cases as listed there), INL merged by `pex_merge.py`; the artifacts are `pex-tests-<case>` and `pex-tests-collected`. INL: 6 jobs of 2 to 3 levels, 768 clocks per level, CIC2 model, first 2 codes dropped, units LSB of the 10-bit output code. The no-capacitor cases `tt_9_n` and `tt_11_n` are `pex-1x2` cases (`run_pex.sh`, suffix `_n`).

## Same netlist without the 303 parasitic capacitors (`tt_9_n`, `tt_11_n`; MIM capacitors stay)
| tone bin | with parasitic C | without parasitic C | SFDR without (dB) |
|---|---|---|---|
| 9 | 41.64 dB | **56.87 dB** | 60.56 |
| 11 | 40.76 dB | **62.21 dB** | 67.03 |

Both low bins recover by 15 and 21 dB (default solver, deterministic). Both values lie inside the schematic's range. This points to the **extracted capacitance** (the comparator, the clock generator netlist and the solver are not the cause at these two runs). It is not proof: repeats on 23 Dec showed that a 0.25 % change of amplitude or Vref moves a run by up to 24 dB (`RESULTS_RUN3.md`). Which capacitor is not known (candidates, untested: 194 fF g-to-out = +4.8 % of Ci; cc-to-vcm coupling 4.3 fF). Two single runs; chaos limits how far they can be pushed (next table).

## Sensitivity of bin 9 to a 0.25 % stimulus change (extracted)
| change | SNDR (dB) | SFDR (dB) |
|---|---|---|
| amplitude 0.1995 V | 63.01 | 66.16 |
| nominal (`tt_9`) | 41.64 | 48.18 |
| amplitude 0.2005 V | 50.90 | 56.02 |
| vref 0.399 V | 42.06 | 50.46 |
| vref 0.401 V | 44.28 | 52.38 |

Mean 48.4 dB, SD 9.0 dB, range 41.6 to 63.0 dB (schematic, `docs/MORE_TESTS_RESULTS.md` section 1: mean 58.3, SD 2.6). The extracted tile is far more sensitive than the schematic, and a single extracted run at a tone is one draw from a wide distribution. 63.0 dB at 0.1995 V shows that bin 9 can be good.

## Amplitude sweep at bin 5 (extracted)
| amplitude (V) | level (dBFS) | SNDR (dB) | SFDR (dB) | HD2 (dBc) | HD3 (dBc) | schematic SNDR (dB) |
|---|---|---|---|---|---|---|
| 0.025 | -23.8 | 23.82 | 31.73 | -30.1 | -31.5 | 37.3 |
| 0.05 | -18.1 | 46.47 | 50.97 | -58.4 | -70.9 | 41.4 |
| 0.1 | -12.1 | 49.76 | 53.82 | -56.4 | -57.9 | 51.0 |
| 0.2 (`tt_5`) | -6.0 | 55.31 | 58.53 | -56.0 | -67.9 | 60.7 |
| 0.283 | -3.0 | 51.32 | 53.55 | -61.4 | -51.8 | 63.3 |
| 0.35 | -1.2 | 49.89 | 52.39 | -66.3 | -50.6 | 66.8 |

Above -12 dBFS the extracted SNDR stays near 50 to 55 dB while the schematic keeps rising to 67 dB; HD3 gets worse at large amplitude (-51 dBc). Single runs at one tone, so the shape is indicative.

## Level at bin 7
-40.1 dBFS: 14.26 dB; -19.9 dBFS: 26.51 dB; -6 dBFS (`tt_7`): 55.50 dB; -3.0 dBFS: 43.65 dB. At -40 dBFS the ideal first-order loop gives a median of 13 dB, so the extracted 14 dB matches the ideal loop. The schematic's 31 dB at -40 dBFS (`aux_level`) is higher than the ideal loop, so it is the unusual one.

## INL, 17 DC levels (`ptest_inl_merged.json`, six jobs merged)
Gain error -0.28 % (schematic -0.42 % in `aux_inl`), 1275 codes/V. Max |INL| 1.93 LSB at 0 V; all other 16 levels lie within -0.59 to +0.28 LSB. The 0 V point is a single level and was not repeated. Schematic (`lin_inlcode`, bit-exact CIC2): max 0.69 LSB, gain -0.36 %.

## Two tones (bins 7 and 9, -10.6 dBFS each, extracted)
IM3 -72.1 dBc (bin 5) and -56.2 dBc (bin 11); IM2 -69.8 dBc (bin 2) and -54.9 dBc (bin 16); SNDR 52.35 dB. Schematic: IM3 -71.4 / -63.1, IM2 -63.6 / -51.5, SNDR 51.8.

## Clock frequency (bin 9, the tone frequency scales with the clock)
500 kHz 41.02 dB; 1.5 MHz 62.40; 2 MHz 63.43; 2.5 MHz 63.23 (nominal 1.024 MHz: 41.64). Single runs; the SNDR script keeps OSR 128, so the band follows the clock. The schematic with an ideal clock gives 56 to 63 dB up to 1.5 MHz and 46 to 59 dB at 2.5 MHz (`docs/MORE_TESTS_RESULTS.md` section 2), so the extracted tile is not worse than the schematic at these clocks; the low value belongs to the 1.024 MHz clock / bin 9 combination (and to the 500 kHz point).

## Leak resistor (bin 7)
1 TOhm 53.26 dB, 100 TOhm 51.64 dB, against 55.50 dB with 10 GOhm. The 10 GOhm leak is therefore not what limits the SNDR.

## Power, PSRR, idle
* Power (192 cycles, the whole extracted loop: OTA, vcm replica, comparator, switches, standard-cell clock generator as schematic; **not** the hardened decimator macro): 48.58 uA, 87.5 uW; peak current 2.0 mA. Schematic with real comparator and clock: 49.5 uA, 89.1 uW.
* PSRR (50 mV ripple at 2.75 kHz): 49.8 dB, SNDR with ripple 57.3 dB (schematic: 37.2 dB).
* Idle (zero input): bit density 0.486, largest line -55.3 dBFS at bin 38 (schematic: -65.4 dBFS).

## What this does not show
Single runs; no wire resistance, mismatch, noise or supply bounce; the hardened clock generator and its coupling into the analog blocks are not in the loop; nothing is silicon.
