"""Edge timing of the clock generator in the hardened macro from the flow's SDF (post-route parasitics) with an event-driven gate simulation.
usage: sdf_edges.py <netlist.v> <sdf> -> json (ns). Edges are referred to the rising edge of ui_in[1] (t=0); clock half period 488 ns."""
import re, sys, heapq, json, collections
nl, sdff = sys.argv[1:3]
t = open(nl).read()
cell = {}
for c, n, body in re.findall(r'\n\s*(sky130_fd_sc_hd__\w+)\s+(\S+)\s*\((.*?)\);', t, re.S):
    cell[n] = (c.replace('sky130_fd_sc_hd__', ''), {k: v.strip() for k, v in re.findall(r'\.(\w+)\(([^)]*)\)', body)})
OUT = {'X', 'Y', 'Q', 'Q_N', 'HI', 'LO'}
sinks = collections.defaultdict(list)
for n, (c, p) in cell.items():
    for k, v in p.items():
        if k not in OUT: sinks[v].append((n, k))
# sub-graph reachable from ui_in[1]
sub = set(); nets = {'ui_in[1]'}; fr = ['ui_in[1]']
while fr:
    x = fr.pop()
    for n, k in sinks[x]:
        c, p = cell[n]
        if n in sub or re.match(r'(df|sdf|dl[a-z]*latch|edf)', c): continue
        sub.add(n)
        for k2, v2 in p.items():
            if k2 in OUT and v2 not in nets: nets.add(v2); fr.append(v2)
def f(c, i):
    if re.match(r'(buf|dlygate|clkdlybuf|clkbuf|dlymetal)', c): return i['A']
    if c.startswith('inv') or c.startswith('clkinv'): return 1 - i['A']
    if c.startswith('nor2'): return 1 - (i['A'] | i['B'])
    if c.startswith('nand2'): return 1 - (i['A'] & i['B'])
    raise SystemExit('function of ' + c)
# SDF
s = open(sdff).read()
ic = {}
for a, b, r, fl in re.findall(r'\(INTERCONNECT (\S+) (\S+) \(([\d.:-]+)\) \(([\d.:-]+)\)\)', s):
    g = lambda z: float(z.split(':')[1])
    ic[(a.replace('\\', ''), b.replace('\\', ''))] = (g(r), g(fl))
arc = {}; missing = set(); fallback = set()
for blk in re.split(r'\n\s*\(CELL\b', s)[1:]:
    m = re.search(r'\(INSTANCE (\S+)\)', blk)
    if not m: continue
    nm = m.group(1).replace('\\', '')
    for a, o, rest in re.findall(r'\(IOPATH (?:\(\w+ )?(\w+)\)? (\w+) ((?:\([\d.:-]+\)\s*)+)\)', blk):
        g = lambda z: float(z.split(':')[1]) if ':' in z else float(z)
        tr = [g(x) for x in re.findall(r'\(([\d.:-]+)\)', rest)]
        if len(tr) == 2: arc.setdefault((nm, a, o), []).append((tr[0], tr[1]))
        else: missing.add((nm, a, o))
def arcd(nm, a, o, rising):
    L = arc.get((nm, a, o))
    if not L:    # arc broken by the STA (timing loop: the cross-coupled core): use the cell's other input pin
        L = [x for (n2, a2, o2), v in arc.items() if n2 == nm and o2 == o for x in v]; fallback.add((nm, a))
    return max(x[0 if rising else 1] for x in L)
def nm_(n): return n.replace('\\', '')
drv = {}
for n in sub:
    c, p = cell[n]
    for k, v in p.items():
        if k in OUT: drv[v] = (n, k)
val = {x: 0 for x in nets}
def settle():
    ch = True
    while ch:
        ch = False
        for n in sub:
            c, p = cell[n]; o = [k for k in p if k in OUT][0]
            i = {k: val.get(v, 0) for k, v in p.items() if k not in OUT}
            nv = f(c, i)
            if val[p[o]] != nv: val[p[o]] = nv; ch = True
val['ui_in[1]'] = 0; settle()
ports = {'p1a': 'uio_out[2]', 'p1ab': 'uio_out[3]', 'p1': 'uio_out[4]', 'p1b': 'uio_out[5]', 'p2': 'uio_out[6]', 'p2b': 'uio_out[7]', 'cc': 'uio_oe[7]'}
log = collections.defaultdict(list); q = []; seq = 0
def push(tm, net, v):
    global seq; seq += 1; heapq.heappush(q, (tm, seq, net, v))
def run_until(tend):
    while q and q[0][0] <= tend:
        tm, _, net, v = heapq.heappop(q)
        if val[net] == v: continue
        val[net] = v; log[net].append((tm, v))
        for n, k in sinks[net]:
            if n not in sub: continue
            c, p = cell[n]; o = [kk for kk in p if kk in OUT][0]
            i = {kk: val.get(vv, 0) for kk, vv in p.items() if kk not in OUT}
            nv = f(c, i)
            # schedule output (inertial: drop later pending events by re-evaluating at the time)
            d = arcd(nm_(n), k, o, nv == 1)
            push(tm + d + 0.0, '__eval__' + p[o], nv)
        # ic delays to sinks handled below
def simulate():
    # simple transport model with interconnect delay folded into the arc into the sink
    pass
# event loop with explicit per-sink interconnect delay
def go(tend):
    ev = []
    cnt = 0
    def sched(tm, net, v):
        nonlocal cnt; cnt += 1; heapq.heappush(ev, (tm, cnt, net, v))
    # pin-level values
    pin = {}
    for n in sub:
        for k, v in cell[n][1].items():
            if k not in OUT: pin[(n, k)] = val.get(v, 0)
    cur = dict(val)
    sched(0.0, 'ui_in[1]', 1); sched(488.28, 'ui_in[1]', 0); sched(976.56, 'ui_in[1]', 1); sched(976.56 + 488.28, 'ui_in[1]', 0)
    out = collections.defaultdict(list)
    pend = {}
    while ev:
        tm, _, net, v = heapq.heappop(ev)
        if tm > tend: break
        if net.startswith('@'):    # pin event: @inst/pin
            _, n, k = net.split('/', 2) if False else (None, *net[1:].split('|'))
            if pin[(n, k)] == v: continue
            pin[(n, k)] = v
            c, p = cell[n]; o = [kk for kk in p if kk in OUT][0]
            nv = f(c, {kk: pin[(n, kk)] for kk in p if kk not in OUT})
            key = (n, o)
            if pend.get(key, (None, cur[p[o]]))[1] == nv: continue
            d = arcd(nm_(n), k, o, nv == 1)
            pend[key] = (tm + d, nv); sched(tm + d, '#%s|%s' % (n, o), nv)
            continue
        if net.startswith('#'):    # output change
            n, o = net[1:].split('|'); key = (n, o); p = cell[n][1]
            if pend.get(key, (None, None)) != (tm, v): continue   # superseded (inertial)
            net = p[o]
            if cur[net] == v: continue
        else:
            if cur[net] == v: continue
        cur[net] = v; out[net].append((tm, v))
        src = ('ui_in[1]' if net == 'ui_in[1]' else None)
        for n, k in sinks[net]:
            if n not in sub: continue
            if net == 'ui_in[1]': dd = ic.get(('ui_in[1]', nm_(n) + '.' + k), (0, 0))
            else:
                dn, dk = drv[net]; dd = ic.get((nm_(dn) + '.' + dk, nm_(n) + '.' + k), (0, 0))
            sched(tm + dd[0 if v else 1], '@%s|%s' % (n, k), v)
    return out
out = go(3000.0)
res = {}
for name, pn in ports.items():
    res[name] = [(round(a, 3), b) for a, b in out[pn]]
print('arcs taken from the other pin (STA-broken loop):', sorted(fallback))
json.dump(res, open(sys.argv[3], 'w'), indent=0)
for name in ports:
    print(name, res[name][:7])
