# Port of the layout flow to the 1.8 V design (status)

The schematic is final at the sizes in `design/params.json` (OTA 20/20 um, L 0.5, header 60 / footer 20 um, switches 0.5/1.5 um, see `docs/SIZING_1V8.md`).
The layout generators were written for the 3.3 V thick-oxide devices and are ported cell by cell. `pipeline.yml` builds and checks every ported cell on GitHub Actions.

| Cell | Directory | Status | Check |
|---|---|---|---|
| OTA core (20/20, header 60, footer 20) | `layout/ota` | ported, Magic DRC 0, KLayout DRC 0, LVS match, 2 negative tests detected | `make check-ota` |
| Transmission gate (0.5/0.15 nfet, 1.5/0.15 pfet) | `layout/tg_mf` (`make_tg_small.tcl`) | ported, Magic DRC 0, KLayout DRC 0, LVS match, 3 schematic faults and 1 layout fault (open strip) detected, 4.46 x 3.69 um | `make check-tg` |
| Capacitor array (Cs 2 pF, Ci 4 pF, MIM 22.2 um units) | `layout/mim` | no change needed (MIM does not depend on the supply); re-checked in this flow: Magic DRC 0, KLayout DRC 0, LVS match, 4 negative tests detected, TT Cs 2.0006 pF / Ci 4.0013 pF, Cs/Ci = 0.5000 at all 7 corners | `make check-mim` |
| Comparator (StrongARM, 27 devices, L 0.15) | `layout/comp18` (`lay18.py`) | ported, flat Magic DRC 0, KLayout DRC 0, LVS match uniquely (27 devices, 18 nets), 3 negative tests detected; 72.8 x 30.4 um (not yet compacted); no post-layout simulation yet | `make check-comp` |
| Clock generator (27 N + 33 P devices, 10 MIM delay caps) | `layout/clkgen18` (`lay18.py`) | ported, flat Magic DRC 0, KLayout DRC 0, LVS match, 6 negative tests detected; 188.7 x 50.1 um (not yet compacted); no post-layout simulation yet | `make check-clkgen` |
| Clock generator, standard cells (86 sky130_fd_sc_hd cells + 32 taps) | `layout/clkgen_sc` (`lay_sc.py`) | used by the tile: Magic DRC 0, KLayout DRC 0, LVS match (610 devices, 308 nets), 4 negative tests detected; 181.6 x 17.6 um; extracted-capacitance edge timing: dead times positive at all corners (smallest 2.6 ns at ff), wiring adds about 30 % to the delays; no loop SNDR yet | `layout/clkgen_sc/check.sh` |
| Vcm replica (1/4 OTA: 5/5 um core, header 15, footer 5) | `layout/vcm` | ported, Magic DRC 0, KLayout DRC 0, LVS match, 4 negative tests detected, extracted self-bias 0.695 V vs OTA 0.684 V (+11 mV TT, +13 mV SS, +9 mV FF) | `make check-vcm` |
| Level shifters | `layout/levelshift` | removed from the design (1.8 V only) | n/a |
| Top level and 2x2 tile (decimator macro, 12 blocks, pins) | `layout/tile1v8` | routed, local run: Magic DRC 0, KLayout official deck 0 items, flat LVS match (6115 devices, 3075 nets), 8 negative tests detected, no met5, with the standard-cell clock generator (`layout/clkgen_sc`); `gds/` holds this GDS; the Tiny Tapeout precheck 19/19 (gds run #65, aef2e01) was on the previous tile with the custom clock generator and has to be re-run on this one; `tile1v8` CI job not yet run; the phase lines were not extracted in the tile (their routes are longer than before) | `make tile1v8-check` |

Order of work (remaining): Tiny Tapeout precheck and a CI job for the 1.8 V tile, then extracted closed-loop SNDR, corners, pin R/C and supply drop on the 1.8 V tile (none exist yet). The comparator and clock generator are not compacted.
The 3.3 V workflows (`layout-signoff`, `tile` in `ci.yml`) are switched off in this repo because they still build the 3.3 V cells.

## Update 21 Dec 2026: 1x2 tile, extracted SNDR
* Precheck of the 1x2 tile: 19 of 19. Fixes: VAPWR removed from `src/project.v`; VDPWR/VGND met4 ports extended to y = 4 to 221.76 um.
* `pex-1x2` workflow, four cases (capacitance-only extraction of the tile, schematic clock generator, ideal sources, single runs, 4096 samples): tt bin 7 55.50 dB, tt bin 9 41.64 dB, ss 125 C 1.62 V bin 9 60.05 dB, fs bin 9 60.09 dB. The 41.64 dB case is 14 to 18 dB below the others and is unexplained. Update 22 Dec: tt bins 5/8/10 gave 55.3/49.7/59.0 dB, sf bin 9 57.9 dB, ff bin 9 no result, and tt bin 9 reproduced exactly (41.64 dB, default solver), so it is a property of this netlist and tone, not a random bad run. Files and caveats: `layout/tile1x2/pex/RESULTS.md`. Not run: ff, sf, -40 C, 110 C, more tones at tt, the hardened clock generator in the loop.
* Paper updated 22 Dec 2026 for the 1.8 V 1x2 tile (it does not yet include any result of the amplitude, no-capacitor, INL, two-tone or power runs). Still unrun: `retest.yml`.
* Update 22 Dec: `more-tests` results received (`docs/MORE_TESTS_RESULTS.md`): sensitivity, clock sweep, decimated SNDR, RTL check, setup/hold. Not run: INL, two-tone, amplitude sweep, power, `sens_std_tt9`, `sfdr_pex`; and none of the new tests has been run on the extracted tile (needs the `pex-1x2` workflow extended).
* Update 22 Dec (tone sweep): extracted tile, tt, 11 tones (bins 3 to 14): 40.8 to 65.1 dB, median 49.7 (bins 3/5/6/7/8/9/10/11/12/13: 43.1/55.3/44.9/55.5/49.7/41.6/59.0/40.8/49.0/65.1; bin 14 json NaN, about 58.5 by hand). Bin 9 is not an outlier. Schematic at 1 MHz is about 60 dB at bins 5 to 11. Cause not found.
