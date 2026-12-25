#!/usr/bin/env bash
# vcm decoupling capacitor: PDK MOS-capacitor cells (Magic) -> wiring (gen_cap.py) -> block GDS + reference netlists.   W_a, W_b, L, NF: finger geometry (um).
set -e; cd "$(dirname "$0")"
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
rm -rf build; mkdir build; cp gen.tcl build/
export W_a=${W_a:-14.0} NF_a=${NF_a:-16} W_c=${W_c:-14.0} NF_c=${NF_c:-10} L=${L:-4.0}
(cd build && timeout 300 $MAGIC gen.tcl < /dev/null > gen.log 2>&1); grep PCELL build/gen.log
for v in a c; do klayout -b -r gen_cap.py -rd v=$v; cp build/vcm_cap_$v.gds .; done
python3 -I - <<P
import os
W = {'a': os.environ['W_a'], 'c': os.environ['W_c']}; NF = {'a': os.environ['NF_a'], 'c': os.environ['NF_c']}
for v in 'ac':
    open('vcm_cap_%s_sch.spice' % v, 'w').write("""* vcm decoupling capacitor, MOS capacitor: gate on vcm, source/drain/body on gnd (one device per finger, W=%s um, L=%s um, %s fingers)
.subckt vcm_cap_%s vcm gnd
XM gnd vcm gnd gnd sky130_fd_pr__nfet_01v8 w=%s l=%s nf=1 m=%s
.ends
""" % (W[v], os.environ['L'], NF[v], v, W[v], os.environ['L'], NF[v]))
P
