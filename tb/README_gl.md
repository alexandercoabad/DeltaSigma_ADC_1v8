Gate-level check of the hardened decimator macro (used by tools/demo_waveforms_1v8.py):
`git clone --depth 1 https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hd.git /tmp/hdlib; HDLIB=/tmp/hdlib M=5 python3 tools/demo_waveforms_1v8.py`
Compiles layout/dec_clk/tt_um_cic2_decimator.nl.v with the functional cell models (-DFUNCTIONAL, no delays, no wire parasitics) next to the RTL and compares the codes. Result on the hardened-clock bin-5 stream: 31 of 31 codes identical.
