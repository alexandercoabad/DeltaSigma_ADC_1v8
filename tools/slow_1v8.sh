#!/bin/bash
# Long schematic-level cases of the 1.8 V modulator with the standard-cell or the HARDENED clock generator, built to finish inside the 6 h job limit of a hosted runner. For .github/workflows/slow-tests.yml.
# usage: bash tools/slow_1v8.sh <case>
#   std_<corner>_<bin>[_<N>]     StrongARM comparator + standard-cell clock generator layout/clkgen_sc (86 cells), same as extra_1v8.sh std_* (corner tt ss ff sf fs t110 tm40)
#   hards_<corner>_<bin>[_<N>]   StrongARM comparator + the clock generator as hardened in layout/dec_clk (94 cells with the flow's buffers; layout/tile1x2/pex/hardened_clk.py), schematic loop
#   N = record length (default 4096; 2048 halves the run time: use a bin up to 7, e.g. std_ss_5_2048). The tone is coherent bin <bin> of the N-point FFT, the band is N/256 bins.
# Solver: default first with a 200 min budget (the earlier std_ss/sf/fs runs got no result inside the old limit: empty logs), then Gear for what is left of 340 min. The result json says which one finished.
# Results: results/1v8/slow/<case>_M<bin>.json (+ log). Same stimulus as extra_1v8.sh: vref 0.4 V, 0.2 V amplitude, 1.024 MHz clock, reltol 1e-4.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd); export DEVSET=1v8 SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp} REPO=$ROOT SC=$ROOT/layout/clkgen_sc
R=$ROOT/results/1v8/slow; mkdir -p $SIMTMP $R; c=$1; exec > >(tee $R/log_$c.txt) 2>&1
declare -A CR=([tt]="tt 27 1.8" [ss]="ss 125 1.62" [ff]="ff -40 1.98" [sf]="sf 27 1.8" [fs]="fs 27 1.8" [t110]="tt 110 1.8" [tm40]="tt -40 1.8")
IFS=_ read -r kind k m n <<< "$c"; n=${n:-4096}; cr=(${CR[$k]})
case $kind in std) RUN=$ROOT/layout/clkgen_sc/run_sndr_sc.py;; hards) RUN=$ROOT/layout/tile1x2/pex/run_sndr_hard.py;; *) echo "unknown case $c"; exit 2;; esac
f=$R/${c%_$n}_M$m.json; [ $n != 4096 ] && f=$R/${c}_M$m.json
args="${cr[0]} ${cr[1]} ${cr[2]} $n $f M=$m vref=0.4 vin_amp=0.2 ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4"
start=$(date +%s)
(cd $ROOT/dsm1/sim; timeout 200m python3 $RUN $args) && echo "solver: default" > ${f%.json}_solver.txt
if [ ! -f $f ]; then
  left=$(( 340 - ($(date +%s) - start) / 60 )); echo "default solver gave no result; Gear with ${left} min left"
  [ $left -gt 20 ] && (cd $ROOT/dsm1/sim; SOLVEROPT='method=gear' timeout ${left}m python3 $RUN $args) && echo "solver: gear" > ${f%.json}_solver.txt
fi
[ -f $f ] && python3 -c "import json;r=json.load(open('$f'));print('$c: SNDR %.1f dB  SFDR %.1f dB  vcm %.3f V'%(r['SNDR_dB'],r['SFDR_dB'],r['vcm']))" || echo "NO RESULT for $c"
