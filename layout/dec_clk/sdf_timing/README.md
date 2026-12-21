# Clock-generator edge timing of the hardened macro (from the flow's SDF)

`sdf_edges.py <netlist.v> <sdf> <out.json>`: event-driven gate simulation of the 94 cells reachable from `ui_in[1]` (clock generator, input and output buffers) with the IOPATH and INTERCONNECT delays of the OpenROAD STA SDF of the hardened CIC2 + clock generator macro (post-route parasitic estimate, nominal/min/max at tt 25 C 1.8 V, ss 100 C 1.62 V, ff -40 C 1.95 V). Inputs: `final/nl/tt_um_cic2_decimator.nl.v` and `final/sdf/<corner>/*.sdf` of the gds run (run #8 of the CIC2 repo). Edge times are in `<corner>.json` (ns, referred to the rising edge of the clock input at t = 0, half period 488.28 ns).

| corner | p2 falls | p2 fall to p1a rise | p2 fall to p1 rise | p1a fall to p1 fall | p1 fall to p2 rise | cc rise after p2 fall | p2 rise after cc fall |
|---|---|---|---|---|---|---|---|
| tt 25 C 1.8 V | 0.82 | 4.69 | 9.12 | 4.54 | 4.67 | 30.3 | 9.13 |
| ss 100 C 1.6 V | 1.53 | 9.56 | 18.19 | 9.35 | 9.55 | 59.5 | 18.75 |
| ff -40 C 1.95 V | 0.54 | 3.10 | 6.19 | 3.00 | 3.09 | 20.9 | 6.04 |

(ns.) The smallest dead time between p1 and p2 (either direction) is 4.67 ns at tt, 9.55 ns at ss and 3.09 ns at ff; the min and max SDFs differ by under 0.1 ns. All dead times are positive and p1a leads p1 on both edges.

Not covered: the cross-coupled NOR core is a timing loop that the STA breaks (the B to Y arc of `u_clkgen.Xgn1` is a single zero value); its delay is taken from the same cell's A to Y arc. Interconnect inside the clock generator is the placement estimate of the flow (no detailed extraction), and the transistor-level load of the tile's switches on the phase pins is not in the macro netlist. The numbers are larger than the block-level layout extraction (3.1 ns at tt), because they include the input and output buffers and the cell loads of the hardened macro. Static timing only: no waveform, edge-rate or coupling effect.

## Cross-check against the earlier block-level numbers
The 72 delay cells (`dlygate4sd3_1`) have a mean arc delay of 0.53 ns (rise) and 0.54 ns (fall) in the tt SDF (liberty typical). The ngspice block-level extraction of the clock generator (`layout/clkgen_sc`) used about 0.4 ns per cell at tt, which is why it gave 3.1 ns dead times against 4.7 ns here: 8 cells x 0.13 ns is about 1.1 ns, plus the output buffers. For the dead times the larger value is the safe direction, so the loop results that assumed the shorter dead times are not made worse by it. The comparator clock window (cc high for about 458 ns) is unchanged.
