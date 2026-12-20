#!/usr/bin/env bash
# Netgen LVS of the extracted standard-cell clock generator against clkgen_sc_ref.spice (+ sclib.spice) and the negative tests (reference faults and one layout fault) that must FAIL.
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}
S=$PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl
run() { netgen-lvs -batch lvs "$1 clkgen_sc_flat" "$2 clkgen_sc" $S $3 > /dev/null 2>&1
        if ! grep -q "Circuits match uniquely" $3 || grep -qiE "do not match|mismatch|property error" $3; then return 1; else return 0; fi; }
cat ../sclib.spice ../clkgen_sc_ref.spice > ref_full.spice; rc=0
if run clkgen_sc_ext.spice ref_full.spice lvs.out; then echo "lvs.out: MATCH"; else echo "lvs.out: FAIL"; rc=1; fi
for n in neg_phase_short neg_chain_cut neg_driver_size; do
  if run clkgen_sc_ext.spice $n.spice lvs_$n.out; then echo "negative test $n NOT detected"; rc=1; else echo "negative test $n detected"; fi
done
if [ -f clkgen_sc_ext_open.spice ]; then
  if run clkgen_sc_ext_open.spice ref_full.spice lvs_neg_open.out; then echo "negative test layout open NOT detected"; rc=1; else echo "negative test layout open (one via removed) detected"; fi
fi
exit $rc
