gds read /home/claude/h1/dsm_adc-main/gds/tt_um_alexandercoabad_dsm_adc.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
drc style drc(full)
drc check
drc catchup
set n [drc count total]
puts "TOPDRC_TOTAL $n"
puts [drc listall why]
quit -noprompt
