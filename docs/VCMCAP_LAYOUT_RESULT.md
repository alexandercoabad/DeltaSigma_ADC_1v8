# vcm decoupling capacitor in the 1.8 V tile: layout result

Executes `docs/VCMCAP_LAYOUT_PLAN.md`. Only `layout/` changed; the submitted `gds/tt_um_alexandercoabad_dsm_adc_1v8.gds` and the paper are untouched.

## What was done
1. **Free area.** Measured on the tile GDS (device layers up to met2 plus 1.5 um margin; met3/met4 routes may run over a capacitor that uses only li1/met1/met2): a band 150 x 17 um above the cap array (y 116 .. 133), a column 14 x 55 um at the right edge (x 138 .. 154), and a band 8 um high at y 48 .. 56 that is too thin. The plan's 2500 um^2 fits.
2. **Cells** (`layout/vcm_cap/`): see its README. Three MOS-capacitor cells, 2352 um^2 of gate (nominal 19.6 pF at 8.3 fF/um^2), 2958 um^2 of silicon, about 17 pF at the vcm operating point in an AC check of the cells (6.7 + 6.7 + 4.2 pF at vcm 0.9 V; 16.6 pF at 0.7 V; tt/ss/ff and -40 .. 125 C within 3 %). The capacitor is therefore 15 % below the 20 pF of the netlist test; the 10 pF netlist test was already 2.7 dB below 20 pF in the mean, so this is expected to be close to the 20 pF result, but it is not identical.
3. **Tile** (`layout/tile1x2/`): `topdef.py` places `xcv1`, `xcv2`, `xcv3` and adds them to the nets `vcm` and `gnd`; `sync_blocks.sh` copies the cells; the unchanged router (`top_route.py`, no failures) and slit repair (`fix_slits_tile.py`) produced `tile.gds`. Die size and all 110 pin labels are identical to the submitted tile. As a control the unmodified router reproduces the submitted tile exactly (XOR = 0).
4. **Checks** (`layout/tile1x2/check_tile.sh`, logs in `layout/tile1x2/check/`): no met5/via4 shapes; KLayout official deck 0 items; Magic `drc(full)` 0 errors; flat LVS matches (6138 devices, 3080 nets, no property errors); all 6 old fault-injected references and a new seventh (`neg_vcm_cap_open`: one capacitor with its gate left open) fail as they must. `check_tile.sh` now also fails on "property errors" (before, only "Circuits match uniquely" was tested; a property error in the first attempt, three cells of different finger width merged into one parallel device, was reported as PASS by the old script).
5. **Extraction** (`layout/tile1x2/pex/run_pex.sh extract`): `tile_pex.spice`, `tile_analog.gds`, `tile_analog_labels.json`, `sim/cap_report.txt` regenerated. The vcm net now carries 192 fF of extracted parasitic capacitance (was 31.5 fF) in addition to the MOS-capacitor devices.

## Result of the twelve extracted cases (workflow `pex-vcmlayout`, 26 Dec; results in `layout/tile1x2/pex/results_vcmlayout/`)
Extracted tile from the new `tile.gds`, N = 4096, plain cases (the capacitor is in the layout), single runs:

| case | none | 20 pF in netlist | capacitor in layout |
|---|---|---|---|
| tt 7 / 9 / 11 | 55.5 / 41.6 / 40.8 | 50.7 / 63.6 / 61.7 | 66.3 / 65.8 / 60.5 |
| -40 C 7 / 9 / 11 | 47.2 / 45.7 / 59.6 | 52.0 / 59.5 / 62.2 | 46.4 / 60.0 / 61.3 |
| 110 C 7 / 9 / 11 | 57.5 / 45.2 / 61.6 | 60.9 / 58.7 / 60.4 | 57.7 / 61.6 / 61.6 |
| ss 7 / 9 / 11 | 49.1 / 60.1 / 61.8 | 57.7 / 59.6 / 60.4 | 57.6 / 63.1 / 62.2 |
| **mean** | 52.1 | 58.9 | **60.3** |
| **lowest** | 40.8 | 50.7 | **46.4** |

- Acceptance (plan section 4): mean >= about 57 dB: **met (60.3 dB; schematic 60.0 dB)**; lowest case not below 40.8 dB: **met (46.4 dB, tm40 bin 7)**.
- Against no capacitor: 11 of 12 cases better, median +5.8 dB; the one loss is tm40 bin 7 (47.2 to 46.4). The two worst tones without capacitor (tt bins 9 and 11, 41.6 and 40.8) are at 65.8 and 60.5 dB.
- Against the 20 pF netlist test: +1.4 dB in the mean; the two agree within the tone-to-tone scatter, as expected for a layout capacitor of about 17 pF plus 192 fF of extracted wiring capacitance.
- Per corner means (none / layout): tt 46.0 / 64.2, -40 C 50.8 / 55.9, 110 C 54.8 / 60.3, ss 57.0 / 61.0. The cold corner improves least and holds the lowest case; I have not found out why (a lower capacitance at low vcm is possible: the cells give 16.6 pF at vcm 0.7 V and 12 pF at 0.5 V, but the cold-corner vcm was not checked).

### Replicates (`pex-vcmrep`, results in `layout/tile1x2/pex/results_vcmrep/`)
Ten extra runs of the layout version at amplitude 0.1995 and 0.2005 V (+-0.25 %), SNDR in dB, nominal in brackets:

| corner / bin | 0.1995 V | 0.2005 V | nominal |
|---|---|---|---|
| tt 27 C bin 9 | 60.8 | 63.4 | 65.8 |
| tt 27 C bin 11 | 60.2 | **40.8** | 60.5 |
| -40 C bin 7 | 48.1 | 47.7 | 46.4 |
| -40 C bin 9 | 61.2 | 59.2 | 60.0 |
| 110 C bin 9 | 59.9 | 64.0 | 61.6 |

Bin 9 at tt/27 C was the worst tone without capacitor (41.6; 63.0 / 50.9 / 42.1 / 44.3 with +-0.25 % stimulus changes, SD 9.0 dB); with the capacitor in the layout it is 60.8 to 65.8 dB (SD 2.5 dB over three runs). Bin 7 at -40 C is stable at about 47 to 48 dB (three runs), so it is a systematic low tone and not scatter. **One dead case remains: tt/27 C bin 11 at 0.2005 V gives 40.8 dB, the same value as the no-capacitor nominal (40.76)** (the solver file and the cause were not inspected), so the capacitor does not remove every low-SNDR state; it reduces them (1 of 22 runs here is below 46 dB, against 4 of 12 without capacitor; small samples).

### Low tones at -40 C (`pex-vcmrep`, tm40 runs, 26 Dec)
| case (extracted tile with capacitor, -40 C) | SNDR (dB) |
|---|---|
| bin 5, 0.2 V | 47.0 |
| bin 6, 0.2 V | 41.7 |
| bin 7, 0.2 V (nominal / 0.1995 / 0.2005 V) | 46.4 / 48.1 / 47.7 |
| bin 7, 0.1 V (-6 dB) | 41.2 |
| bin 7, 0.05 V (-12 dB) | 28.7 |
| bins 9 and 11, 0.2 V | 60.0, 61.3 |

At -40 C the low tones (bins 5 to 7) give 42 to 47 dB while bins 9 and 11 give 60 to 61 dB, so the weak cold case is a low-frequency effect, not scatter (the repeats at 0.1995 and 0.2005 V agree with the nominal). Halving the amplitude costs 5 to 7 dB at bin 7 (46.4 to 41.2), then 12.5 dB for the next halving (41.2 to 28.7), more than a pure noise floor would give; the cause was not investigated. Bins 5 and 6 were not run without the capacitor, so I cannot say whether the capacitor changed them (bin 7 without: 47.2 dB).

### HD2 check of the cold low tones (`tools/hd2_cold.py`, table in `layout/tile1x2/pex/results_vcmrep/hd2_cold.txt`)
Made from the saved spectra of the runs above (4096 clocks, 250 Hz per bin; HD2 = bins 2M-1..2M+1 against the signal; floor = median of the neighbouring bins). Single runs.

**Run 1, bin 7 at -40 C, amplitude 0.2 / 0.1 / 0.05 V (HD2 at bin 14 = 3500 Hz):**
- HD2 is -49.8 (-48.4, -47.9 at +-0.25 %), -47.3 and -33.0 dBc. A true second-order term would fall 6 dB per halving of the amplitude (-55.8, -61.8); it does not, so it is not clean quadratic distortion.
- Referred to the 0.2 V signal the HD2 level is -49.8, -53.3 and -45.0 dB: it moves by 3.5 dB for a halving where quadratic distortion would move by 12 dB, so it behaves more like a fixed spur or floor than like distortion.
- **But at 0.1 and 0.05 V the HD2 bin is not above the local floor (prominence -0.9 and +0.9 dB), and at 0.2 V it stands out by 3.5 dB (11 to 13 dB in the two +-0.25 % repeats).** The amplitude test therefore cannot separate a spur from a raised broadband floor; the floor itself (everything but the signal, in band) is -45.6, -39.8 and -27.1 dBc, i.e. -45.6, -45.8 and -39.1 dB referred to the 0.2 V signal: fixed to about 1 dB between 0.2 and 0.1 V, then 7 dB higher at 0.05 V.

**Run 2, other tones at -40 C (HD2 bin in brackets):**

| tone | bin 5 (10) | bin 6 (12) | bin 7 (14) | bin 9 (18) | bin 11 (22) |
|---|---|---|---|---|---|
| HD2 at -40 C (dBc) | -49.0 | -44.6 | -49.8 | -49.2 | -45.2 |
| HD2 at TT/27 C, 110 C (dBc) | | | -69.8, -63.3 | -56.8, -63.1 | -65.2, -56.3 |

- Bins 5 and 6 show the same HD2 level as bin 7, so by your criterion the problem is general at cold, not specific to bin 7.
- Bins 9 and 11 show it too (-49.2, -45.2 dBc, 10 to 15 dB above their local floor), but their second harmonic falls at 4.5 and 5.5 kHz, outside the 4 kHz band, so it costs nothing in the SNDR. Only tones with 2M <= 16, i.e. bins up to 8, carry it into the band. This explains why bins 5 to 7 give 42 to 48 dB and bins 9 and 11 give 60 to 61 dB.
- At TT/27 C and at 110 C the same HD2 is 10 to 20 dB lower (-57 to -70 dBc; bin 7 TT -69.8). So the cold corner has about 15 dB more second harmonic.
- The one dead repeat (TT/27 C, bin 11, 0.2005 V, 40.8 dB) has HD2 -45.6 dBc and a floor at -45.2 dBc, i.e. the same level as the cold case, with no separate spur: a raised floor.

**What this supports, and what it does not.** At -40 C there is a second-harmonic-like component of about -45 to -50 dBc on every tone, 15 dB above the other temperatures, that stays at about the same dBc when the amplitude is halved once (it is not quadratic) and is lost in the floor below that. I did not find its origin; "asymmetry of the circuit at -40 C" (your hypothesis) is consistent with the level on every tone but not with its amplitude dependence, and a fixed spur from clock feedthrough or charge injection is consistent with the amplitude test but not with its presence at exactly 2M for bins 5, 6, 7, 9 and 11. A longer record would separate them: N = 16384 clocks lowers the per-bin floor by 6 dB, and bin 7 at 0.2, 0.1 and 0.05 V with it would show whether the 2M line follows the amplitude.

## Conclusion and what remains
The layout capacitor works as predicted: the extracted tile's mean SNDR over the twelve cases goes from 52.1 to 60.3 dB, to the schematic level, with DRC (Magic and KLayout), LVS, the seven fault-injected references and the Tiny Tapeout precheck (19 tests) clean. The repository's `gds/` file already holds the new tile. Still open: the -40 C low tones, bins 5 to 7 (42 to 48 dB) and the single 40.8 dB replicate; the paper (`paper/paper_main.tex`, frozen) still describes the tile without the capacitor and needs a note or a revision if it is to match the submitted layout.

The paper (`paper/paper_main.tex`, 4 pages) now reports the capacitor: abstract, tile paragraph, Table IV, the capacitor paragraph in the extraction section, limitations, and Fig. 1 (`figures/tile1x2c_vcmcap.png`, `figures/tile1x2_floorplan_vcmcap.png`, made by `tools/fig_tile_vcmcap.py`). The old figures `tile1x2c_crop.png` and `tile1x2_floorplan.png` are no longer used by the paper.

## Long records at -40 C (pex-vcmlong, N = 8192, bin 14 = the old bin 7, 1750 Hz)
| input | SNDR (dB) | HD2 (dBc) | HD2 above local floor | in-band error re the 0.2 V signal |
|---|---|---|---|---|
| 0.2 V | 42.8 | -51.7 | 0.1 dB | -42.1 dB |
| 0.1 V | 49.4 | -53.8 | 7.3 dB | -56.1 dB |
| 0.05 V | 37.1 | -46.6 | 0.5 dB | -48.5 dB |
The error is spread over the band (largest bin -54 dB, total -42 dB): not a fixed spur and not a 6 dB-per-halving distortion term; it is not monotonic in amplitude. The same conditions at N = 4096 gave 41.2 and 28.7 dB
at 0.1 and 0.05 V, so one tone and amplitude moves by about 8 dB between records. Reading: a raised, run-dependent in-band floor at -40 C; the mechanism is not identified. Files: results_vcmlong/ (N = 8192) and results_vcmlow/ (bins 5, 6, 7 at N = 4096).
Run it with: NS=8192 bash layout/tile1x2/pex/run_pex.sh tm40_14_a0.2 (workflow pex-vcmlong, to be created by hand in .github/workflows).
