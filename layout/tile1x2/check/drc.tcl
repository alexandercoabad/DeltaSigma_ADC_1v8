gds read /home/claude/u3/DeltaSigma_ADC_1v8-main/layout/tile1x2/tile.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
drc style drc(full)
drc check
drc catchup
set n [drc count total]
puts "TOPDRC_TOTAL $n"
puts [drc listall why]
quit -noprompt
