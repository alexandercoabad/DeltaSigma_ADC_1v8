"""Self-biased inverter integrator OTA (the one in the tile), same devices as dsm1.py: enable header/footer plus the CMOS inverter. Input = gate `inn`; `inp` is unused (the bench puts the operating point at the trip point through the unity-feedback resistor)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import amp_core
def core(inp, inn, out, vdd='vdda'):
    s = amp_core.mos("hp", 'p', 'vcp', '0', vdd, vdd, amp_core.HDR_W, 0.5)
    s += amp_core.mos("p", 'p', out, inn, 'vcp', 'vcp', amp_core.WP, amp_core.L)
    s += amp_core.mos("n", 'n', out, inn, 'vcn', '0', amp_core.WN, amp_core.L)
    s += amp_core.mos("hn", 'n', 'vcn', vdd, '0', '0', amp_core.FTR_W, 0.5)
    return s
