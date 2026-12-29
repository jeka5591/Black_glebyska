sc.render.engine = "CYCLES"
sc.cycles.samples = 36
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.use_denoising = False
sc.cycles.use_adaptive_sampling = True
sc.cycles.sample_clamp_indirect = 2.8
sc.render.use_persistent_data = True
sc.world = bpy.data.worlds.new("November sky")
sc.world.use_nodes = True
sc.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.179, 0.198, 0.227, 1)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.resolution_percentage = 100


def aim(o, source, target):
    o.location = source
    o.rotation_euler = (P(target) - P(source)).to_track_quat("-Z", "Y").to_euler()


def lamp(name, source, at, dims, power, kelvin):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = dims
    l.energy = power
    l.color = kelvin
    o = attach(name, l)
    aim(o, source, at)


lamp("Lightbox / key", (-1.54, -1.93, 2.84), (0, -0.061, 1.21), (1.72, 2.24), 76, (1, 0.921, 0.88))
lamp("Silk / fill", (1.72, -1.42, 1.93), (0, 0, 1.14), (1.5, 2.14), 30, (0.89, 0.919, 1))
lamp("Edge / skylight", (1.15, 0.72, 2.27), (0, 0.021, 1.35), (0.78, 1.69), 75, (0.7, 0.83, 1))
lamp("Edge / warm", (-1.68, 0.73, 1.59), (0, 0.12, 1.03), (0.51, 1.81), 42, (1, 0.9, 0.82))
lamp("Soft bounce", (0.06, -1.103, 0.86), (0, -0.088, 1.43), (0.43, 0.88), 2.24, (1, 0.79, 0.643))
lamp("Eyes / catch", (-0.39, -1.34, 1.96), (0, -0.09, 1.61), (0.315, 0.134), 3.73, (1, 0.98, 0.955))
seamless = mat("Studio / neutral slate", "778693", 0.94)
profile = (
    [(120, -0.54), (2470, -0.54)]
    + [(2470 + 1640 * sin(a), 1639.46 - 1640 * cos(a)) for a in np.linspace(0.015, pi / 2, 36)]
    + [(4110, 6000)]
)
surface = grid(
    "Infinite sweep",
    [[(r * sin(a), r * cos(a), z) for a in np.arange(120) * tau / 120] for r, z in profile],
    seamless,
    0,
    True,
    True,
)
surface.data.polygons[-1].use_smooth = False
views = {}


def camera(name, pos, at, frame, w, h):
    c = bpy.data.cameras.new(name)
    ob = attach(name, c)
    aim(ob, pos, at)
    c.clip_start = 0.025
    c.clip_end = 30
    c.lens = 36 * (P(at) - P(pos)).length / frame
    c.display_size = 0.1
    views[name] = (ob, w, h)


camera("HandL", (0.359, -0.811, 0.711), (0.194, -0.062, 0.764), 0.304, 850, 995)
camera("HandR", (-0.459, -0.811, 0.711), (-0.207, -0.062, 0.764), 0.304, 850, 995)
camera("Hands", (0.014, -1.147, 0.71), (-0.005, -0.056, 0.768), 0.793, 1360, 636)
camera("Nape", (-0.12, 0.748, 1.586), (-0.012, 0.013, 1.621), 0.371, 890, 998)
camera("Neck", (0.93, 0.815, 1.631), (0.0, -0.016, 1.561), 0.543, 900, 928)
camera("Turn", (-0.49, -0.694, 1.728), (-0.009, -0.058, 1.597), 0.409, 946, 1090)
camera("Portrait", (-0.381, -1.079, 1.688), (-0.006, -0.057, 1.557), 0.513, 1040, 1232)
camera("Study", (0.011, -0.916, 1.666), (-0.007, -0.067, 1.597), 0.37, 960, 1030)
camera("Full", (0.026, -3.482, 1.439), (-0.007, -0.008, 0.876), 1.955, 975, 1440)
camera("Reverse", (0.694, 3.52, 1.424), (0, 0.03, 0.881), 1.96, 927, 1344)
camera("Profile", (-1.217, -0.193, 1.623), (0.0, -0.041, 1.576), 0.474, 940, 1020)
camera("Side", (-3.62, -0.085, 1.356), (-0.022, -0.041, 0.891), 1.958, 847, 1340)
camera("ThreeQuarter", (-1.614, -3.24, 1.452), (-0.011, -0.042, 0.896), 1.968, 960, 1416)
camera("Footwear", (-0.397, -0.833, 0.307), (-0.001, -0.08, 0.114), 0.58, 1024, 709)
camera("Detail", (0.49, -0.962, 1.413), (0, -0.097, 1.247), 0.687, 1032, 1004)


def select_camera(name, scale=1):
    sc.camera, w, h = views[name]
    sc.render.resolution_x = int(w * scale)
    sc.render.resolution_y = int(h * scale)


for name, (o, w, h) in views.items():
    o["width"] = w
    o["height"] = h
select_camera("Full")
if "store" in args:
    exec(Path("store.py").read_text())
