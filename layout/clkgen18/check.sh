#!/usr/bin/env bash
# 1.8 V clock generator: build (schematic from analog/cells.py clockgen() with DEVSET=1v8), flat Magic DRC, KLayout DRC, LVS with six negative tests. Prints "CLKGEN CHECK: PASS" only if all is clean.
cd "$(dirname "$0")"; export DEVSET=1v8; rc=0
bash build.sh > build.out 2>&1 || { cat build.out; echo "CLKGEN CHECK: FAIL (build)"; exit 1; }
grep -h "^{'width'" build.out
n=$(grep -h "DRC_COUNT" build/drc_cg.log | sed 's/.*DRC_COUNT: *//'); [ -z "$n" ] && echo "Magic DRC (flat): clean" || { echo "Magic DRC: $n"; rc=1; }
bash lvs.sh || rc=1
k=$(bash drc.sh | sed 's/.*: //'); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
rm -f build.out klayout.log; [ $rc = 0 ] && echo "CLKGEN CHECK: PASS" || echo "CLKGEN CHECK: FAIL"; exit $rc
