# Port of the layout flow to the 1.8 V design (status)

The schematic is final at the sizes in `design/params.json` (OTA 20/20 um, L 0.5, header 60 / footer 20 um, switches 0.5/1.5 um, see `docs/SIZING_1V8.md`).
The layout generators were written for the 3.3 V thick-oxide devices and are ported cell by cell. `pipeline.yml` builds and checks every ported cell on GitHub Actions.

| Cell | Directory | Status | Check |
|---|---|---|---|
| OTA core (20/20, header 60, footer 20) | `layout/ota` | ported, Magic DRC 0, KLayout DRC 0, LVS match, 2 negative tests detected | `make check-ota` |
| Transmission gate (0.5/0.15 nfet, 1.5/0.15 pfet) | `layout/tg_mf` | `make_tg_mf.tcl` takes `DEV=01v8`; its hard-coded via pads (0.5 um) are too large for a 0.5 um wide device, needs a small-device wiring mode | open |
| Capacitor array (Cs 2 pF, Ci 4 pF, MIM) | `layout/mim` | not started (MIM devices do not change with the supply; check against the 1.8 V netlist) | open |
| Comparator (StrongARM) | `layout/comp`, `layout/comp_compact` | not started (01v8 devices, L 0.15) | open |
| Clock generator | `layout/clkgen` | not started | open |
| Vcm replica | `layout/vcm` | not started (same generator style as the OTA, replica = 1/4 OTA) | open |
| Level shifters | `layout/levelshift` | removed from the design (1.8 V only) | n/a |
| Top level (routing, LVS) | `layout/top_compact` | not started | open |
| 2x2 tile (decimator macro, pins) | `layout/tile2x2` | not started; `info.yaml` to `uses_3v3: false` | open |

Order of work: TG, vcm, comparator, clock generator, MIM check, top level, tile. After the tile exists: extracted closed-loop SNDR, corners and the paper rewrite.
The 3.3 V workflows (`layout-signoff`, `tile` in `ci.yml`) are switched off in this repo because they still build the 3.3 V cells.
