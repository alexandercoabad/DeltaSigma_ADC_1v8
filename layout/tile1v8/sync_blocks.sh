#!/usr/bin/env bash
# Copy the checked 1.8 V cells into layout/blocks18 (what the tile router reads); the cap array loses its met5 stripes (cap_nomet5.py).
cd "$(dirname "$0")/.."; mkdir -p blocks18
cp ota/ota_core.gds ota/ota_core_sch.spice comp18/comp18.gds comp18/comp_sch.spice clkgen_sc/clkgen_sc.gds \
   vcm/vcm_replica.gds vcm/vcm_replica_sch.spice tg_mf/tg_1v8.gds tg_mf/tg_1v8_sch.spice mim/cap_array_sch.spice decimator/tt_um_cic2_decimator.gds blocks/dec_stdcells.spice blocks18/
python3 tile1v8/mk_clkgen_sc_sch.py     # clkgen_sc reference: its std-cell subckts that dec_stdcells.spice lacks + clkgen_sc_ref.spice
python3 tile1v8/cap_nomet5.py mim/cap_array.gds blocks18/cap_array.gds
