# Parasitic extraction of the 1x2 tile (analog part) and closed-loop SNDR

Everything here starts from `layout/tile1x2/tile.gds` (the submitted tile, same as `gds/`). Run `bash layout/tile1x2/pex/run_pex.sh extract` (a few seconds), or let the `pex-1x2` workflow do it.

| step | file | what it does |
|---|---|---|
| 1 | `prep_tile.py` | copy of `tile.gds` without the hardened decimator macro (the digital part and the clock generator inside it), all labels removed, one label per net (names of `topdef.py`: vdda gnd p1 p1b p1a p1ab p2 p2b cc q qb vcm t g out b dac vin vrp vrn) |
| 2 | `ext_pex_tile.tcl` | Magic flat extraction with capacitance to substrate and coupling capacitance, caps below 0.05 fF dropped |
| 3 | `clean_pex.py` | `tile_pex.spice`: nodes that only carry capacitors (17 isolated metal fragments) get 1 Tohm to gnd, otherwise ngspice finds no operating point |
| 4 | `cap_report.py` | `sim/cap_report.txt`: wire capacitance of every signal net |
| 5 | `run_sndr_pex.py` | closed loop (same stimulus and analysis as `dsm1/sim/run_sndr.py`): extracted tile + schematic standard-cell clock generator (`layout/clkgen_sc`) on the phase nets + ideal vin/vrp/vrn |
| 6 | `sanity_pex.py` | 120-cycle look at bit density and node ranges (about 3 min) |

Netlist content: 81 transistors and MIM capacitors (OTA 16, vcm replica 8, 6 TGs 12, comparator 27, Cs 2 + Ci 4 MIM units) and 303 parasitic capacitors.

## What the extraction shows (`sim/cap_report.txt`, fF)
* Summing node `g`: 27 fF to substrate, 194 fF to `out` (parallel to Ci = 4 pF, +4.8 %), 4 fF to `t`.
* `t` to `b` (Cs = 2 pF): 96 fF (+4.8 %), the same percentage as on Ci, so Cs/Ci is unchanged to first order. These couplings sit between the MIM plates and the met4 straps over them (not between wires).
* `out`: 67 fF to substrate. `b`: 28 fF, `t`: 12 fF, `vcm`: 12 fF.
* Phase lines p1, p1b, p1a, p1ab, p2, p2b: 5 to 10 fF each to substrate (inside the analog area only), 4 to 21 fF between a phase and its complement. The routes inside the macro and the lines to the macro pins are not here.
* Largest coupling of a clock line into a signal node: `cc` to `vcm` 4.3 fF, `p2` to `qb` 1.3 fF, `p1a` to `b` 0.25 fF, `p2b` to `dac` 0.7 fF.

## Check that the loop runs
`sim/sanity120.log`: 120 cycles at TT, 1.8 V: bit density 0.66 (expected 0.5 + 0.25 sin(phase), the input is in the rising part of the tone), vcm 0.695 V, `out` 0.42 to 1.00 V, `g` 0.62 to 0.70 V. No SNDR yet: it needs 4096 + 258 cycles and the simulation takes about 1.8 s per cycle on two cores (about 2 h per case; the schematic `std_*` cases take about 0.5 s per cycle).

## Not in the extracted loop (read before quoting numbers)
* No wire resistance (capacitance-only extraction). The longest analog routes are met3/met4, a few tens of ohms, against switch on-resistances of kilohms.
* The decimator and the clock generator inside the hardened macro. The phases come from the schematic `clkgen_sc` through the extracted wires; the clock generator's own placement, supply and substrate coupling are not modelled. Load of the decimator on `q`: a lumped 5 fF (`CDEC`).
* Integrator leak: ideal 10 Gohm `Rleak out g`, as in all other runs (the tile has no leak device).
* Sources vin, vrp, vrn are ideal at the pin nets, `vcm` references come from the extracted replica.
* No mismatch, noise or supply-bounce modelling beyond the corner.

Results of the first four cases: `RESULTS.md`.

## How to run the SNDR
Actions > `pex-1x2` > Run workflow; default cases `tt_7 tt_9 ss_9 ff_9 sf_9 fs_9` (`<corner>_<bin>` as in `extra-tests`). Results `layout/tile1x2/pex/sim/pex_<corner>_M<bin>.json` come back as the artifact `pex-<case>`. To compare, the schematic references are `results/1v8/extra/` (`corner_*`, `real_*`, `std_*`).
