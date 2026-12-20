#!/bin/bash
# post-layout edge timing at the corners of ../results (needs SKY130PR, SC, REPO as in ../README.md); about 1-2 min per corner
cd "$(dirname "$0")/.."; export SC=$PWD
for c in "tt 27 1.8" "ss 125 1.62" "ss -40 1.62" "ff -40 1.98" "ff 125 1.98" "sf 27 1.8" "fs 27 1.8"; do set -- $c; python3 tb_pex.py $1 $2 $3 > lay/sim/pex_$1_$2_$3.json 2> lay/sim/pex_$1_$2_$3.err; done
