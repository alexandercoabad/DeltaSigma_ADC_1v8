#!/usr/bin/env bash
# per-cell checks: Magic drc(full), KLayout official deck, extraction + Netgen LVS against vcm_cap_<v>_sch.spice.   usage: ./check.sh   (after build.sh)
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT PDK=sky130A
RC=$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc; mkdir -p check
for v in a c; do C=vcm_cap_$v
cat > check/$C.tcl <<'T'
gds read @DIR@/@C@.gds
load @C@
select top cell
drc style drc(full)
drc check
drc catchup
puts "DRC_TOTAL [drc count total]"
puts [drc listall why]
extract unique
extract all
ext2spice lvs
ext2spice hierarchy off
ext2spice -o check/@C@_ext.spice @C@
quit -noprompt
T
sed -i "s#@DIR@#$PWD#;s#@C@#$C#g" check/$C.tcl
magic -dnull -noconsole -rcfile $RC check/$C.tcl < /dev/null > check/$C.log 2>&1; grep -E "DRC_TOTAL" check/$C.log
klayout -b -r $PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc -rd input=$PWD/$C.gds -rd topcell=$C -rd report=$PWD/check/$C.lyrdb -rd feol=true -rd beol=true -rd offgrid=true -rd thr=2 > check/$C.klayout.log 2>&1
echo "$C KLayout deck items: $(grep -c '<item>' check/$C.lyrdb)"
{ echo ".subckt $C vcm gnd"; grep -v -E '^\*|^\.end|^\.subckt' check/${C}_ext.spice | sed 's/sky130_fd_pr__special_nfet_01v8/sky130_fd_pr__nfet_01v8/'; echo ".ends"; } > check/${C}_flat.spice
rm -f check/$C.lvs; netgen-lvs -batch lvs "check/${C}_flat.spice $C" "${C}_sch.spice $C" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl check/$C.lvs > /dev/null 2>&1
grep -q "Circuits match uniquely" check/$C.lvs && echo "$C LVS: MATCH" || echo "$C LVS: FAIL"
done
