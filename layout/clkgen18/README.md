# 1.8 V clock generator layout

Circuit: `analog/cells.py clockgen()` with `DEVSET=1v8` (logic L 0.15, delay inverters L 4, MIM delay capacitors), reference netlist `clkgen_sch.spice` written by `gen_sch.py`.
Layout: `lay18.py` (two-row generator, N row bottom, P row top, routing channel with metal3 tracks and metal2 stubs; MIM capacitors in a row below the N row, strapped with metal4 + via3). Tracks are ordered so that N-row and P-row stubs never overlap in a column.
`make check-clkgen` (about 30 s): build, flat Magic DRC, KLayout DRC, LVS with six fault injections (see `make_neg.py`). Size 188.7 x 50.1 um, not yet compacted.
Not done: post-layout simulation of the clock phases (non-overlap, delays) on the extracted netlist.
