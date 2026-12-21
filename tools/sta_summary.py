#!/usr/bin/env python3
"""Worst setup/hold slack per corner of a hardened macro from its flow metrics.json. usage: python3 tools/sta_summary.py <metrics.json>"""
import sys, json, re
m = json.load(open(sys.argv[1])); rows = {}
for k, v in m.items():
    g = re.match(r'timing__(setup|hold)__(ws|tns)__corner:(\S+)', k)
    if g: rows.setdefault(g.group(3), {})[g.group(1) + '_' + g.group(2)] = v
print('%-22s %12s %12s %10s %10s' % ('corner', 'setup ws ns', 'hold ws ns', 'setup tns', 'hold tns'))
for c in sorted(rows): r = rows[c]; print('%-22s %12.3f %12.3f %10g %10g' % (c, r['setup_ws'], r['hold_ws'], r['setup_tns'], r['hold_tns']))
bad = [c for c, r in rows.items() if r['setup_ws'] < 0 or r['hold_ws'] < 0 or r['setup_tns'] or r['hold_tns']]
print('VIOLATIONS in: %s' % bad if bad else 'no setup/hold violation at any corner')
