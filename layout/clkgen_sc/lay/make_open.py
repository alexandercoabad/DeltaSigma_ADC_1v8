"""layout negative test: remove one via2 of a signal stub from a copy of the GDS (open circuit)."""
import pya, os
H = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
ly = pya.Layout(); ly.read(os.path.join(H, '..', 'clkgen_sc.gds')); top = ly.top_cell(); l = ly.layer(69, 44)
bs = sorted(top.shapes(l).each(), key=lambda s: (s.bbox().left, s.bbox().bottom))
s = bs[len(bs) // 2]; print('removing via2 at', s.bbox()); top.shapes(l).erase(s)
ly.write(os.path.join(H, 'clkgen_sc_open.gds'))
