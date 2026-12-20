# Standard-cell clock generator: layout status (incomplete)

`build_sc.py` places the 86 logic cells in 4 rows (GAP=n fill cells after each logic cell) and `route/` routes them with the tile router.
Best result so far: GAP=2 leaves 4 of 87 nets with one unreachable pin each (gp1d, gde_d1, gde_d3, gp2n).
Not done: those pins, power bars, labels, DRC, LVS, tile integration. No SNDR with this clock has been run (CI case `std_*`, workflow `std-clk.yml`).
The tile in `layout/tile1v8` still uses the custom clock generator; its precheck result (19/19) applies to that.
