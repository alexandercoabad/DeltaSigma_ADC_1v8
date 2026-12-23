#!/usr/bin/env python3
"""Fig. 3 of the paper: bitstream of the extracted 1x2 tile (1.8 V, hardened clock-generator netlist in the loop) and the codes of the hardened decimator macro.
Environment: M (tone bin, default 5); BITS (default layout/tile1x2/pex/results_hardclk/pex-hardclk-tt_<M>_h/pex_tt_M<M>_h_bits.npy); HDLIB = checkout of google/skywater-pdk-libs-sky130_fd_sc_hd (gate-level cell models).
With HDLIB set the bits also go through layout/dec_clk/tt_um_cic2_decimator.nl.v (Icarus, functional models, no delays; tb/tb_cic_gl.v compares it with the RTL code by code); without it the RTL is used.
Older text of this docstring:
Input: layout/tile1x2/pex/results/tt_<M>/pex_tt_M<M>_bits.npy (+1/-1, 4096 bits, first bit taken at (256+0.4) clocks, sine vcm + 0.2 V*sin(2 pi fin t), fin = M*fclk/4096).
The bits go through rtl/cic2.v and rtl/cic_adc_out.v (Icarus); the ideal code is the input delayed by the CIC2 group delay (127.5 clocks) and scaled by the CIC2 droop.
usage: M=5 python3 tools/demo_waveforms_1v8.py  -> figures/paper_1v8_waveforms.pdf/.png, figures/demo/demo_data_1v8_M<M>.csv"""
import os, re, subprocess, tempfile, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = int(os.environ.get('M', 5))
b = np.load(os.environ.get('BITS', os.path.join(ROOT, 'layout/tile1x2/pex/results_hardclk/pex-hardclk-tt_%d_h/pex_tt_M%d_h_bits.npy' % (M, M))))
bits = (b > 0).astype(int); N = len(bits)
f = 1.024e6; T = 1/f; R = 128; A = 0.2; Vref = 0.4; start = 256; fin = M*f/N
d = tempfile.mkdtemp()
open(os.path.join(d, 'stim.txt'), 'w').write('\n'.join(map(str, bits)) + '\n')
HD = os.environ.get('HDLIB'); NL = os.path.join(ROOT, 'layout/dec_clk/tt_um_cic2_decimator.nl.v')
def cells():
    names = sorted(set(re.findall(r'sky130_fd_sc_hd__([a-z0-9_]+)', open(NL).read()))); f = []; inc = []
    for c in names:
        base = re.sub(r'_\d+$', '', c); f.append(os.path.join(HD, 'cells', base, 'sky130_fd_sc_hd__%s.v' % c)); inc += ['-I', os.path.join(HD, 'cells', base)]
    return f, inc
if HD:
    f, inc = cells()
    subprocess.run(['iverilog', '-g2005', '-DFUNCTIONAL', '-DUNIT_DELAY=#0', '-o', os.path.join(d, 's.vvp'), '-Ptb_gl.NBITS=%d' % N] + inc + [os.path.join(ROOT, 'tb/tb_cic_gl.v'),
                    os.path.join(ROOT, 'rtl/cic2.v'), os.path.join(ROOT, 'rtl/cic_adc_out.v'), NL] + f, check=True)
    subprocess.run(['vvp', 's.vvp'], cwd=d, check=True, stdout=subprocess.DEVNULL)
    code = np.array([int(l) for l in open(os.path.join(d, 'out_gl.txt'))]); rtl = np.array([int(l) for l in open(os.path.join(d, 'out_rtl.txt'))])
    print('gate-level vs RTL: %d codes, %d differ' % (len(code), int((code != rtl).sum())))
else:
    subprocess.run(['iverilog', '-g2005', '-o', os.path.join(d, 's.vvp'), '-Ptb_cic.NBITS=%d' % N, os.path.join(ROOT, 'tb/tb_cic.v'),
                    os.path.join(ROOT, 'rtl/cic2.v'), os.path.join(ROOT, 'rtl/cic_adc_out.v')], check=True)
    subprocess.run(['vvp', 's.vvp'], cwd=d, check=True, stdout=subprocess.DEVNULL)
    code = np.array([int(l) for l in open(os.path.join(d, 'out_code.txt'))])
K = len(code)
droop = (np.sin(np.pi*fin*R*T)/(R*np.sin(np.pi*fin*T)))**2
kk = np.arange(K); tin = (start + (kk+1)*R - 1 - 127.5 + 0.4)*T
expect = 512 + droop*512*(A/Vref)*np.sin(2*np.pi*fin*tin)
err = code[2:] - expect[2:]; rms = float(np.sqrt(np.mean(err**2)))
os.makedirs(os.path.join(ROOT, 'figures/demo'), exist_ok=True)
np.savetxt(os.path.join(ROOT, 'figures/demo/demo_data_1v8_M%d.csv' % M), np.c_[kk, code, expect], delimiter=',', header='output_index,rtl_code10,ideal_code', fmt=['%d', '%d', '%.2f'], comments='')
P = int(round(1/fin/T)); n0 = int(round(2/fin/T - start - 0.4));  # window starts where the input sine crosses zero going up, so panel (a) shows a sine
kb = np.arange(n0, n0+P); tb = (kb-n0)*T*1e6
x = A*np.sin(2*np.pi*fin*(start + kb + 0.4)*T)
plt.rcParams.update({'font.size': 7.5, 'axes.linewidth': 0.6})
fig, ax = plt.subplots(3, 1, figsize=(3.45, 3.3), constrained_layout=True, gridspec_kw=dict(height_ratios=[1, 1.1, 0.8]))
ax[0].step(tb, 2*bits[n0:n0+P]-1, where='post', color='C0', lw=0.5, label='bitstream q')
ax[0].plot(tb, x/Vref, color='C3', lw=1.4, label='input sine / $V_{ref}$')
ax[0].set_ylim(-1.15, 1.15); ax[0].set_xlim(0, P*T*1e6); ax[0].set_yticks([-1, 0, 1]); ax[0].grid(True, ls=':', alpha=0.5)
ax[0].set_xlabel('time ($\\mu$s), one input period = %d clocks' % P); ax[0].set_ylabel('normalised'); ax[0].text(0.012, 0.06, '(a)', transform=ax[0].transAxes, fontsize=7.5, bbox=dict(fc='w', ec='none', pad=1))
ax[0].legend(loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=6.5, frameon=False)
tt = (kk+1)*R*T*1e3; tc = np.linspace(0, N*T, 4000)
ax[1].plot(tc*1e3, 512 + droop*512*(A/Vref)*np.sin(2*np.pi*fin*(start*T + tc - 127.5*T)), 'C3', lw=0.9, label='ideal code (droop %.2f)' % droop)
ax[1].step(tt, code, where='post', color='C0', lw=0.6, alpha=0.6)
ax[1].stem(tt, code, linefmt='C2-', markerfmt='C2o', basefmt=' ', label='macro netlist, 8 kS/s' if HD else 'RTL code, 8 kS/s')
ax[1].set_xlim(0, N*T*1e3); ax[1].set_ylim(0, 1250); ax[1].set_ylabel('10-bit code'); ax[1].grid(True, ls=':', alpha=0.5)
ax[1].set_title('(b)', loc='left', fontsize=7, pad=2); ax[1].legend(loc='upper center', ncol=2, fontsize=6.5, frameon=False)
off = float(err.mean()); res = err - off
ax[2].axhline(0, color='0.5', lw=0.5); ax[2].axhline(off, color='C3', lw=0.8, ls='--', label='mean %.1f codes' % off)
ax[2].stem(tt[2:], err, linefmt='C0-', markerfmt='C0o', basefmt=' ', label='code $-$ ideal code')
ax[2].set_xlim(0, N*T*1e3); ax[2].set_xlabel('time (ms)'); ax[2].set_ylabel('error (codes)'); ax[2].grid(True, ls=':', alpha=0.5)
ax[2].set_title('(c)', loc='left', fontsize=7, pad=2); ax[2].legend(loc='upper center', ncol=2, fontsize=6.5, frameon=False); ax[2].set_ylim(-26, 24)
print('offset %.2f codes, rms after offset %.2f codes' % (off, float(res.std())))
for ext in ('pdf', 'png'): fig.savefig(os.path.join(ROOT, 'figures/paper_1v8_waveforms.' + ext), dpi=300)
print('M=%d fin=%.0f Hz period=%d clocks codes=%d droop=%.3f rms diff=%.2f codes' % (M, fin, P, K, droop, rms))
