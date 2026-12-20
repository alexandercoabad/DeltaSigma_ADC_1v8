#!/usr/bin/env python3
"""Extra schematic-level tests of the 1.8 V modulator that need more than run_sndr.py (called by tools/extra_1v8.sh).
usage: python3 tools/aux_1v8.py <mode> [args]
  inl [pts]            DC input sweep (default 17 points, +-0.39 V, 1024 clocks averaged after 256 settling), gain error and INL in LSB10
  idle                 zero input, bit density and the largest spectral line in 0-10 kHz (bins 1-40 of N=4096)
  level                TT, input 0.283 / 0.04 / 0.004 V (-3 / -20 / -40 dBFS), bin 7
  psrr                 TT, 50 mV sine ripple on the supply at bin 11 (2.75 kHz), input 0.2 V at bin 7: input-referred ripple and PSRR
  powerup <g0>         no bias element: .ic v(g) = g0 (0 or 1.8 V), inputs 0 / +0.15 / -0.2 V for 24 clocks each; bit density of the last 8 clocks
  leak                 rleak 1e10 / 1e12 / 1e14 ohm, bin 7: SNDR and number of identical bits against the 1e10 run
  spread               300 random-start runs of an ideal first-order loop, same stimulus and analysis, bins 5,7,9,11 (no ngspice)
All modes force DEVSET=1v8; each ngspice run uses the default solver first and is repeated once with the Gear solver if it aborts. Results: results/1v8/extra/aux_<mode>*.json
Valid coherent bins for run_sndr.py are 4..13 (analyze.sndr uses +-3 bins around the tone and 16 in-band bins: bins 2, 3, 14, 15, 16 are not measured correctly).
"""
import os, sys, json
os.environ['DEVSET'] = '1v8'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'dsm1', 'sim')]
import numpy as np
import dsm1, run_dsm, analyze
R = os.path.join(ROOT, 'results', '1v8', 'extra'); os.makedirs(R, exist_ok=True)
VDD, VREF, N, SKIP, FCLK = 1.8, 0.4, 4096, 256, 1.024e6
mode = sys.argv[1] if len(sys.argv) > 1 else ''

def save(name, d):
    json.dump(d, open(os.path.join(R, f'aux_{name}.json'), 'w'), indent=1)
    print(name, json.dumps(d)[:600], flush=True)

def run(ncyc, patch=None, **kw):
    """run_dsm.run with an optional text patch on the netlist (supply ripple, .ic); default solver first, Gear if it aborts."""
    if patch:
        orig = dsm1.netlist
        dsm1.netlist = lambda **k: patch(orig(**k))
    try:
        try:
            return run_dsm.run(ncyc=ncyc, corner='tt', temp=27, vdd=VDD, vref=VREF, **kw)
        except Exception as e:
            print('default solver failed (%s), repeating with Gear' % str(e)[:80], flush=True)
            os.environ['SOLVEROPT'] = 'method=gear'
            try:
                return run_dsm.run(ncyc=ncyc, corner='tt', temp=27, vdd=VDD, vref=VREF, **kw)
            finally:
                os.environ.pop('SOLVEROPT', None)
    finally:
        if patch: dsm1.netlist = orig

def bits_of(t, c, T, n, skip):
    return analyze.bits_from(t, c['q'], T, VDD, n, skip)

def tone_amp(P, M, nsig=3):
    w = np.hanning(N)
    return 2 * np.sqrt(P[M - nsig:M + nsig + 1].sum() / (N * np.sum(w ** 2)))   # in units of the bit full scale (+-1)

if mode == 'inl':
    pts = int(sys.argv[2]) if len(sys.argv) > 2 else 17
    lev = np.linspace(-0.39, 0.39, pts); dens = []; fails = []
    for k, v in enumerate(lev):
        n = 256 + 1024
        try:
            t, c, T = run(n, vin_levels=[float(v)], hold_cycles=n)
        except Exception as e:
            fails.append(k); dens.append(None); print('FAIL', k, v, str(e)[:80]); continue
        b = (np.interp((np.arange(n) + 0.4) * T, t, c['q']) > VDD / 2).astype(int)[256:]
        dens.append(float(b.mean()))
        print('level', k, round(float(v), 3), dens[-1], flush=True)
    ok = [i for i, d in enumerate(dens) if d is not None]
    x = lev[ok]; y = np.array([dens[i] for i in ok]); p = np.polyfit(x, y, 1)
    inl = (y - np.polyval(p, x)) * 1024                                  # LSB10 = 1/1024 of the density range
    save('inl', dict(levels=lev.tolist(), density=dens, failed=fails, gain=float(p[0] * 2 * VREF),            # 1.0 = ideal (density 0..1 over +-VREF)
                     offset_V=float((0.5 - p[1]) / p[0]), gain_error_pct=float((p[0] * 2 * VREF - 1) * 100),
                     inl_lsb10=inl.tolist(), max_abs_inl_lsb10=float(np.abs(inl).max()), resolution_lsb10=1024 / 1024))
elif mode == 'idle':
    n = N + SKIP + 2
    t, c, T = run(n, vin_levels=[0.0], hold_cycles=n)
    b = bits_of(t, c, T, N, SKIP); x = b - b.mean(); w = np.hanning(N)
    P = np.abs(np.fft.rfft(x * w)) ** 2; P[0] = 0
    A = 2 * np.sqrt(P[1:41] / (N * np.sum(w ** 2)))
    pat = ''.join(str(int(v > 0)) for v in b[-16:])
    save('idle', dict(density=float((b > 0).mean()), last16=pat, max_line_0_10kHz_dBFS=float(20 * np.log10(A.max() + 1e-30)),
                      max_line_bin=int(1 + A.argmax()), max_line_4kHz_band_dBFS=float(20 * np.log10(A[:16].max() + 1e-30))))
elif mode == 'level':
    out = {}
    for name, amp in (('m3dBFS', 0.283), ('m20dBFS', 0.04), ('m40dBFS', 0.004)):
        t, c, T = run(N + SKIP + 2, fin=7 * FCLK / N, vin_amp=amp)
        r = analyze.sndr(bits_of(t, c, T, N, SKIP), 7, N, 128)
        out[name] = dict(vin_amp=amp, SNDR_dB=float(r['SNDR']), SFDR_dB=float(r['SFDR']), amp_dBFS=float(r['amp_dBFS']))
        print(name, out[name], flush=True)
    save('level', out)
elif mode == 'psrr':
    fr = 11 * FCLK / N; rip = 0.05
    patch = lambda s: s.replace(f"Vdda vdda 0 {VDD}\n", f"Vdda vdda 0 dc {VDD} sin({VDD} {rip} {fr:.6g})\n")
    assert 'sin(' in patch(dsm1.netlist(vdd=VDD, vref=VREF)), 'supply line not found: patch failed'
    t, c, T = run(N + SKIP + 2, patch=patch, fin=7 * FCLK / N, vin_amp=0.2)
    b = bits_of(t, c, T, N, SKIP); w = np.hanning(N)
    P = np.abs(np.fft.rfft((b - b.mean()) * w)) ** 2; P[0] = 0
    vin_ref = tone_amp(P, 11, nsig=1) * VREF                            # ripple seen at the input, V (+-1 bin: a +-3 bin window would add the Hann skirt of the bin-7 signal at bin 8)
    r = analyze.sndr(b, 7, N, 128)
    P0 = np.abs(np.fft.rfft((b - b.mean()) * w)) ** 2
    save('psrr', dict(ripple_V=rip, ripple_Hz=fr, input_referred_V=float(vin_ref), PSRR_dB=float(20 * np.log10(rip / vin_ref)),
                      SNDR_dB_with_ripple=float(r['SNDR']), note='bin 11 sits inside the 4 kHz band, so SNDR_dB_with_ripple includes the ripple line'))
elif mode == 'powerup':
    g0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    os.environ['SOLVEROPT'] = 'method=gear'                              # the forced start state needs the Gear solver
    patch = lambda s: s + f".ic v(g)={g0}\n"
    n = 72; lv = [0.0, 0.15, -0.2]
    t, c, T = run(n, patch=patch, vin_levels=lv, hold_cycles=24)
    q = (np.interp((np.arange(n) + 0.4) * T, t, c['q']) > VDD / 2).astype(int)
    dens = [float(q[24 * i + 16:24 * i + 24].mean()) for i in range(3)]
    ideal = [(v / VREF + 1) / 2 for v in lv]
    m = t > 16 * T
    save(f'powerup_g{g0:g}', dict(g0=g0, levels=lv, density_last8=dens, ideal_density=ideal, vcm_final=float(c['vcm'][-1]),
                                  g_at_t0=float(c['g'][0]), g_min=float(c['g'][m].min()), g_max=float(c['g'][m].max()), out_min=float(c['out'][m].min()), out_max=float(c['out'][m].max())))
elif mode == 'leak':
    ref = None; out = {}
    for r_ in (1e10, 1e12, 1e14):
        t, c, T = run(N + SKIP + 2, fin=7 * FCLK / N, vin_amp=0.2, rleak=r_)
        b = bits_of(t, c, T, N, SKIP); s = analyze.sndr(b, 7, N, 128)
        if ref is None: ref = b
        out[f'{r_:g}'] = dict(SNDR_dB=float(s['SNDR']), identical_bits=int((b == ref).sum()), first400_identical=bool((b[:400] == ref[:400]).all()))
        print(r_, out[f'{r_:g}'], flush=True)
    save('leak', out)
elif mode == 'spread':
    rng = np.random.default_rng(1); res = {}
    for M in (5, 7, 9, 11):
        s = []
        for _ in range(300):
            y = rng.uniform(-1, 1); off = rng.normal(0, 0.00625); n = np.arange(N + 64)
            x = 0.2 * np.sin(2 * np.pi * M * n / N) / VREF * 1.0; bb = np.empty(N + 64, bool)
            for i in range(N + 64):
                d = 1.0 if y > off else -1.0; bb[i] = d > 0; y = y + x[i] - d
            s.append(analyze.sndr(bb[64:].astype(float) * 2 - 1, M, N, 128)['SNDR'])
        s = np.array(s); res[f'bin{M}'] = dict(mean=float(s.mean()), sd=float(s.std()), p5=float(np.percentile(s, 5)), p95=float(np.percentile(s, 95)), min=float(s.min()), max=float(s.max()))
        print(M, res[f'bin{M}'], flush=True)
    save('spread', res)
else:
    print(__doc__); sys.exit(2)
