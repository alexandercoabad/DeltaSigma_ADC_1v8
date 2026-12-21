#!/usr/bin/env bash
# OpenROAD place and route -> DEF -> GDS.  Needs openroad (this was run with the litex-hub conda build 2.0_3175, March 2022), klayout, and ../clkgen_sc/harden/clkgen_sc.v next to flow.tcl.
# usage: PLAT=$PWD/plat OUT=$PWD/out bash build.sh      then: klayout -b -r def2gds.py -rd plat=$PLAT -rd deff=$OUT/clkgen_sc.def -rd out=$OUT/clkgen_sc.gds -rd top=clkgen_sc
set -e; cd "$(dirname "$0")"; : ${PLAT:=$PWD/plat}; : ${OUT:=$PWD/out}; export PLAT OUT
cp ../clkgen_sc/harden/clkgen_sc.v . 2>/dev/null || true
openroad -no_init -exit flow.tcl > $OUT/flow.log 2>&1; tail -2 $OUT/flow.log
klayout -b -r def2gds.py -rd plat=$PLAT -rd deff=$OUT/clkgen_sc.def -rd out=$OUT/clkgen_sc.gds -rd top=clkgen_sc
