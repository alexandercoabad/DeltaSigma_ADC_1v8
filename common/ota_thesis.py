"""Folded-cascode opamp with second-stage gain booster (A. C. Abad, M.Sc. thesis, DLSU 2011, Fig. 5.5; after R. Yap), re-sized for Sky130 3.3 V thick-oxide devices.
Topology: M1/M2 nch input pair on tail M3; M4/M5 pch sources whose gates are the node n1; M6/M7 pch cascodes with gate at ground; M8/M9 nch sinks;
M10 (pch, gate = cc node) / M11 (nch sink) second stage; Miller capacitor CC from vout to the cc node; M12/M13 resistor-less bias diode pair gives vb. Without CC it is the thesis comparator."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amp_core
L=1.0
# thesis (0.35 um, 1.5 V): M1,M2 33/1; M3 19; M4,M5 22; M6,M7 18; M8,M9 20; M10 28; M11 36.6; M12 3.23; M13 1; Cc 1.5 pF.  Re-sized here for 3.3 V thick-oxide devices (all L = 1 um, bias pair longer)
W=dict(M1=30,M2=30,M3=5,M4=7,M5=7,M6=8,M7=8,M8=4,M9=4,M10=60,M11=45,M12=0.5,M13=1.0)   # v2: wider input pair, smaller Cc (v1: M1,M2 14 um, Cc 2.5 pF)
LL=dict(M12=8,M13=5)
CC=1.5e-12
def core(inp,inn,out,vdd='vdda',W=W,L=L,LL=LL,CC=CC,pre=''):
    g=lambda k: LL.get(k,L)
    s=''
    n=lambda x: pre+x
    s+=amp_core.mos(pre+'M1','n',n('n3'),inn,n('n4'),'0',W['M1'],g('M1'))
    s+=amp_core.mos(pre+'M2','n',n('n2'),inp,n('n4'),'0',W['M2'],g('M2'))
    s+=amp_core.mos(pre+'M3','n',n('n4'),n('vb'),'0','0',W['M3'],g('M3'))
    s+=amp_core.mos(pre+'M8','n',n('n1'),n('vb'),'0','0',W['M8'],g('M8'))
    s+=amp_core.mos(pre+'M9','n',n('cc'),n('vb'),'0','0',W['M9'],g('M9'))
    s+=amp_core.mos(pre+'M11','n',out,n('vb'),'0','0',W['M11'],g('M11'))
    s+=amp_core.mos(pre+'M13','n',n('vb'),n('vb'),'0','0',W['M13'],g('M13'))
    s+=amp_core.mos(pre+'M4','p',n('n3'),n('n1'),vdd,vdd,W['M4'],g('M4'))
    s+=amp_core.mos(pre+'M5','p',n('n2'),n('n1'),vdd,vdd,W['M5'],g('M5'))
    s+=amp_core.mos(pre+'M6','p',n('n1'),'0',n('n3'),n('n3'),W['M6'],g('M6'))
    s+=amp_core.mos(pre+'M7','p',n('cc'),'0',n('n2'),n('n2'),W['M7'],g('M7'))
    s+=amp_core.mos(pre+'M10','p',out,n('cc'),vdd,vdd,W['M10'],g('M10'))
    s+=amp_core.mos(pre+'M12','p',n('vb'),n('vb'),vdd,vdd,W['M12'],g('M12'))
    if CC: s+=f"C{pre}cc {out} {n('cc')} {CC}\n"
    return s
