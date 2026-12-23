# Project history and design rationale: Sky130 delta-sigma ADC (SMACD 2027 entry)

Author: Alexander Co Abad, Department of Electronics, Computer and Electrical Engineering, De La Salle University, Manila. Written 21 Dec 2026, updated 23 Dec 2026, as long-form documentation that the 4-page paper cannot hold. Every number below comes from a file in one of the three repositories (paths given); nothing here is a silicon result. Where something is not measured, it says so.

## 1. What the project is

A first-order, 1-bit switched-capacitor delta-sigma modulator followed by a 2nd-order CIC decimator (R = 128), built with open tools (Sky130, Magic, KLayout, Netgen, ngspice, the Tiny Tapeout/LibreLane flow) and submitted as a Tiny Tapeout analog tile, `tt_um_alexandercoabad_dsm_adc`, to the SMACD 2027 Open-Source Design Challenge. Clock 1.024 MHz, oversampling ratio 128, 4 kHz signal band, a 10-bit output word at 8 kS/s. The ideal resolution of this architecture is about 9.2 ENOB at -6 dBFS (57.3 dB); the 10-bit word is a format, not a resolution claim.

The modulator is deliberately simple: a self-biased CMOS inverter as the integrator amplifier, Cs = 2 pF and Ci = 4 pF MIM capacitors, six transmission-gate switches, a StrongARM comparator, a common-mode (vcm) replica of the inverter, and a clock generator that makes the non-overlapping phases.

## 2. The three repositories, and why there are three

| repository | supply | OTA | status | DOI |
|---|---|---|---|---|
| `dsm_adc` (full-size, "fallback") | 3.3 V | WN 32 / WP 128 um, L 2 um | first complete tile, precheck passed; kept as fallback | 10.5281/zenodo.25172428 |
| `alexandercoabad/DeltaSigma_ADC` (half-size, baseline) | 3.3 V | WN 16 / WP 64 um, L 2 um | checked baseline: precheck 19/19 (gds run #67), CI four jobs green (run #62), same commit 92ef320 | 10.5281/zenodo.25430670 |
| `alexandercoabad/DeltaSigma_ADC_1v8` (this repository) | 1.8 V only | WN/WP 20/20 um, L 0.5 um (01v8 core devices) | 1x2 tile, precheck 19/19, local DRC/LVS clean; extracted SNDR started; no DOI yet | none |

### 2.1 Origin: a 3.3 V modulator for Chipalooza
The modulator was first built around the amplifier work of the Chipalooza Challenge 4 entry (a Sky130 programmable-gain inverter amplifier, co-authored with I. R. Sta Rita, itself a second version of the Tiny Tapeout amplifier `tt_um_alexandercoabad_mixedsignal`). That core is the 3.3 V thick-oxide (`g5v0d10v5`) inverter amplifier, so the first modulator ran from a 3.3 V analog rail with DAC levels of vcm +- 0.8 V. The modulator was submitted to Chipalooza and was not selected. The work was then redirected to the SMACD 2027 Open-Source Design Challenge, which asks for an open-source design with a paper and a public repository.

Credit and limits of the reused part (stated in the repository README): only the amplifier core and the transmission gate are reused; the v1 amplifier (1.8 V devices) was fabricated on two Tiny Tapeout shuttles and given a 100 kHz functional bench check, not a characterization. The core used here is the 3.3 V version with new sizes, which has not been fabricated, so the silicon result supports the topology, not this design's numbers.

### 2.2 Why a half-size OTA repository was made
The first tile used the full Chipalooza core size (487 uA at tt). A sizing study at schematic level (`docs/OTA_SIZING.md`, 15 Dec 2026) scaled the OTA widths with the replica following them, L fixed at 2 um:

| scale k | gain / GBW / PM / current (tt, 4 pF load) | closed-loop SNDR, 6 tones at tt, 3.3 V |
|---|---|---|
| 1 (full) | 42.9 dB / 96 MHz / 87 deg / 487 uA | mean 55.5 dB (SD 8.5) |
| 0.5 (half) | 42.9 dB / 48 MHz / 89 deg / 243 uA | mean 54.7 dB (SD 5.9) |
| 0.25 | 42.9 dB / 24 MHz / 90 deg / 122 uA | 4 of 6 runs aborted in ngspice; the two that finished are not enough |
| 0.125 | 41.4 dB / 12 MHz / 90 deg / 61 uA | lower in both runs (45.6, 47.7 dB), wider integrator swing |

Half size was chosen because it halves the OTA current with no SNDR difference that the loop's own spread can resolve (paired by tone, mean -0.8 dB), while quarter size could not be shown to work. OTA noise at half size is higher (8.7 uV rms against 6.1 uV input-referred over 1 Hz to 4 kHz), which still leaves an estimated 81 dB limit at the modulator input, far above the 55 to 60 dB the loop reaches, so noise is not what limits this design. The switch size was studied too: the best size was near 0.5x of the first choice (0.25x was 5.8 dB lower, 1x was 3.8 dB lower). The half-size repository (`DeltaSigma_ADC`) was made from this result and was taken through the layout, the Tiny Tapeout precheck (19/19) and the CI checks. It is the checked 3.3 V baseline.

What that study does not prove: single runs of a first-order loop are chaotic, so "the same" means "not distinguishable at six tones", not "equal".

### 2.3 Why a 1.8 V repository was made
The decimator is digital and runs from the Tiny Tapeout 1.8 V rail. The 3.3 V modulator therefore needed a 3.3 V supply pin (VAPWR) and level shifters between the analog and digital sides. A reviewer can fairly ask: if the digital part is 1.8 V, why is the analog part not 1.8 V too? The 1.8 V repository is the answer, built and checked to the same standard as the 3.3 V one instead of argued in words.

What the 1.8 V version removes:
* the 3.3 V rail and the VAPWR stripe (the 1x2 template has none; `uses_vapwr: false`);
* the level shifters (the modulator drives the decimator directly);
* most of the OTA current: 36 uA at tt (README) against 243 uA for the 3.3 V half-size OTA.

What it costs, stated plainly:
* **Signal range.** The DAC levels are vcm +- 0.4 V and the input amplitude is 0.2 V (-6 dBFS), against +- 0.8 V and 0.4 V at 3.3 V. The signal is 6 dB smaller against the same thermal noise (kT/C does not change with the supply). The OTA noise study (81 to 84 dB limit) was done at 3.3 V and has **not** been repeated at 1.8 V.
* **Switches.** Charge injection dominates: with ideal switches (2 kohm) the loop gives 56.7 dB; with 2/6 um transmission gates it fell to 33 to 38 dB and with 8/24 um gates to 13.6 dB, and the 0.5/1.5 um gates used here recover it (`docs/SIZING_1V8.md`). The in-band second harmonic remains the main limit for tones below bin 8.
* **Common mode.** The self-biased vcm sits near 0.68 V (0.64 to 0.72 V over corners), not mid-supply, so vin and the references must be supplied around it.
* **Headroom and corners.** At ss, 125 C, 1.62 V the loop has less margin; some corner points fall below the ideal-loop minimum and the cause is not found.

Schematic-level go/no-go (`docs/SIZING_1V8.md`, single runs): the SNDR is the same as the 3.3 V half-size modulator within the loop's spread (TT, bin 9, ideal blocks 59.9 dB; with the transistor-level comparator and clock generator 57.5 dB), at 64 uA (then 20/60 um) of OTA current instead of 243 uA, so the verdict was go for layout. The OTA was later made 20/20 um (36 uA).

## 3. What was built, in order
1. **Blocks.** OTA, transmission gate, vcm replica, StrongARM comparator, clock generator (custom layout and a standard-cell version), MIM capacitor array, each with Magic DRC, KLayout DRC, Netgen LVS and fault-injected negative tests (design errors that must be caught).
2. **Tile.** A router and check chain (`layout/tile1v8`, then `layout/tile1x2`) places the blocks, routes all nets on met2 to met4 (no met5, as Tiny Tapeout requires), and runs Magic DRC, the official KLayout deck, flat Netgen LVS and six injected faults (a swapped DAC, a swapped phase, a vcm enable fault, and so on). 2x2 tile first (319.24 x 225.76 um), then the compact floorplan, then the 1x2 tile (161 x 225.76 um).
3. **Standard-cell clock generator.** Replacing the custom clock generator with synthesized standard cells (86 cells) did not route cleanly by hand (3 to 4 of 87 nets open), so it was moved into the hardened digital macro instead.
4. **Hardened macro.** The CIC2 decimator and the standard-cell clock generator were hardened together by the Tiny Tapeout flow (`layout/dec_clk`, 3473 instances, 45 % utilization): precheck 19/19, gate-level test 4/4, all 72 delay cells survived, hold buffers only in the decimator, clock-to-comparator arrival 58.5 ns at ss.
5. **1x2 tile.** The 87 um high cropped macro sits on the top of the tile, the analog blocks below. The precheck first failed 17/19 on the power pins: the Verilog still declared VAPWR, and the VDPWR/VGND met4 ports did not reach within 10 um of the top edge. After fixing both (rails y = 4 to 221.76 um), the precheck passed 19/19.
6. **Extraction and loop simulation.** Magic extraction of the analog part of the tile (capacitance only, 303 capacitors) and closed-loop SNDR runs through GitHub Actions (`layout/tile1x2/pex/`).
7. **Further tests on the extracted tile (22 to 23 Dec).** `pex-tests` (INL, two-tone, amplitude, level, clock, power, PSRR), `pex-corners`, `pex-capsearch` (18 capacitor groups removed one at a time) and `pex-hardclk` (the hardened clock generator's gate-level netlist in the loop). Their findings are in section 5.
8. **Sign-off on the final commit (23 Dec, 03c9833).** Precheck 19/19 (`gds` #153), `ci` #152 green, `pipeline` #43 green including the `tile1v8` job (flat LVS 6137 devices, 3080 nets, 6 of 6 negatives detected, TILE CHECK PASS). The paper (4 pages) was rebuilt with IEEEtran.

## 4. Results so far (all simulation, single runs)

Extracted 1x2 tile, 4096 samples, 0.2 V sine, clock generator as schematic, ideal sources, 10 Gohm leak (`layout/tile1x2/pex/RESULTS.md`):

| case | SNDR |
|---|---|
| tt 27 C 1.8 V, bin 7 | 55.50 dB |
| tt 27 C 1.8 V, bins 3 / 5 / 6 / 8 / 10 / 11 / 12 / 13 | 43.14 / 55.31 / 44.89 / 49.70 / 58.97 / 40.76 / 48.97 / 65.05 dB |
| tt 27 C 1.8 V, bin 14 | json NaN (script bug at the band edge, fixed); recomputed 62.23 dB, less reliable at the band edge |
| tt 27 C 1.8 V, bins 9 / 11 without the 303 parasitic capacitors | 56.87 / 62.21 dB |
| tt 27 C 1.8 V, bin 9 | 41.64 dB (reproduced exactly on a second run; unexplained, see 5) |
| sf 27 C 1.8 V, bin 9 | 57.85 dB |
| ff -40 C 1.98 V, bin 9 | 58.59 dB (the first attempt hit the run limit) |
| ss 125 C 1.62 V, bin 9 | 60.05 dB |
| fs 27 C 1.8 V, bin 9 | 60.09 dB |

Same extracted tile with the gate-level netlist of the hardened clock generator in the loop (`layout/tile1x2/pex/RESULTS_RUN3.md`, no macro wiring):

| case | SNDR |
|---|---|
| tt, bins 5 / 6 / 7 / 8 / 9 / 10 / 11 / 12 / 13 | 57.32 / 51.78 / 55.96 / 54.70 / 60.33 / 43.23 / 57.87 / 63.47 / 68.35 dB (mean 57.0, SD 7.1) |
| bin 9 at ss 125 C / 110 C / -40 C | 62.39 / 56.01 / 58.63 dB |
| bins 9 / 11 without the 303 capacitors | 58.1 / 63.8 dB |
| bin 9, amplitude 0.1995 / 0.2005 V | 43.29 / 61.63 dB |
| bin 11, amplitude 0.1995 / 0.2005 V | 57.00 / 58.61 dB |

All 28 runs with the capacitors (nine tones, three corners at bin 9, 16 amplitude or Vref cases at bins 6, 9, 10, 11): 40.6 to 68.4 dB, median 56.8, mean 55.2, SD 7.8 (ideal first-order loop: SD 2.2 to 3.4). Bin 10 (43.2 nominal) gives 40.6 to 64.9 over seven runs, bin 6 gives 43.0 to 56.6: a 0.25 % change moves a run by up to 24 dB, so the low tone is not a property of the tone.

Extraction: summing node g couples 194 fF to out (4.8 % of Ci) and t to b 96 fF (4.8 % of Cs), so Cs/Ci is unchanged to first order. Largest clock-to-signal coupling: 4.3 fF.

For comparison, the 3.3 V half-size tile, extracted layout, single runs: tt bin 7 56.06 dB, ss 51.15 dB, ff 57.99 dB. The 3.3 V numbers also spread by several dB; sf 50.1, fs 51.7, tt 110 C 47.8 dB.

## 5. Known problems and open questions
* **Tone dependence of the extracted tile (tt).** 11 tones from bin 3 to 14 give 40.8 to 65.1 dB (median 49.7, mean 51.5; mean 51.2 over bins 5 to 13). Bin 9 (41.64 dB, reproduced exactly) is one of several low tones (3, 6, 9, 11), so it is not an outlier. The schematic at 1 MHz gives about 60 dB at bins 5 to 11, so at some tones the extracted tile is 5 to 20 dB worse. The schematic's sensitivity to a tiny stimulus change (SD 2.6 dB) is much smaller than the extracted tile's (bin 9, +-0.25 % amplitude or vref: 63.0/50.9/42.1/44.3 dB, SD 9.0). **Removing the 303 parasitic capacitors from the same netlist gives 56.9 dB at bin 9 and 62.2 dB at bin 11 (41.6 and 40.8 with them)**, so the extracted capacitance is implicated, but not the comparator, the clock generator netlist (58.5 dB in a schematic loop at bin 9), the solver or the 10 GOhm leak (bin 7: 53.3 and 51.6 dB with 1 and 100 TOhm). **Later evidence weakens a single-cause reading:** removing 18 groups of capacitors one at a time (1 to 219 of the 303) gives 36.9 to 65.6 dB (mean 55.9, SD 9.4), the same spread as five unchanged runs (mean 48.4, SD 9.0), and 12 of 18 removals give 57.9 to 65.6 dB; removing the 194 fF alone gave 64.0 dB, the 96 fF across Cs alone 39.3 dB. One run per group cannot be told from the spread, so no capacitor is identified, and with the hardened clock generator the spread remains (see below). The low runs show extra noise over the band, not a spur. Any SNDR claim for this tile must be a range over tones. Details: `layout/tile1x2/pex/TESTS_RESULTS.md`.
* **Corners.** Some SS/SF/FS/-40 C points fall below the minimum of the ideal first-order loop at the schematic level; cause not found.
* **Clock generator in the loop.** The hardened clock generator's gate-level netlist (94 cells, no macro wiring) has been put in the extracted loop (`pex-hardclk`): nine TT tones 43.2 to 68.4 dB, mean 57.0, SD 7.1; with the schematic stand-in 40.8 to 65.1, mean 51.2. The low tones move (bin 10 is low with the hardened clock, bins 6, 9, 11 with the stand-in), and repeats with a 0.25 % change of amplitude or Vref at bins 6 and 10 move a run by up to 24 dB, so no clock model removes the spread and no single tone is intrinsically bad. Its wiring is still not in the loop. The schematic standard-cell clock generator in the loop finished for tt and ff at bin 9 (58.49 and 60.37 dB); std_ss, std_sf and std_fs have no result.
* **Tests on the extracted tile (22 Dec, workflow `pex-tests`).** INL (the first sweep gave 1.93 LSB at 0 V, which a long-hold and dithered re-measurement showed to be a short-record artifact: code 497.0, INL -0.03 LSB; max 0.99 LSB at +0.05 V, where the ripple limits it; gain -0.28 %), two-tone (IM3 -72/-56 dBc), amplitude sweep (flat near 50 dB above -12 dBFS where the schematic reaches 67 dB), level (-40 dBFS: 14 dB, like the ideal loop), clock sweep, power (48.6 uA, 87.5 uW), PSRR (49.8 dB) and idle are in `layout/tile1x2/pex/TESTS_RESULTS.md`; the schematic versions are in `docs/ALL_TESTS_RESULTS.md`. Later runs (corners, hardened clock, capacitor groups) are in `layout/tile1x2/pex/RESULTS_RUN3.md`; std_ss/sf/fs and the hardened clock in a schematic loop did not finish in 345 min.
* **Level -40 dBFS.** 31 dB on this tile against 8.2 dB on the 3.3 V tile; not investigated.
* **Not modelled anywhere:** wire resistance in the 1.8 V runs, mismatch, thermal noise of the whole loop, supply bounce, ESD, power-up of the real supplies. No silicon.
* **Single runs.** This loop is chaotic: the same design gives several dB of spread with tone, start phase, solver and junction-area handling. Differences of a few dB are not rankable.

## 5b. More tests (schematic unless stated)
See `docs/MORE_TESTS_RESULTS.md`. Headlines: a 0.5 % change of the input amplitude moves the tt bin 9 SNDR across 55.3 to 62.2 dB (SD 2.6 dB), so single runs carry about +-3 dB; the modulator holds 56 to 63 dB up to a 1.5 MHz clock (about 1.5 times the design clock) and falls to 46 to 59 dB at 2.5 MHz; the decimated output SNDR of the extracted bit streams is 37.6 to 54.0 dB, below the modulator SNDR because of the CIC2 droop and aliasing; the RTL is bit-exact with the CIC2 model; there is no setup/hold violation at nine corners (worst hold slack 0.117 ns at ff).

## 6. How the claims are checked
* Layout: `bash layout/tile1x2/check_tile.sh` prints "TILE CHECK: PASS" only if Magic DRC = 0, KLayout official deck = 0, flat Netgen LVS matches, and all six injected faults are detected. The decimator macro's own LVS is a reference extracted from its GDS and was checked by the hardening flow.
* Submission: the Tiny Tapeout precheck, 19 tests, run by GitHub Actions (`gds` workflow), is the authority; local checks do not replace it. The 1.8 V layout checks run in `pipeline.yml` (cells and the `tile1v8` job); the `layout-signoff` and `tile` jobs of `ci.yml` are the old 3.3 V ones and are disabled with `if: false`.
* Simulation: GitHub Actions workflows (`pex-1x2`, `retest`, `std-clk`, `extra-tests`), each with its caveats in `RESULTS.md` or `docs/`.

## 7. Lessons that may help the next person
* A passing local check is not a passing precheck: the pin check wants power pins within 10 um of the top and bottom edges of the die and no VAPWR in the Verilog if the template has none.
* `uses_vapwr` selects the template; with the wrong value several checks fail at once.
* A first-order 1-bit loop gives chaotic single runs; use several tones and say "range".
* A result that is identical when the input changed means the input was not applied: the four amplitude cases of 23 Dec gave exactly the nominal SNDR because a comment in `run_pex.sh` had swallowed the `a*)`/`v*)` branches. Compare reruns against the nominal case before trusting them.
* A workflow `collect` job that uses numpy must install it (`python3-numpy`); the failure of two such jobs on 23 Dec lost no data, because the artifacts were uploaded by the run jobs.
* Keep failed attempts in the record (the hand-routed standard-cell clock generator, the timed-out runs): they explain why the final structure is what it is.

## 8. Where things are
`README.md` (status), `docs/info.md` (Tiny Tapeout page), `docs/SIZING_1V8.md` and `docs/OTA_SIZING.md` (sizing evidence), `docs/PORT_STATUS.md` and `docs/TT_PORT_NOTES.md` (porting notes), `docs/README_3v3_history.md` (previous README with the 3.3 V results), `layout/tile1x2/` (tile, checks, extraction), `layout/dec_clk/` (hardened macro), `paper/` (4-page paper, updated 22 Dec 2026 for the 1x2 tile; later runs are not in it).

## 9. Log
* 23 Dec (later): DNL of the ideal first-order loop plus bit-exact CIC2, ramp histogram (`docs/DNL_IDEAL.md`): DNL +1.2 to +1.4 / -0.6 to -0.8 LSB, no missing codes, INL max about 1.0 LSB; the large DNL is structural (codes at rational bit densities 1/2, 1/3, 2/3, ...). Not measured on the schematic or the extracted tile (about 8 million clocks needed).
* 21 Dec 2026: 1x2 tile precheck fixed (VAPWR removed, power rails extended), 19/19; first extracted runs.
* 22 Dec: tone sweep, `more-tests`, `all-tests`, `pex-tests`; no-capacitor runs; paper updated with the schematic and extracted tests.
* 23 Dec: hardened clock generator in the extracted loop (tt bins 5 to 13, corners, amplitude), capacitor search stage 1, `run_pex.sh` and `collect` fixes, paper rebuilt (4 pages), CI on commit 03c9833 all green.
* Open: FF, FS, SF with the hardened clock, the macro's wiring in the loop, several runs per capacitor group, the 1.8 V repository DOI (due before the 19 Feb 2027 submission), the 3.3 V baseline run IDs.
