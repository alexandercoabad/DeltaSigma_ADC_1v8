"""Design sizes of the 1.8 V modulator, read from design/params.json.
  python3 design/params.py env      shell exports for the layout generators (eval "$(python3 design/params.py env)")
  python3 design/params.py ota_sch  SPICE schematic of the OTA core (layout/ota/ota_core_sch.spice) on stdout
  python3 design/params.py check    compare with the defaults in common/amp_core.py (exit 1 if they disagree)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'params.json')))
def total(d): return d['w_finger_um'] * d['fingers']
def env():
    o = P['ota']; e = {'OTA_DEV': '01v8'}
    for key, d in (('MP', 'core_p'), ('MN', 'core_n'), ('HP', 'header_p'), ('HN', 'footer_n')):
        e[key + '_W'] = o[d]['w_finger_um']; e[key + '_NF'] = o[d]['fingers']; e[key + '_L'] = o['L_um'] if key in ('MP', 'MN') else 0.5
    return e
def vcm_env():
    o = P['ota']; v = P['vcm_replica']; e = {'OTA_DEV': '01v8'}
    for key, d in (('MP', 'core_p'), ('MN', 'core_n'), ('HP', 'header_p'), ('HN', 'footer_n')):
        e[key + '_W'] = v[d]['w_finger_um']; e[key + '_NF'] = v[d]['fingers']; e[key + '_L'] = o['L_um'] if key in ('MP', 'MN') else 0.5
    return e
def vcm_sch():
    o = P['ota']; v = P['vcm_replica']
    return ("* vcm replica generated from design/params.json: inverter core at 1/%g of the OTA, output tied to input (self-biased), header on (gate enb, tied to gnd by the top level), footer on (gate en, tied to vdda by the top level)\n" % v['ratio']
            + ".subckt vcm_replica vcm vdda gnd en enb\n"
            f"XMhp rcp enb vdda vdda sky130_fd_pr__pfet_01v8 w={total(v['header_p']):g} l=0.5\n"
            f"XMp  vcm vcm rcp  rcp  sky130_fd_pr__pfet_01v8 w={total(v['core_p']):g} l={o['L_um']}\n"
            f"XMn  vcm vcm rcn  gnd  sky130_fd_pr__nfet_01v8 w={total(v['core_n']):g} l={o['L_um']}\n"
            f"XMhn rcn en gnd gnd  sky130_fd_pr__nfet_01v8 w={total(v['footer_n']):g} l=0.5\n.ends\n")
def ota_sch():
    o = P['ota']
    return (f"* Reference netlist generated from design/params.json: core {total(o['core_n']):g}/{total(o['core_p']):g} um, L {o['L_um']}, header {total(o['header_p']):g} um, footer {total(o['footer_n']):g} um (01v8 devices)\n"
            ".subckt ota_core vdda gnd g out en enb\n"
            f"XMhp vcp enb vdda vdda sky130_fd_pr__pfet_01v8 w={total(o['header_p']):g} l=0.5\n"
            f"XMp  out g   vcp  vcp  sky130_fd_pr__pfet_01v8 w={total(o['core_p']):g} l={o['L_um']}\n"
            f"XMn  out g   vcn  gnd  sky130_fd_pr__nfet_01v8 w={total(o['core_n']):g} l={o['L_um']}\n"
            f"XMhn vcn en  gnd  gnd  sky130_fd_pr__nfet_01v8 w={total(o['footer_n']):g} l=0.5\n.ends\n")
def check():
    sys.path.insert(0, os.path.join(HERE, '..', 'common')); os.environ['DEVSET'] = '1v8'
    import amp_core as a, math; o = P['ota']; bad = []
    v = P['vcm_replica']
    for k in ('core_n', 'core_p', 'header_p', 'footer_n'):
        if not math.isclose(total(v[k]) * v['ratio'], total(o[k])): bad.append(f'vcm_replica {k}: {total(v[k])} x {v["ratio"]} != OTA {total(o[k])}')
    for name, got, want in (('WN', a.WN, total(o['core_n'])), ('WP', a.WP, total(o['core_p'])), ('L', a.L, o['L_um']), ('HDR_W', a.HDR_W, total(o['header_p'])),
                            ('FTR_W', a.FTR_W, total(o['footer_n'])), ('TG_BASE_WN', a.TG_BASE_WN, P['switch']['wn_um']), ('TG_BASE_WP', a.TG_BASE_WP, P['switch']['wp_um'])):
        if not math.isclose(got, want): bad.append(f'{name}: amp_core {got} vs params.json {want}')
    print('\n'.join(bad) if bad else 'params.json and common/amp_core.py agree'); return 1 if bad else 0
if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if c == 'env': print('\n'.join(f'export {k}={v}' for k, v in env().items()))
    elif c == 'vcm_env': print('\n'.join(f'export {k}={v}' for k, v in vcm_env().items()))
    elif c == 'vcm_sch': print(vcm_sch(), end='')
    elif c == 'ota_sch': print(ota_sch(), end='')
    else: sys.exit(check())
