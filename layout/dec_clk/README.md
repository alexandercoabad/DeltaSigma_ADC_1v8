# dec_clk: decimator + standard-cell clock generator (hardened)

`tt_um_cic2_decimator.gds/.lef` were hardened with the Tiny Tapeout GitHub flow (precheck 19/19, gate-level test 4/4, no setup/hold violations; metrics in `hardening_metrics.json`; sources `project.v`, `cic2.v`, `cic_adc_out.v`, `clkgen_sc.v`, config files, netlist `tt_um_cic2_decimator.nl.v`).
The clock generator (86 sky130_fd_sc_hd cells, dlygate4sd3_1 delay chains) is inside the macro: clock in on `ui_in[1]`, phases out on `uio_out[2..7]` (p1a, p1ab, p1, p1b, p2, p2b), comparator clock on `uio_oe[7]`.
`dec_clk_ref.spice` is the flat transistor-level netlist extracted by Magic from the GDS; it is the tile LVS reference for this macro (the macro itself was LVS-checked by the hardening flow).
Not yet done: SNDR with this clock generator in the loop, and the Tiny Tapeout precheck of the tile with this macro.
