# OpenROAD place and route of the standard-cell clock generator (sky130_fd_sc_hd), no synthesis, no CTS, no resizing: the 86 hard cells are kept as they are.
# env: PLAT (platform files, see fetch_platform.sh), OUT (output directory)
set P $::env(PLAT); set O $::env(OUT); file mkdir $O
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_liberty $P/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog clkgen_sc.v
link_design clkgen_sc
initialize_floorplan -die_area "0 0 50 40" -core_area "2.0 2.72 48.0 38.08" -site unithd
make_tracks li1  -x_offset 0.23 -x_pitch 0.46 -y_offset 0.17 -y_pitch 0.34
make_tracks met1 -x_offset 0.17 -x_pitch 0.34 -y_offset 0.17 -y_pitch 0.34
make_tracks met2 -x_offset 0.23 -x_pitch 0.46 -y_offset 0.17 -y_pitch 0.34
make_tracks met3 -x_offset 0.34 -x_pitch 0.68 -y_offset 0.34 -y_pitch 0.68
make_tracks met4 -x_offset 0.46 -x_pitch 0.92 -y_offset 0.46 -y_pitch 0.92
make_tracks met5 -x_offset 1.7  -x_pitch 3.4  -y_offset 1.7  -y_pitch 3.4
source $P/setRC.tcl
# power connections and grid: met1 rails from the cells, met4 stripes, pins on met4
add_global_connection -net VPWR -pin_pattern {^VPWR$} -power
add_global_connection -net VPWR -pin_pattern {^VPB$} -power
add_global_connection -net VGND -pin_pattern {^VGND$} -ground
add_global_connection -net VGND -pin_pattern {^VNB$} -ground
set_voltage_domain -name CORE -power VPWR -ground VGND
tapcell -distance 14 -tapcell_master sky130_fd_sc_hd__tapvpwrvgnd_1
global_placement -skip_io -density 0.6
place_pins -hor_layers met3 -ver_layers met2
global_placement -density 0.6
detailed_placement
define_pdn_grid -name grid -voltage_domains CORE -pins {met4}
add_pdn_stripe -grid grid -layer met1 -width 0.48 -followpins
add_pdn_stripe -grid grid -layer met4 -width 1.6 -pitch 24 -offset 6
add_pdn_connect -grid grid -layers {met1 met4}
pdngen
set_routing_layers -signal met1-met4
global_route -guide_file $O/route.guide -overflow_iterations 100
detailed_route -output_drc $O/route_drc.rpt -bottom_routing_layer met1 -top_routing_layer met4 -verbose 1
filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}
write_def $O/clkgen_sc.def
write_verilog $O/clkgen_sc_final.v
puts "FLOW DONE"
exit
