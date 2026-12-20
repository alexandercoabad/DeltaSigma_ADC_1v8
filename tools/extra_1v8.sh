#!/bin/bash
# Schematic-level extra tests of the 1.8 V modulator (20/20 um OTA, L 0.5, header 60 / footer 20 um, switches 0.5/1.5 um). One case per call, for .github/workflows/extra-tests.yml.
# usage: bash tools/extra_1v8.sh <case>
#   corner_<ss|ff|sf|fs|t110|tm40>   tones 5,7,9,11, ideal comparator and clock, 4096 points                       (about 6-8 min)
#   vdd_lo vdd_hi                    TT 27 C at 1.62 V / 1.98 V, tones 5,7,9,11                                          (about 6 min)
#   amp_lo amp_hi                    TT, input amplitude 0.1 V (-12 dBFS) / 0.3 V (-2.5 dBFS), tones 7,9               (about 3 min)
#   tones_a tones_b                  TT, other coherent tones 2,3,4,6,8,10 / 12,13,14,15,16                              (about 8 min)
#   capmm                            TT, Cs and Ci each +-1 % (four combinations), tones 7,9                           (about 12 min)
#   real_<tt|ss|ff|sf|fs|t110|tm40>_<bin>   transistor-level comparator and clock generator, Gear, reltol 1e-4         (about 25-45 min)
#   std_<tt|ss|ff|sf|fs|t110|tm40>_<bin>   same as real_* but with the standard-cell clock generator layout/clkgen_sc (86 sky130_fd_sc_hd cells)   (about 25-45 min)
#   retest_fs / retest_tm40   fs and tm40 corners again with the Gear solver at bins 4,5,6,7,8,9,10,11,12,13 (ideal comparator and clock)   (about 25 min each)
#   retest_amp_lo / retest_amp_hi   0.1 V and 0.3 V inputs at the valid bins 5,7,9,11                                                    (about 8 min each)
#   retest_tones                    TT, the valid bins not yet covered: 4,6,8,10,12,13 (replaces tones_a bins 2,3 and tones_b bins 14,15,16)  (about 10 min)
#   aux_<inl|idle|level|psrr|powerup0|powerup1.8|leak|spread>  new tests, see tools/aux_1v8.py (inl about 5 min, idle/psrr/level/leak 3-10 min, powerup seconds, spread seconds)
#   analog                           StrongARM comparator (vcm 0.68 V) and clock generator at five corners, OTA AC at seven corners (about 6 min)
# Results land in results/1v8/extra/ (uploaded as an artifact). Same stimulus as the design-space sweep: vref 0.4 V (DAC levels vcm +-0.4 V), 0.2 V input amplitude.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd); export DEVSET=1v8 SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp}
R=$ROOT/results/1v8/extra; mkdir -p $SIMTMP $R; c=$1; exec > >(tee $R/log_$c.txt) 2>&1
declare -A CR=([tt]="tt 27 1.8" [ss]="ss 125 1.62" [ff]="ff -40 1.98" [sf]="sf 27 1.8" [fs]="fs 27 1.8" [t110]="tt 110 1.8" [tm40]="tt -40 1.8")
sn() {   # name "corner temp vdd" bin [key=val ...]   -> results/1v8/extra/<name>_M<bin>.json ; always retried once with the Gear solver if the default one aborts
  local n=$1 cr=($2) m=$3; shift 3; local f=$R/${n}_M$m.json
  [ -f $f ] && return 0
  (cd $ROOT/dsm1/sim; python3 ${RUNNER:-run_sndr.py} ${cr[0]} ${cr[1]} ${cr[2]} 4096 $f M=$m vref=0.4 vin_amp=${VAMP:-0.2} "$@") ||
  (cd $ROOT/dsm1/sim; SOLVEROPT='method=gear' python3 ${RUNNER:-run_sndr.py} ${cr[0]} ${cr[1]} ${cr[2]} 4096 $f M=$m vref=0.4 vin_amp=${VAMP:-0.2} "$@") || echo "FAILED $n M=$m"
}
summary() { python3 - "$R" "$1" <<'P'
import sys, glob, json
for f in sorted(glob.glob(sys.argv[1] + '/' + sys.argv[2] + '_M*.json')):
    r = json.load(open(f)); print('%-34s M=%-3d SNDR %.1f dB  SFDR %.1f dB  vcm %.3f V' % (f.split('/')[-1][:-5], r['M'], r['SNDR_dB'], r['SFDR_dB'], r['vcm']))
P
}
case $c in
  corner_*) k=${c#corner_}; for m in 5 7 9 11; do sn $c "${CR[$k]}" $m; done; summary $c ;;
  vdd_lo)   for m in 5 7 9 11; do sn $c "tt 27 1.62" $m; done; summary $c ;;
  vdd_hi)   for m in 5 7 9 11; do sn $c "tt 27 1.98" $m; done; summary $c ;;
  amp_lo)   for m in 7 9; do VAMP=0.1 sn $c "${CR[tt]}" $m; done; summary $c ;;
  amp_hi)   for m in 7 9; do VAMP=0.3 sn $c "${CR[tt]}" $m; done; summary $c ;;
  tones_a)  for m in 2 3 4 6 8 10; do sn $c "${CR[tt]}" $m; done; summary $c ;;
  tones_b)  for m in 12 13 14 15 16; do sn $c "${CR[tt]}" $m; done; summary $c ;;
  capmm)    for v in "cs=2.02e-12 ci=4.04e-12:p_p" "cs=2.02e-12 ci=3.96e-12:p_m" "cs=1.98e-12 ci=4.04e-12:m_p" "cs=1.98e-12 ci=3.96e-12:m_m"; do
              for m in 7 9; do sn ${c}_${v##*:} "${CR[tt]}" $m ${v%%:*}; done; done; for t in p_p p_m m_p m_m; do summary ${c}_$t; done ;;
  real_*)   IFS=_ read -r _ k m <<< "$c"; unset VAMP
            sn $c "${CR[$k]}" $m ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4 ;   # tried with the default solver first, then Gear
            [ -f $R/${c}_M$m.json ] || SOLVEROPT='method=gear' sn $c "${CR[$k]}" $m ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4
            summary $c ;;
  std_*)    IFS=_ read -r _ k m <<< "$c"; unset VAMP; export REPO=$ROOT SC=$ROOT/layout/clkgen_sc RUNNER=$ROOT/layout/clkgen_sc/run_sndr_sc.py    # standard-cell clock generator (layout/clkgen_sc) + StrongARM, schematic level
            sn $c "${CR[$k]}" $m ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4
            [ -f $R/${c}_M$m.json ] || SOLVEROPT='method=gear' sn $c "${CR[$k]}" $m ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4
            summary $c ;;
  retest_fs|retest_tm40) k=${c#retest_}; for m in 4 5 6 7 8 9 10 11 12 13; do SOLVEROPT='method=gear' sn $c "${CR[$k]}" $m; done; summary $c ;;
  retest_amp_lo) for m in 5 7 9 11; do VAMP=0.1 SOLVEROPT='method=gear' sn $c "${CR[tt]}" $m; done; summary $c ;;
  retest_amp_hi) for m in 5 7 9 11; do VAMP=0.3 SOLVEROPT='method=gear' sn $c "${CR[tt]}" $m; done; summary $c ;;
  retest_tones)  for m in 4 6 8 10 12 13; do SOLVEROPT='method=gear' sn $c "${CR[tt]}" $m; done; summary $c ;;
  aux_powerup0)   python3 $ROOT/tools/aux_1v8.py powerup 0 ;;
  aux_powerup1.8) python3 $ROOT/tools/aux_1v8.py powerup 1.8 ;;
  aux_inl|aux_idle|aux_level|aux_psrr|aux_leak|aux_spread) python3 $ROOT/tools/aux_1v8.py ${c#aux_} ;;
  analog)   cd $ROOT/analog
            for k in tt ss ff sf fs; do set -- ${CR[$k]}; VCM=0.68 python3 tb_comp.py $1 $2 $3; python3 tb_clk.py $1 $2 $3; done | tee $R/analog_corners.jsonl
            python3 ota_ac18.py ;;
  *) echo "unknown case $c"; exit 2 ;;
esac
