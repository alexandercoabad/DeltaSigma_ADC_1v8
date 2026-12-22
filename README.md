![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/ci/badge.svg)

# Delta-sigma ADC with CIC2 decimator on Sky130, built with open tools

Entry to the SMACD 2027 Open-Source Design Challenge. Tiny Tapeout design `tt_um_alexandercoabad_dsm_adc`: a first-order, 1-bit switched-capacitor delta-sigma modulator and a 2nd-order CIC decimator (R = 128, OSR 128, 1.024 MHz clock, 4 kHz band, 10-bit code at 8 kS/s), **1.8 V only, 1x2 analog tile** (161 x 225.76 um, Sky130A, template `tt_analog_1x2.def`, VDPWR/VGND, `uses_vapwr: false`).

This is the 1.8 V repository (no DOI yet). The 3.3 V versions are separate repositories: half-size OTA `alexandercoabad/DeltaSigma_ADC` (DOI 10.5281/zenodo.25430670, the checked baseline) and full-size `dsm_adc` (DOI 10.5281/zenodo.25172428). The previous README of this repository (2x2 tile, 3.3 V text) is `docs/README_3v3_history.md`.

## Status (22 Dec 2026)

| item | state |
|---|---|
| Tiny Tapeout precheck, 1x2 tile | **19 of 19 passed** (GitHub Actions `gds`; pin and power-pin checks needed the VDPWR/VGND rails to reach within 10 um of the top edge, now y = 4 to 221.76 um, and no VAPWR in `src/project.v`) |
| Layout checks (local, `layout/tile1x2/check_tile.sh`) | Magic DRC 0, KLayout official deck 0 items, flat Netgen LVS match, 6 of 6 injected faults detected, all nets routed. The LVS of the cropped decimator macro itself is a reference extracted from the macro GDS (the macro was LVS-checked as a whole in its own hardening run, the crop was checked only by these tile checks) |
| Decimator + clock generator | one hardened Tiny Tapeout macro (`layout/dec_clk`, 86-cell standard-cell clock generator + CIC2): precheck 19/19, gate-level test 4/4, 72 delay cells survive, hold buffers only in the decimator. Phase dead time between the clock phases, from the flow's SDF (`layout/dec_clk/sdf_timing`): smallest 4.67 ns at tt, 9.55 ns at ss, 3.09 ns at ff; setup/hold met at 9 corners |
| Extracted-netlist SNDR, 1x2 tile (capacitance only, clock generator as schematic) | **tt, 11 tones (bins 3 to 14): 40.8 to 65.1 dB, median 49.7, mean 51.5; over the nine tones 5 to 13 mean 51.2 dB** (schematic 60.0); bins 3/5/6/7/8/9/10/11/12/13/14: 43.1 / 55.3 / 44.9 / 55.5 / 49.7 / 41.6 / 59.0 / 40.8 / 49.0 / 65.1 / 62.2 dB (bin 14 recomputed after fixing `analyze.sndr`, less reliable at the band edge). Bin 9 at ss 125 C 1.62 V / ff -40 C 1.98 V / fs / sf: 60.1 / 58.6 / 60.1 / 57.9 dB. **Same netlist without the 303 parasitic capacitors: 56.9 dB (bin 9) and 62.2 dB (bin 11)**, so the extracted capacitance may be the cause, but this is not shown: the five with-capacitor bin-9 runs already span 41.6 to 63.0 dB, which contains both no-capacitor results (five perturbed no-capacitor runs at bin 9 are the test). Bin 9 with +-0.25 % amplitude or vref: 63.0 / 50.9 / 42.1 / 44.3 dB (SD 9.0 dB; schematic 2.6). Single runs; `layout/tile1x2/pex/RESULTS.md`, `layout/tile1x2/pex/TESTS_RESULTS.md` |
| More tests (`more-tests`, schematic unless stated; `docs/MORE_TESTS_RESULTS.md`) | tt bin 9 changes 55.3 to 62.2 dB (SD 2.6) for 0.5 % changes of amplitude or vref; clock sweep 0.5 to 2.5 MHz: 56 to 63 dB up to 1.5 MHz, 46 to 59 dB at 2.5 MHz; decimated SNDR of the extracted bit streams 37.6 to 54.0 dB (CIC2 droop and aliasing); RTL bit-exact with the model; no setup/hold violation at 9 corners (worst hold 0.117 ns). `all-tests` then ran the linearity, power, corner and `aux_*` tests on the schematic (`docs/ALL_TESTS_RESULTS.md`): INL 0.8 LSB (10 bit), IM3 -63 to -71 dBc, tt supply current 45 uA, tt -40 C and fs corner show bins at 42-49 dB. **Extracted tile** (`pex-tests`, `layout/tile1x2/pex/TESTS_RESULTS.md`): INL max 1.93 LSB at 0 V (gain -0.28 %), IM3 -72/-56 dBc, amplitude sweep flat near 50 dB above -12 dBFS (schematic 67 dB at -1 dBFS), -40 dBFS 14 dB, 48.6 uA / 87.5 uW, PSRR 49.8 dB. **Not yet run (workflows prepared, `docs/REMAINING_TESTS.md`): `std_ss_9`, `std_sf_9`, `std_fs_9` and the hardened clock generator in the loop (`slow-tests`, `pex-hardclk`), the extracted tile at other corners (`pex-corners`, `pex-tests` with `<case>@<corner>`), the search for the capacitor that causes the loss (`pex-capsearch`), and a longer re-measurement of the INL point at 0 V (`pex-tests` `inlhold_*`, `inldith_*`; the 1.93 LSB point is possibly ripple-limited, not confirmed).** |
| `retest.yml` cases, `tile1v8` CI job on the 1x2 tile | not run |
| Silicon | nothing measured |

## Intended use (simulation only, nothing measured on silicon)
A slow-signal ADC: 4 kHz band, 8 kS/s, about 8 ENOB expected on the extracted tile (SNDR 41 to 65 dB depending on the tone, mean 51 dB; the ideal first-order limit at -6 dBFS is about 60 dB), DC INL within about 0.6 LSB at 16 of 17 levels, 45 to 50 uA at 27 C. Fits temperature, battery, position and other slow sensors with software gain/offset calibration and an external anti-alias filter; does not fit audio, vibration above a few kHz or biosignals. Details and limits: `docs/INTENDED_USE.md`.

## What the tile contains
Modulator (OTA = self-biased inverter, WN/WP 20/20 um, L 0.5 um; Cs 2 pF, Ci 4 pF MIM; six transmission gates; vcm replica; StrongARM comparator) and the hardened decimator/clock-generator macro cropped to 87 um height at the top of the tile. Common mode vcm is made on chip (about 0.68 V) and measured on ua[3]; the DAC levels are vcm +- 0.4 V from ua[1]/ua[2]; the input is on ua[0]; the 1.024 MHz clock on ua[4]. Pin list: `info.yaml`, `docs/info.md`.

## Where things are
| path | content |
|---|---|
| `info.yaml`, `src/project.v`, `gds/`, `lef/` | Tiny Tapeout submission files (GDS and LEF of the 1x2 tile) |
| `layout/tile1x2/` | tile router (`topdef.py`, `top_route.py`), checks (`check_tile.sh`), extraction and SNDR (`pex/`, results in `pex/RESULTS.md`) |
| `layout/dec_clk/` | hardened decimator + clock generator macro and its crop for the tile |
| `layout/ota`, `vcm`, `comparator`, `tg`, `mim` | analog blocks, each with DRC/LVS |
| `docs/` | `info.md` (Tiny Tapeout page), `SIZING_1V8.md`, `PORT_STATUS.md`, `TT_PORT_NOTES.md`, `INTENDED_USE.md`, `MORE_TESTS_RESULTS.md`, `ALL_TESTS_RESULTS.md` (schematic-level test results), `REMAINING_TESTS.md` (how to run the open tests) |
| `paper/` | the SMACD paper (4 pages), updated 22 Dec 2026 for the 1.8 V 1x2 tile, the hardened macro and the extracted results (single runs; the open questions are stated in it). The PDF is built from `paper_main.tex`; check the page count after any edit |
| `.github/workflows/` | `gds` (precheck), `ci`/`pipeline` (checks), `pex-1x2` (extracted SNDR, manual, about 2 h per case), `pex-tests` (INL, two-tone, amplitude, power, ... on the extracted tile; `<case>@<corner>`), `pex-corners`, `pex-hardclk` (hardened clock generator in the extracted loop), `pex-capsearch` (which of the 303 capacitors causes the loss), `all-tests`, `more-tests`, `extra-tests`, `slow-tests`, `std-clk`, `retest` (schematic level, manual) |

## Reproduce
`bash layout/tile1x2/check_tile.sh` (about 5 min, needs Magic, KLayout, Netgen and the PDK pinned in `tools/setup_open_pdks.sh`); `bash layout/tile1x2/pex/run_pex.sh extract` (seconds); the SNDR runs are GitHub workflows because each takes hours.

## Honest limits
All SNDR numbers are single transistor-level runs with parasitic capacitance only (no wire resistance, mismatch, noise or supply bounce) and with ideal sources; this loop is chaotic and single runs spread by several dB, so differences of a few dB are not rankable, and the large tone-to-tone spread of the extracted tile at tt (40.8 to 65.1 dB) is an open question. The clock generator in the extracted loop is a schematic. The 1.8 V tile has no DOI, silicon result or thermal-noise study. Numbers quoted for the 3.3 V tile in the archived README do not apply to this tile.
