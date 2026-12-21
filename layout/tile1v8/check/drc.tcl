gds read /home/claude/W/layout/tile1v8/tile.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
drc style drc(full)
drc check
drc catchup
set n [drc count total]
puts "TOPDRC_TOTAL $n"
puts [drc listall why]
quit -noprompt
