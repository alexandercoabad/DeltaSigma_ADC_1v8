# More tests (workflow `more-tests`, run 22 Dec 2026)

Raw files: `results/1v8/more/` (json, spectra, logs). Scripts: `tools/more_1v8.sh`, `tools/dec_pex.py`, `tools/sta_summary.py`, `model/run_check.py`. All modulator runs are **schematic** (ideal sources, ideal comparator and clock unless stated), tt 27 C 1.8 V, N = 4096, 0.2 V amplitude, single runs. Only `dec_pex` uses the extracted tile, through the bit streams already saved by `pex-1x2`.

## 1. Sensitivity of tt bin 9 to a tiny change of the stimulus (`sens_tt9`)
| change | SNDR (dB) | SFDR (dB) |
|---|---|---|
| amplitude 0.1990 V | 56.04 | 61.08 |
| 0.1995 V | 57.85 | 61.27 |
| 0.2000 V (nominal) | 61.51 | 65.48 |
| 0.2005 V | 58.14 | 62.63 |
| 0.2010 V | 55.30 | 59.17 |
| vref 0.399 V (nominal 0.400) | 62.16 | 64.97 |
| vref 0.401 V | 57.02 | 60.46 |

Seven runs spanning a 0.5 % change of amplitude or 0.25 % change of vref: mean 58.3 dB, SD 2.6 dB, range 55.3 to 62.2 dB (6.9 dB). **One run of this loop has about +-3 dB of uncertainty from a change nobody could measure.** The loop is deterministic but chaotic, so the nominal-input run (61.5 dB) is a lucky one and the mean is the better figure. This supports reporting ranges. It does not explain the extracted tile: the schematic's SD of 2.6 dB is far below the tone-to-tone spread of the extracted tile at tt (40.8 to 65.1 dB over 11 tones, SD about 8 dB, see `layout/tile1x2/pex/RESULTS.md`). A test with the same perturbations on the extracted tile (amplitude 0.1990 to 0.2010 V at tt bin 9) would settle it. It needs `vin_amp=` passed through the `pex-1x2` workflow, which the cases list does not support yet.

## 2. Clock frequency (`fclk_*`, ideal comparator and clock; the tone bin stays the same, so the tone frequency scales with the clock)
| clock | bin 5 | bin 7 | bin 9 | bin 11 |
|---|---|---|---|---|
| 0.5 MHz | 59.68 | 60.78 | 62.90 | 60.88 |
| 1.0 MHz | 59.93 | 59.13 | 60.56 | 62.50 |
| 1.5 MHz | 56.00 | 57.11 | 55.94 | 56.76 |
| 2.0 MHz | 55.31 | **46.67** | 58.36 | 62.06 |
| 2.5 MHz | **46.01** | **46.15** | 53.17 | 59.25 |

With the transistor-level comparator and clock generator in the loop (Gear solver, reltol 1e-4, bin 9 only): 1.5 MHz 59.67 dB, 2.0 MHz 62.26 dB.

Reading: the modulator holds 56 to 63 dB up to 1.5 MHz, so there is margin above the 1.024 MHz design clock of about 1.5 times; from 2 MHz some tones drop to 46 to 47 dB and at 2.5 MHz three of four are below 54 dB, which is consistent with the OTA no longer settling in half a clock period, but I have not checked the settling directly. The real-comparator runs are single points and do not contradict the ideal ones. The 1.024 MHz design point itself is not in this table.

## 3. Decimated output (`dec_pex`, bit-exact CIC2 model, R = 128, 10-bit code, extracted-tile bit streams)
| case | tone bin | modulator SNDR in the json | bit-stream FFT | decimated SNDR |
|---|---|---|---|---|
| tt_5 | 5 | 55.31 | 54.8 | 54.0 |
| tt_8 | 8 | 49.70 | 49.6 | 39.7 |
| tt_9 (rerun) | 9 | 41.64 | 40.1 | 37.6 |
| tt_10 | 10 | 58.97 | 58.2 | 50.3 |
| sf_9 | 9 | 57.85 | 57.1 | 48.1 |

The decimated SNDR is lower than the modulator SNDR, by 1 dB at bin 5 and up to 10 dB at bins 8 to 10. This is mostly the CIC2 filter: its droop and aliasing near the band edge cost SNDR for the higher tones (the ideal loop through the same decimator gives 42.9 dB over the whole 0 to 4 kHz band on a 120-sample record, `cic_rtl`). The method is rough (a three-parameter sine fit on 30 codes), so the figures are indicative. For the paper: the modulator's SNDR is not the SNDR of the 8 kS/s output word; state which one is meant. The 10-bit output word is a format and not a resolution claim.

## 4. RTL against the bit-exact model (`cic_rtl`)
The RTL (Icarus) and the CIC2 model agree exactly on all 128 output words and on the 10-bit code. This checks the RTL against my model, which is itself not an independent reference: both were written from the same CIC2 definition.

## 5. Setup/hold of the hardened macro (`sta_summary`, from the hardening flow's own metrics)
| corner | worst setup (ns) | worst hold (ns) |
|---|---|---|
| ss 100 C 1.60 V (min / nom / max) | 5.17 / 5.12 / 5.06 | 0.929 / 0.934 / 0.940 |
| tt 25 C 1.80 V | 10.46 / 10.43 / 10.40 | 0.332 / 0.336 / 0.341 |
| ff -40 C 1.95 V | 12.51 / 12.49 / 12.47 | 0.117 / 0.119 / 0.121 |

No setup or hold violation at any of the nine corners; total negative slack 0. The smallest margin is hold at ff, 0.117 ns. These are the flow's pre-silicon estimates with its own extraction, for the macro including its clock generator; they say nothing about the analog tile, and the dead time between clock phases is still not reported.

## 6. Results that arrived later (workflow `all-tests`, 22 Dec 2026)
`lin_twotone`, `lin_ampsweep`, `lin_inlcode`, `power_*` and `sfdr_pex` have run; the numbers are in `docs/ALL_TESTS_RESULTS.md`, together with the corner, supply, amplitude, mismatch and `aux_*` tests. Still not run: `sens_std_tt9`, and `std_ss_9`, `std_sf_9`, `std_fs_9` (no result: the jobs did not finish). None of the new tests has been run on the extracted tile; the workflow `pex-tests` (`layout/tile1x2/pex/pex_tests.py`) is prepared for that.
