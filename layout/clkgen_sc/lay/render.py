import pya, os
H = os.environ.get('SCDIR', os.getcwd())
lv = pya.LayoutView(); lv.load_layout(os.path.join(H, 'clkgen_sc.gds'), True)
lv.max_hier(); lv.zoom_fit()
lv.save_image(os.path.join(H, 'lay', 'clkgen_sc_layout.png'), 3200, 360)
