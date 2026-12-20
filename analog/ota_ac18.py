"""1.8 V OTA (20/20 um, L 0.5, header 60, footer 20) open-loop gain, GBW, phase margin, current, bias point at the PVT corners (unity-feedback AC bench of ota_sweep18.py).
usage: DEVSET=1v8 SKY130PR=... python3 analog/ota_ac18.py   -> results/1v8/ota_ac18.json"""
import os, sys, json
os.environ['DEVSET'] = '1v8'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ota_sweep18 as o
out = {}
for name, c, t, v in (('tt_27', 'tt', 27, 1.8), ('ss_125_1v62', 'ss', 125, 1.62), ('ff_m40_1v98', 'ff', -40, 1.98), ('sf_27', 'sf', 27, 1.8), ('fs_27', 'fs', 27, 1.8), ('tt_110', 'tt', 110, 1.8), ('tt_m40', 'tt', -40, 1.8)):
    out[name] = o.run(20.0, 20.0, 0.5, 60.0, 20.0, corner=c, temp=t, vdd=v); print(name, out[name], flush=True)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', '1v8'); os.makedirs(d, exist_ok=True)
json.dump(out, open(os.path.join(d, 'ota_ac18.json'), 'w'), indent=1)
