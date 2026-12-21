#!/usr/bin/env bash
# sky130hd platform files (tech LEF, cell LEF, liberty, cell GDS, RC) from OpenROAD-flow-scripts into $PLAT (default ./plat)
PLAT=${PLAT:-$PWD/plat}; B=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/master/flow/platforms/sky130hd
for f in lef/sky130_fd_sc_hd.tlef lef/sky130_fd_sc_hd_merged.lef gds/sky130_fd_sc_hd.gds lib/sky130_fd_sc_hd__tt_025C_1v80.lib setRC.tcl; do mkdir -p $PLAT/$(dirname $f); curl -sSL -o $PLAT/$f $B/$f; done; ls -la $PLAT/*/ | head -20
