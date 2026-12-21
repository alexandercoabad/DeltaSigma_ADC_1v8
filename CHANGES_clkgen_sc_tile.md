# 1.8 V tile: standard-cell clock generator (`layout/clkgen_sc`) replaces the custom clkgen (`layout/clkgen18`)

Date of the run: 21 Dec 2026. Tools: Magic 8.3.704, open_pdks 0c1f823, KLayout 0.28.16, Netgen (apt `netgen-lvs`); the same pinned versions as `tools/setup_open_pdks.sh`.

## Result (`layout/tile1v8/check_all.log`, `make tile1v8-check`)

| | previous tile (custom clkgen) | this tile (clkgen_sc) |
|---|---|---|
| clock generator block | 189.0 x 55.1 um | 181.6 x 17.6 um |
| router failures | none | none (`route.log`: `failures: {}`) |
| met5 / via4 shapes | 0 | 0 |
| KLayout official deck | 0 items | 0 items |
| Magic `drc(full)` | 0 errors | 0 errors |
| flat Netgen LVS | match, 5569 devices, 2797 nets | **match, 6115 devices, 3075 nets** |
| fault-injected references that must fail | 6 of 6 detected | **8 of 8 detected** (the 2 new ones are on the clock generator) |
| die / template pins | 319.24 x 225.76 um, 35 wired pins covered by met4 | same (rechecked) |

The old tile was re-checked in the same environment first: the same PASS and the same 5569 / 2797 as in your log, so the tools here reproduce your flow.
The 546 extra devices are consistent with the clock generator's 610 devices in its own LVS replacing the custom block's 64 (the 64 is inferred from the difference, not counted separately).

## What changed
* `layout/tile1v8/topdef.py`: `BLOCKS['clkgen_sc']` (`clkgen_sc.gds`, `clkgen_sc_sch.spice`) replaces `clkgen`; `LL['xclk'] = ('clkgen_sc', 8.0, 10.0)` (same lower-left corner as before). Nets are untouched: `clkgen_sc` has the same ten met3 ports (`clk p1a p1ab p1 p1b p2 p2b cc vdda gnd`), so no net table edit and no `TOPLEVEL_LABELS` entry was needed (its std-cell labels `A B X Y VPWR VGND VPB` never equal a requested pin name).
* `layout/tile1v8/sync_blocks.sh`: copies `clkgen_sc/clkgen_sc.gds`, calls the new `mk_clkgen_sc_sch.py`.
* `layout/tile1v8/mk_clkgen_sc_sch.py` (new): builds `blocks18/clkgen_sc_sch.spice` = `clkgen_sc_ref.spice` + the std-cell subckts it uses that `dec_stdcells.spice` does not define (`inv_4`, `inv_16`, taken from `clkgen_sc/sclib.spice`). The other four cell types (`inv_2`, `nor2_2`, `nand2_2`, `dlygate4sd3_1`) come from the decimator's library; a second definition of the same name would make Netgen reject the reference.
* `layout/tile1v8/gen_tile_sch.py`: the block's subckt is now the last `.subckt` of its schematic file (it was the first; the new file has cell subckts before the block).
* `layout/tile1v8/make_neg_tile.py`: two new fault injections, `clkgen_phase` (p1 and p1a exchanged at the block) and `clkgen_supply` (vdda/gnd exchanged); `check_tile.sh` picks up every `lvs/ref/neg_*.spice`.
* `layout/tile1v8/render_tile.py`, `tile_layout.png` (new): picture of the tile.
* `gds/tt_um_alexandercoabad_dsm_adc.gds` = the new `layout/tile1v8/tile.gds` (byte-identical; the CI job compares them).
* Text only: `Makefile`, `.github/workflows/pipeline.yml`, `check_tile.sh` ("6" -> "8" negatives); `README.md`, `docs/info.md`, `docs/PORT_STATUS.md`, `layout/clkgen_sc/STATUS.md` (new numbers; the precheck statement now says it was on the previous tile).
* `layout/blocks18/clkgen.gds` and `clkgen_sch.spice` are no longer used by the tile; delete them if they are in your tree (they are not referenced).

## Not done (please read)
* **Tiny Tapeout precheck: not re-run.** The 19/19 (gds run #65) belongs to the previous GDS. The new GDS has to go through the `gds` workflow.
* The `tile1v8` CI job: not run.
* No simulation of the loop with `clkgen_sc` (no SNDR). Its edge timing exists at block level only (`layout/clkgen_sc/results/`, `lay/sim/pex_timing_table.txt`).
* The clock lines were not extracted in the tile: the signal pin tracks of the new block end between 8 and 86 um from its left edge, while the old block's p1 and p1b tracks ran to about 185 um, so some phase lines may be longer than before. Not measured.
* The block was not moved: it sits at the old lower-left corner, so about 189 x 37 um of the old footprint is now free (below the decimator). No attempt was made to use it or to shorten the clock routes.
