"""Picture of the tile GDS (klayout -b -r render_tile.py; env PDK_ROOT; optional -rd gds=..., -rd png=...)."""
import pya, os
lyp = os.path.join(os.environ["PDK_ROOT"], "sky130A/libs.tech/klayout/tech/sky130A.lyp")
g = globals().get('gds', 'tile.gds'); o = globals().get('png', 'tile_layout.png')
lv = pya.LayoutView(); lv.load_layout(g, True); lv.load_layer_props(lyp)
lv.set_config("background-color", "#ffffff"); lv.set_config("grid-visible", "false")
lv.max_hier(); lv.zoom_fit(); lv.save_image(o, 2400, int(2400 * 226 / 319))
