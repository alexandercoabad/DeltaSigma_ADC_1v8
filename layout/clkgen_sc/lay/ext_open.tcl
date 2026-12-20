gds readonly true
gds rescale false
gds read clkgen_sc_open.gds
load clkgen_sc
flatten clkgen_sc_flat
load clkgen_sc_flat
select top cell
extract no all
extract do local
extract all
ext2spice lvs
ext2spice -o clkgen_sc_ext_open.spice clkgen_sc_flat
quit -noprompt
