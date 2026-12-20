gds readonly true
gds rescale false
gds read ../clkgen_sc.gds
load clkgen_sc
flatten clkgen_sc_flat
load clkgen_sc_flat
select top cell
drc euclidean on
drc style drc(full)
drc check
drc catchup
puts "DRC_COUNT: [drc listall count]"
set why [drc listall why]
foreach {rule boxes} $why { puts "RULE: $rule  ([llength $boxes] boxes)" }
quit -noprompt
