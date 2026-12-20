import json, glob, os
H = os.path.dirname(os.path.abspath(__file__))
print('corner  temp  vdd |  dt1   dt2  early    cc  cc_fall_margin  I_uA  max p/pb skew')
for f in sorted(glob.glob(H + '/sim/pex_*.json')):
    try: r = json.loads(open(f).read().strip().splitlines()[-1])
    except Exception: continue
    print(f"{r['corner']:3} {r['temp']:6.0f} {r['vdd']:.2f} | {r['dead_time_p2fall_to_p1a_rise_ns']:5.2f} {r['dead_time_p1fall_to_p2_rise_ns']:5.2f} {r['early_open_p1a_fall_to_p1_fall_ns']:5.2f} {r['cc_rise_after_p2_fall_ns']:6.2f} {r['cc_fall_before_p2_rise_ns']:8.2f} {r['iavg_uA']:9.1f} {max(abs(v) for p in r['p_vs_pb_skew'].values() for v in p.values()):6.2f}")
