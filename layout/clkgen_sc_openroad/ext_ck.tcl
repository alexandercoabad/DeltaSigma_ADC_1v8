gds readonly true
gds rescale false
gds read clkgen_sc.gds
load clkgen_sc
select top cell
port makeall
flatten clkgen_sc_flat
load clkgen_sc_flat
select top cell
extract no all
extract do local
extract all
ext2spice lvs
ext2spice -o clkgen_sc_ext.spice clkgen_sc_flat
quit -noprompt
