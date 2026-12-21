# clkgen_sc as an OpenROAD macro (alternative, compact; not integrated into the tile)

The 86-cell standard-cell clock generator (`../clkgen_sc/harden/clkgen_sc.v`) placed and routed with OpenROAD instead of the two-row generator `lay_sc.py`: die 50 x 40 um, cells as in the netlist (no synthesis, no resizing, no buffers inserted, no CTS), 22 tap cells, 145 fill cells,
met1 rails + met4 power stripes (VGND at x = 8.3 and 32.3 um, VPWR at 20.3 and 44.3 um, pins on met4), signal pins on met2 (bottom edge: clk, p1ab, p2, p2b) and met3 (left/right: p1, p1a, p1b, cc), routing on met1 to met4, 433 um of wire.
`flow.tcl` (OpenROAD), `def2gds.py` (KLayout: library cell GDS + DEF wiring, vias, stripes and pins), `build.sh`, `fetch_platform.sh`. Result: `clkgen_sc.gds` (50.0 x 38.3 um, about 1,900 um2; `lay_sc.py` gives 181.6 x 17.6 um, about 3,200 um2).

| check | result |
|---|---|
| OpenROAD detailed routing | complete, empty violation report |
| cells kept | all 86 logic cells (72 dlygate4sd3_1, 6 inv_16, 4 inv_4, 2 nor2_2, 1 nand2_2, 1 inv_2) |
| KLayout official sky130A deck (feol, beol, offgrid) | 0 items |
| Magic drc(full) | only `nwell.4`, `LU.2`, `LU.3` inside the `sky130_fd_sc_hd` cells checked on their own (a cell has no taps) and the minimum-area rules (`met1.6`, `li.6`, `met3.6`) inside the two via cells made by the DEF conversion, checked on their own; none in the top cell |
| LVS (`ext_ck.tcl`, Netgen with `sclib.spice` + `clkgen_sc_ref.spice`, supply names changed to VPWR/VGND) | circuits match uniquely, 610 devices, 308 nets, pin lists equivalent |
| post-layout edge timing (`ext_ckpex.tcl`, `tb_pex_or.py`: extracted capacitance to substrate, 235 fF in 307 capacitors, no coupling, no wire resistance; same bench as `../clkgen_sc/tb_pex.py`) | tt 27 C 1.8 V: dt1 3.98, dt2 3.97, early 3.90, cc 26.45 ns, 31.5 uA (the `lay_sc.py` layout: 4.04, 4.04, 4.01, 27.10 ns, 34.4 uA); ff -40 C 1.98 V: dt1 2.52, dt2 2.52, early 2.48, cc 17.69 ns (`lay_sc.py`: 2.57, 2.56, 2.55, 18.03 ns). Other corners not run |

Not done: no negative tests (fault injection) on this layout, no tile integration (`topdef.py` would need the new pin layers and edges and the supply names VPWR/VGND instead of vdda/gnd, and `check_tile.sh` re-run), no wire resistance or coupling in the extraction, the GDS has no boundary (PR) layer, other timing corners not simulated, and the OpenROAD used is a 2022 build.
