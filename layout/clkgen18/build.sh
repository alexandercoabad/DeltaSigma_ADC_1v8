#!/usr/bin/env bash
# Clock generator layout from scratch: PDK multifinger pcells (Magic) -> placement and routing (gen_cg.py + autolay3.py) -> DRC -> GDS -> extraction.
set -e; cd "$(dirname "$0")"
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
DEVSET=1v8 python3 gen_sch.py          # 1.8 V reference netlist from analog/cells.py (DEVSET=1v8)
rm -rf build; mkdir build
python3 -I gen_cg18.py > gen_cg.log; tail -3 gen_cg.log
for s in drc_cg ext_cg gds_cg; do cp $s.tcl build/; (cd build && timeout 900 $MAGIC $s.tcl < /dev/null > $s.log 2>&1); done
cp build/clkgen.mag build/clkgen.gds ./; cp build/clkgen_layout.spice clkgen_ext.spice
grep -h "DRC_COUNT\|RULE" build/drc_cg.log
