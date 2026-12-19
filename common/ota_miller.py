"""Plain two-stage Miller opamp (Allen, CMOS Analog Circuit Design, sec. 6.3): nch pair M1/M2 with pch mirror load M3/M4, nch tail M5, pch common-source second stage M6 with nch sink M7, Miller CC (+ optional nulling resistor RZ); same resistor-less M12/M13 bias pair as ota_thesis.py.
M1 gate = inverting input, M2 gate = non-inverting input."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import amp_core
L=1.0
W=dict(M1=30,M2=30,M3=8,M4=8,M5=5,M6=105,M7=45,M12=0.5,M13=1.0)
LL=dict(M12=8,M13=5)
CC=1.5e-12; RZ=1e3   # RZ: nulling resistor in series with CC (ideal R here; a poly resistor in layout)
def core(inp,inn,out,vdd='vdda',W=W,L=L,LL=LL,CC=CC,RZ=RZ,pre=''):
    g=lambda k: LL.get(k,L); n=lambda x: pre+x; s=''
    s+=amp_core.mos(pre+'M1','n',n('n3'),inn,n('n4'),'0',W['M1'],g('M1'))
    s+=amp_core.mos(pre+'M2','n',n('n2'),inp,n('n4'),'0',W['M2'],g('M2'))
    s+=amp_core.mos(pre+'M5','n',n('n4'),n('vb'),'0','0',W['M5'],g('M5'))
    s+=amp_core.mos(pre+'M3','p',n('n3'),n('n3'),vdd,vdd,W['M3'],g('M3'))
    s+=amp_core.mos(pre+'M4','p',n('n2'),n('n3'),vdd,vdd,W['M4'],g('M4'))
    s+=amp_core.mos(pre+'M6','p',out,n('n2'),vdd,vdd,W['M6'],g('M6'))
    s+=amp_core.mos(pre+'M7','n',out,n('vb'),'0','0',W['M7'],g('M7'))
    s+=amp_core.mos(pre+'M13','n',n('vb'),n('vb'),'0','0',W['M13'],g('M13'))
    s+=amp_core.mos(pre+'M12','p',n('vb'),n('vb'),vdd,vdd,W['M12'],g('M12'))
    if CC:
        if RZ: s+=f"R{pre}z {n('n2')} {n('zc')} {RZ}\nC{pre}cc {n('zc')} {out} {CC}\n"
        else: s+=f"C{pre}cc {n('n2')} {out} {CC}\n"
    return s
