#!/bin/bash
# Quick schematic gate for the 1.8 V design (about 3 min): params agree with the simulator defaults, and TT closed-loop SNDR at bins 7 and 9 is at least GATE dB (default 50).
set -u; ROOT=$(cd "$(dirname "$0")/.." && pwd); export DEVSET=1v8 SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp}; mkdir -p $SIMTMP
python3 $ROOT/design/params.py check || exit 1
cd $ROOT/dsm1/sim; rc=0; mkdir -p $ROOT/results/1v8/gate
for m in 7 9; do python3 run_sndr.py tt 27 1.8 4096 $ROOT/results/1v8/gate/gate_M$m.json M=$m vref=0.4 vin_amp=0.2 > /dev/null || { echo "M=$m simulation failed"; rc=1; continue; }
  python3 - $ROOT/results/1v8/gate/gate_M$m.json ${GATE:-50} <<'P' || rc=1
import json, sys
r = json.load(open(sys.argv[1])); ok = r['SNDR_dB'] >= float(sys.argv[2]); print('bin %d: SNDR %.1f dB, SFDR %.1f dB -> %s' % (r['M'], r['SNDR_dB'], r['SFDR_dB'], 'ok' if ok else 'BELOW GATE')); sys.exit(0 if ok else 1)
P
done
[ $rc = 0 ] && echo "SIM GATE: PASS" || echo "SIM GATE: FAIL"; exit $rc
