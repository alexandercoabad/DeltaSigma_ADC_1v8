#!/bin/bash
# More schematic-level tests of the 1.8 V modulator, for .github/workflows/more-tests.yml. One case per call: bash tools/more_1v8.sh <case>
#   fclk_<f>        TT, ideal comparator and clock, clock frequency f in kHz (500 1000 1500 2000 2500), bins 5,7,9,11   (about 6 min each)
#   fclkreal_<f>    same with the transistor-level comparator and the clock generator in the loop, bin 9 (Gear solver)     (about 30-60 min each)
#   sens_tt9        TT, bin 9, ideal comparator and clock: input amplitude 0.1990 / 0.1995 / 0.2000 / 0.2005 / 0.2010 V and vref 0.3990 / 0.4010 V
#                   (a deterministic but chaotic loop changes by several dB for such a change; this shows how much)    (about 20 min)
#   sens_std_tt9    the same perturbations with the standard-cell clock generator (layout/clkgen_sc) in the loop       (about 2-3 h, give it a 300 min timeout)
#   power_<tt|ss|ff|t110|tm40>_<ideal|real>  supply current/power from the Vdda source over 192 clocks (tools/power_1v8.py); ideal = OTA+bias+switches only, real = with transistor-level comparator and clock generator (about 3 / 30-60 min)
#   lin_twotone | lin_ampsweep | lin_inlcode   linearity (tools/lin_1v8.py): two-tone IM2/IM3, HD2/HD3 vs amplitude, INL of the decimated output code  (about 5 / 25 / 8 min)
#   sfdr_pex        SFDR, worst spur and HD2/HD3 of every extracted-tile bit stream (seconds, no ngspice)
#   dec_pex         decimated-output SNDR (bit-exact CIC2 model) of every saved extracted-tile bit stream layout/tile1x2/pex/results/*/*_bits.npy (seconds, no ngspice)
#   cic_rtl         RTL (Icarus) against the bit-exact CIC2 model and the decimated SNDR of an ideal loop (model/run_check.py)  (seconds)
#   sta_summary     setup/hold worst slack of the hardened decimator macro from its flow metrics (reports/cic2_tiny_tapeout/openlane_final/metrics.json) (seconds)
# Results land in results/1v8/more/ (uploaded as an artifact). Stimulus as in extra-tests: vref 0.4 V, 0.2 V amplitude, 4096 points (NPTS overrides the record length for a smoke test).
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd); export DEVSET=1v8 SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp}
R=$ROOT/results/1v8/more; mkdir -p $SIMTMP $R; c=$1; exec > >(tee $R/log_$c.txt) 2>&1
NPTS=${NPTS:-4096}
sn() {   # name "corner temp vdd" bin [key=val ...]  -> $R/<name>_M<bin>.json ; retried once with the Gear solver if the default solver aborts
  local n=$1 cr=($2) m=$3; shift 3; local f=$R/${n}_M$m.json
  [ -f $f ] && return 0
  (cd $ROOT/dsm1/sim; python3 ${RUNNER:-run_sndr.py} ${cr[0]} ${cr[1]} ${cr[2]} $NPTS $f M=$m vref=${VREF:-0.4} vin_amp=${VAMP:-0.2} "$@") ||
  (cd $ROOT/dsm1/sim; SOLVEROPT='method=gear' python3 ${RUNNER:-run_sndr.py} ${cr[0]} ${cr[1]} ${cr[2]} $NPTS $f M=$m vref=${VREF:-0.4} vin_amp=${VAMP:-0.2} "$@") || echo "FAILED $n M=$m"
}
summary() { python3 - "$R" "$1" <<'P'
import sys, glob, json
for f in sorted(glob.glob(sys.argv[1] + '/' + sys.argv[2] + '*_M*.json')):
    r = json.load(open(f)); print('%-40s M=%-3d fclk %.2f MHz  SNDR %.2f dB  SFDR %.2f dB  vcm %.3f V' % (f.split('/')[-1][:-5], r['M'], r['fclk'] / 1e6, r['SNDR_dB'], r['SFDR_dB'], r['vcm']))
P
}
TT="tt 27 1.8"
case $c in
  fclk_*)     k=${c#fclk_}; fc=$(python3 -c "print(${k}e3)"); for m in 5 7 9 11; do sn $c "$TT" $m fclk=$fc; done; summary $c ;;
  fclkreal_*) k=${c#fclkreal_}; fc=$(python3 -c "print(${k}e3)"); SOLVEROPT='method=gear' sn $c "$TT" 9 fclk=$fc ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4; summary $c ;;
  sens_tt9)   for a in 0.1990 0.1995 0.2000 0.2005 0.2010; do VAMP=$a sn sens_a$a "$TT" 9; done
              for v in 0.3990 0.4010; do VREF=$v sn sens_v$v "$TT" 9; done; summary sens ;;
  sens_std_tt9) export REPO=$ROOT SC=$ROOT/layout/clkgen_sc RUNNER=$ROOT/layout/clkgen_sc/run_sndr_sc.py
              for a in 0.1990 0.2000 0.2010; do VAMP=$a SOLVEROPT='method=gear' sn sensstd_a$a "$TT" 9 ideal_clk=0 real_clk=1 real_comp=1 reltol=1e-4; done; summary sensstd ;;
  power_*)    IFS=_ read -r _ k md <<< "$c"; declare -A PC=([tt]="tt 27 1.8" [ss]="ss 125 1.62" [ff]="ff -40 1.98" [t110]="tt 110 1.8" [tm40]="tt -40 1.8")
              python3 $ROOT/tools/power_1v8.py ${PC[$k]} 192 $md ;;
  lin_*)      python3 $ROOT/tools/lin_1v8.py ${c#lin_} ;;
  sfdr_pex)   python3 $ROOT/tools/sfdr_pex.py | tee $R/sfdr_pex.txt ;;
  dec_pex)    python3 $ROOT/tools/dec_pex.py | tee $R/dec_pex.txt ;;
  cic_rtl)    sudo apt-get install -y iverilog >/dev/null 2>&1; python3 $ROOT/model/run_check.py $R/cic ;;
  sta_summary) python3 $ROOT/tools/sta_summary.py $ROOT/reports/cic2_tiny_tapeout/openlane_final/metrics.json | tee $R/sta_summary.txt ;;
  *) echo "unknown case $c"; exit 2 ;;
esac
