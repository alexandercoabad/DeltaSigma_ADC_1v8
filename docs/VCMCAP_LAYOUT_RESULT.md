# vcm decoupling capacitor in the 1.8 V tile: layout result

Executes `docs/VCMCAP_LAYOUT_PLAN.md`. Only `layout/` changed; the submitted `gds/tt_um_alexandercoabad_dsm_adc_1v8.gds` and the paper are untouched.

## What was done
1. **Free area.** Measured on the tile GDS (device layers up to met2 plus 1.5 um margin; met3/met4 routes may run over a capacitor that uses only li1/met1/met2): a band 150 x 17 um above the cap array (y 116 .. 133), a column 14 x 55 um at the right edge (x 138 .. 154), and a band 8 um high at y 48 .. 56 that is too thin. The plan's 2500 um^2 fits.
2. **Cells** (`layout/vcm_cap/`): see its README. Three MOS-capacitor cells, 2352 um^2 of gate (nominal 19.6 pF at 8.3 fF/um^2), 2958 um^2 of silicon, about 17 pF at the vcm operating point in an AC check of the cells (6.7 + 6.7 + 4.2 pF at vcm 0.9 V; 16.6 pF at 0.7 V; tt/ss/ff and -40 .. 125 C within 3 %). The capacitor is therefore 15 % below the 20 pF of the netlist test; the 10 pF netlist test was already 2.7 dB below 20 pF in the mean, so this is expected to be close to the 20 pF result, but it is not identical.
3. **Tile** (`layout/tile1x2/`): `topdef.py` places `xcv1`, `xcv2`, `xcv3` and adds them to the nets `vcm` and `gnd`; `sync_blocks.sh` copies the cells; the unchanged router (`top_route.py`, no failures) and slit repair (`fix_slits_tile.py`) produced `tile.gds`. Die size and all 110 pin labels are identical to the submitted tile. As a control the unmodified router reproduces the submitted tile exactly (XOR = 0).
4. **Checks** (`layout/tile1x2/check_tile.sh`, logs in `layout/tile1x2/check/`): no met5/via4 shapes; KLayout official deck 0 items; Magic `drc(full)` 0 errors; flat LVS matches (6138 devices, 3080 nets, no property errors); all 6 old fault-injected references and a new seventh (`neg_vcm_cap_open`: one capacitor with its gate left open) fail as they must. `check_tile.sh` now also fails on "property errors" (before, only "Circuits match uniquely" was tested; a property error in the first attempt, three cells of different finger width merged into one parallel device, was reported as PASS by the old script).
5. **Extraction** (`layout/tile1x2/pex/run_pex.sh extract`): `tile_pex.spice`, `tile_analog.gds`, `tile_analog_labels.json`, `sim/cap_report.txt` regenerated. The vcm net now carries 192 fF of extracted parasitic capacitance (was 31.5 fF) in addition to the MOS-capacitor devices.

## Still open
- **Twelve extracted cases**: run the workflow `pex-vcmlayout` (same twelve cases as `pex-vcmcap`, no suffix, about 2 h each). Accept if the mean is at least about 57 dB (schematic 60.0) and the lowest case is not below the no-capacitor baseline of 40.8 dB; single runs scatter by 10 to 20 dB per tone.
- **Tiny Tapeout precheck / GDS action** (`gds.yaml`) was not run here (no TT tools in this environment).
- **Resubmission**: nothing was copied to `gds/`; replace it (and update the paper/info) only after the cases above.
