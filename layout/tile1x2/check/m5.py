import pya
l = pya.Layout(); l.read(src); t = l.top_cell()
for (a, b) in ((72, 20), (72, 16), (72, 5), (71, 44)):
    i = l.find_layer(a, b); n = 0 if i is None else pya.Region(t.begin_shapes_rec(i)).count()
    print("layer %d/%d shapes: %d" % (a, b, n))
