# vcm decoupling capacitor (1.8 V tile)

MOS capacitors (`sky130_fd_pr__nfet_01v8`, gate on vcm, source/drain/body on VGND) that decouple the replica-biased vcm net of the 1x2 tile. Motivation and evidence: `docs/VCMCAP_FINDING.md`; plan and status: `docs/VCMCAP_LAYOUT_PLAN.md`, result: `docs/VCMCAP_LAYOUT_RESULT.md`.

| cell | size (um) | fingers | gate area | capacitance at vcm 0.7 .. 0.9 V (AC, 1 MHz, tt/27 C) |
|---|---|---|---|---|
| `vcm_cap_a` (placed twice, x = 4 and 80, y = 115.7) | 70.2 x 16.0 | 16 x W 14 / L 4 | 896 um^2 | 6.3 .. 6.7 pF |
| `vcm_cap_c` (placed once, turned by 90 degrees, x = 138, y = 6) | 16.0 x 44.5 | 10 x W 14 / L 4 | 560 um^2 | 4.0 .. 4.2 pF |

Total: 2352 um^2 of gate, 2958 um^2 of silicon (8 % of the tile), about 17 pF at the vcm operating point (ss/-40 C and ff/-40 C differ by under 2 %; the capacitance falls to 12 pF if vcm drops to 0.5 V). The cells use only li1, met1 and met2, so the tile router runs met3/met4 over them; the pins are `vcm` (met1 gate bar) and `gnd` (met2 bar).

Files: `build.sh` (Magic PDK cell -> `gen_cap.py` wiring -> `vcm_cap_*.gds`, `vcm_cap_*_sch.spice`), `check.sh` (per-cell Magic `drc(full)`, KLayout official deck, extraction + Netgen LVS). `layout/tile1x2/sync_blocks.sh` copies the cells to `layout/blocks18/`; `layout/tile1x2/topdef.py` places them (`xcv1`, `xcv2`, `xcv3`) and adds them to the nets `vcm` and `gnd`.
Environment variables of `build.sh`: `W_a`, `NF_a`, `W_c`, `NF_c`, `L`.
