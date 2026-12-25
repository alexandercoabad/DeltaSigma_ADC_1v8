# Plan: 20 pF decoupling capacitor on the vcm net (1.8 V tile)

Status: steps 1-5 DONE (layout, DRC, LVS, extraction), step 6 (twelve extracted cases) is the workflow `pex-vcmlayout`, see `docs/VCMCAP_LAYOUT_RESULT.md`. The submitted GDS in `gds/` and `paper/paper_main.tex` are unchanged.
Evidence: `docs/VCMCAP_FINDING.md`, `layout/tile1x2/pex/results_vcmcap/`.

## 1. Why
The extracted tile has about 31.5 fF of parasitics on vcm and no decoupling. Extracted-tile SNDR (N=4096, 12 cases = tt / -40 C / 110 C / ss x tone bins 7, 9, 11, single runs, 10-20 dB tone-to-tone scatter):

| vcm cap (netlist) | none | 10 pF | 20 pF | 50 pF |
|---|---|---|---|---|
| mean SNDR (dB) | 52.1 | 56.3 | 59.0 | 59.0 |
| lowest case (dB) | 40.8 | 40.8 | 50.7 | 40.8 |

Schematic mean is 60.0 dB, so 20 pF restores the extracted tile to schematic level. 20 pF improved 8 of 12 paired cases (median +4.1 dB); the 4 losses were already at 55-62 dB. 50 pF gives no extra mean and costs 2.4x the area. 10 pF is the fallback if area is short. Decide on corner means, not single cases.

## 2. Device and area
- MOS capacitor (gate to channel, ~8 fF/um^2): 20 pF ~ 2500 um^2, ~7 % of the 161 x 225.76 um tile. 50 pF would be ~6000 um^2 (~16 %). MIM is much larger per pF; use MOS unless free area is found for MIM.
- Terminals: one plate on vcm, the other on VGND. Use the same 1.8 V device family as the rest of the tile (no 5 V device).
- Split into several fingers/strips (e.g. 4-8 cells) so it can fill leftover gaps, all strapped to the same vcm wire.
- Keep the capacitor close to the vcm replica (`layout/vcm`, instance `xvcm`) and the loads on vcm (`xst1.a`, `xcmp.inn`, pin `ua[3]`) to keep series resistance low.

## 3. Steps
1. Measure free area: from `layout/tile1x2/` GDS, list empty rectangles near `xvcm`; confirm >= 2500 um^2 total (or 10 pF ~1250 um^2).
2. Create the capacitor cell (new `layout/cap_vcm/` following the style of `layout/vcm`): Magic generator script, per-cell DRC (`drc(full)`), extraction, Netgen LVS against a one-device schematic.
3. Add the cell to the tile generators in `layout/tile1x2/`: `topdef.py` (BLOCKS entry, placement, add its vcm/gnd terminals to `N['vcm']` and `N['gnd']`), `gen_tile_sch.py` (schematic netlist so LVS sees the capacitor), `top_route.py` / `top_geom.py` (routing), `sync_blocks.sh` (copy block GDS), `make_lef.py` if the LEF lists blocks. Top-level pins must not change.
4. Regenerate the tile GDS/LEF; update `gds/` copy.
5. Run `layout/tile1x2/check_tile.sh`: m5, KLayout official `sky130A_mr.drc`, Magic `drc(full)` (stricter than KLayout; a clean KLayout run alone is not enough), flat LVS with the 6 fault-injected references. Add a 7th negative reference with the capacitor strip left unwired (DRC alone will not catch it).
6. Re-extract: `layout/tile1x2/pex/run_pex.sh extract`, then run the 12 pex cases WITHOUT a `c*` suffix (the layout now holds the capacitor; do not add it in the netlist too). Compare to the 59.0 dB netlist result for 20 pF.
7. Confirm supply current, power and settling are unchanged (vcm is a DC node; the replica impedance is a few kOhm, so the time constant is set by the cap and should be checked in the transient).
8. CI: `gds.yaml` (Tiny Tapeout precheck, `ttsky26d`) must pass on the new GDS.

## 4. Acceptance
- DRC (Magic full + KLayout) and LVS clean, fault-injected negatives still fail as expected, precheck passes.
- Extracted mean SNDR over the 12 cases >= ~57 dB (schematic 60.0) and lowest case not below the no-cap baseline (40.8 dB).
- Tile area and pins unchanged.

## 5. Risks
- Area: if free space is short, use 10 pF (mean 56.3 dB) rather than moving blocks.
- Single-run, chaotic loop: 12 cases per variant are weak evidence; rerun the 12 cases with N=8192 or more tones before deciding.
- Series resistance of a long vcm strap can cancel the benefit; keep straps wide.
- Charge-sharing on vcm during start-up; check the first samples.
- The frozen 1.8 V paper must be revised (or a note added) if the layout is changed and results shift.
- Resubmission timing: only worthwhile if a shuttle slot is still open.
