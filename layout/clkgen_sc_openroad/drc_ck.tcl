gds read clkgen_sc.gds
load clkgen_sc
select top cell
drc euclidean on
drc style drc(full)
drc check
drc catchup
set bycell [drc listall count]
set rules {}; set other {}
foreach item $bycell {
    set cell [lindex $item 0]
    if {[string match sky130_fd_sc_hd__* $cell]} { load $cell; select top cell; drc check; drc catchup; foreach {r b} [drc listall why] { if {[lsearch -exact $rules $r] < 0} { lappend rules $r } } } else { lappend other $item }
}
puts "HD_RULES: $rules"
puts "NON_HD_CELLS_WITH_ERRORS: $other"
quit -noprompt
