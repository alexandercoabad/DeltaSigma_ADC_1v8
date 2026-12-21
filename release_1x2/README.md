# 1x2 version (161 x 225.76 um)

Same circuit and layout blocks as the 2x2 tile, fitted into the 1x2 analog tile (template `tt_analog_1x2.def`, VDPWR/VGND only, `uses_vapwr: false`).
- The hardened decimator + clock-generator macro (`layout/dec_clk`), cropped with `crop_decimator.py` (y0 = 24.48 um: only empty fill/tap rows and PDN removed, 161.0 x 87.04 um), fills the die width at the top; the analog blocks are below it.
- Power stripes (met4, 1.6 um wide) run only over the analog area, y 4-128 um, at x 155.6-157.2 (VDPWR) and 158.4-160.0 (VGND).
- Local checks (`layout/tile1x2/check_tile.sh`): all nets routed, Magic DRC 0, KLayout official deck 0, flat Netgen LVS match, 6/6 fault-injected references detected.
- Not done: Tiny Tapeout precheck of this 1x2 tile on GitHub; SNDR with the macro's clock generator in the loop.
- The crop was checked only by the tile checks above (the hardening flow's checks were not repeated on the cropped macro).
- The macro's own LVS was done by the hardening flow; here its reference is the Magic-extracted netlist of its GDS.
