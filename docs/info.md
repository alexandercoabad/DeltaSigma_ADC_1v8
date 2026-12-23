## How it works

A first-order, single-bit switched-capacitor delta-sigma modulator (one 1.8 V supply, 01v8 core devices, self-biased inverter integrator, StrongARM comparator, 1.024 MHz clock, OSR 128) feeds a 2nd-order CIC decimator (R = 128) directly: there are no level shifters and no 3.3 V rail. The output is a 10-bit code at 8 kS/s in a 4 kHz band.

## How to test

Apply 1.8 V to VDPWR (1x2 analog tile, 161 x 225.76 um; the template has no VAPWR). Drive ua[4] with a 1.024 MHz clock of 1.8 V swing. ua[3] is the common-mode voltage made on the chip (a self-biased replica, about 0.68 V in simulation, 0.64 to 0.72 V over corners): measure it, do not drive it. Set ua[1] to vcm + 0.4 V and ua[2] to vcm - 0.4 V, and drive ua[0] with the input around vcm (0.2 V peak is -6 dBFS). Read the code on uo_out[7:0] and uio_out[1:0].

## Status

This is a work in progress. The 1x2 tile (cropped hardened decimator and clock generator macro in `layout/dec_clk`) passes DRC and LVS (`layout/tile1x2/check_tile.sh`, also in the `tile1v8` job of the `pipeline` workflow: flat LVS 6137 devices / 3080 nets, 6 of 6 negatives detected) and the Tiny Tapeout precheck, 19 of 19 (latest run on commit 03c9833; the power rails run up to y = 221.76 um because the pin check wants them within 10 um of the top edge). Extracted-netlist simulation (capacitance only, clock generator as schematic, single runs): tt bin 7 55.5 dB, tt bin 9 41.6 dB (unexplained), ss 125 C 1.62 V 60.0 dB, fs 60.1 dB; see `layout/tile1x2/pex/RESULTS.md`. With the hardened clock generator's gate-level netlist in the loop (no macro wiring), nine TT tones give 43.2 to 68.4 dB, mean 57.0 dB; see `layout/tile1x2/pex/RESULTS_RUN3.md`. The 3.3 V tile of the sister repository is the checked baseline. See docs/PORT_STATUS.md.

## External hardware

A bench supply or source for each analog pin (vin, vrp, vrn, a 1.8 V 1.024 MHz clock; vcm is made on the chip and only measured). No bias resistor is used: the integrator input node is internal and floating, and its leakage on silicon is not modelled (docs/TT_PORT_NOTES.md).
