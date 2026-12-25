# vcm decoupling capacitor: nfet_01v8 used as a MOS capacitor (gate = vcm, source/drain/body = gnd), PDK multifinger cell from Magic.  W, L, NF come from the environment (build.sh).
proc env {k d} { if {[info exists ::env($k)]} { return $::env($k) } else { return $d } }
# warm-up: the first generator call in a fresh Magic has no box tool yet, so its device cell comes out empty
cellname create top_warm; load top_warm; box 0 0 0 0
magic::gencell sky130::sky130_fd_pr__nfet_01v8 inst_warm w 1.0 l 0.5 nf 1 guard 1
foreach v [list a c] {
  cellname create top_$v; load top_$v; box 0 0 0 0
  magic::gencell sky130::sky130_fd_pr__nfet_01v8 inst_$v w [env W_$v 12.0] l [env L 4.0] nf [env NF_$v 16] conn_gates 1 guard 1 full_metal 1 viagl 100 viagr 100
  save top_$v
  set child [lindex [cellname list children top_$v] 0]
  load $child
  gds write fet_$v.gds
  puts "PCELL $v $child"
}
quit -noprompt
