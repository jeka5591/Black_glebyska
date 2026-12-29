"""Dark polished acetate, shaped lens seat, bevelled fronts and brushed hinges."""

acetate = mat("Frames / black spruce acetate", "171b19", 0.252, 0.079)
rub = mat("Frames / matt black ear pads", "161816", 0.412)
steel = mat("Frames / brushed silver", "afb3ad", 0.34, 0.73, 0, 3500)
nickel = mat("Frames / hinge grooves", "575b55", 0.391, 0.53)
lens = mat("Lenses / smoky clear", "d6e5e2", 0.078)
bs = lens.node_tree.nodes["Principled BSDF"]
bs.inputs["Transmission Weight"].default_value = 0.598
bs.inputs["Alpha"].default_value = 0.206
bs.inputs["IOR"].default_value = 1.409
bs.inputs["Specular IOR Level"].default_value = 0.44
lens.surface_render_method = "BLENDED"
# A nearly flat top, slanted nose edge and soft corners matched to the head-on photograph.
knots = [
    (6.51, -3.15),
    (7.7, 0.76),
    (12.21, 3.54),
    (23.33, 6.32),
    (38.9, 8.05),
    (52.25, 8.25),
    (58.87, 6.81),
    (61.97, 2.77),
    (62.05, -5.75),
    (60.05, -16.39),
    (57.69, -22.08),
    (52.39, -26.91),
    (44.89, -29.17),
    (31.78, -29.54),
    (21.63, -28.11),
    (14.6, -24.24),
    (10.32, -18.54),
    (7.8, -11.02),
]
outline = np.array(
    [
        tuple(cubic([(x, z, 0) for x, z in knots[-1:] + knots + knots[:2]], 1 + k / 5))[:2]
        for k in range(len(knots) * 5)
    ]
)


def surface(x, z):
    return CY - 22.99 + 0.00269 * x * x - 0.095 * (z + 5)


for s in [-1, 1]:

    def fx(x, y, z):
        return P((s * x, y, EYE + z))

    rim = []
    for frac, offset in [
        (0, 1.42),
        (-0.21, 0.38),
        (-0.05, -1.23),
        (0.25, -1.74),
        (0.63, -1.91),
        (0.94, -1.61),
        (1.0, -1.09),
        (1.0, 1.24),
        (0.89, 1.87),
        (0.58, 2.09),
        (0.16, 1.85),
    ]:
        row = []
        for k, (x, z) in enumerate(outline):
            dx, dz = outline[(k + 1) % len(outline)] - outline[k - 1]
            nx, ny = np.array([-dz, dx]) / hypot(dx, dz)
            strength = (
                2.56
                + 2.48 * clamp((z + 17) / 20) ** 2
                + 1.91 * ga((x - 61) / 7) * ga((z - 3) / 10)
                + 1.2 * ga((x - 9) / 6) * ga((z - 1) / 7)
            )
            u = x + strength * nx * frac
            v = z + strength * ny * frac
            row.append(fx(u, surface(u, v) + offset, v + 3.97))
        rim.append(row)
    grid("Eyewire · polished rim", rim + [rim[0]], acetate, 1, True, False, s < 0)
    pane = []
    for k in [0.002, 0.12, 0.26, 0.4, 0.52, 0.65, 0.76, 0.87, 0.96, 1.006]:
        row = []
        for x, z in outline:
            xx = 34 + (x - 34) * k
            zz = -10.64 + (z + 10.64) * k
            row.append(fx(xx, surface(xx, zz) - 1.21 * (1 - k * k), zz + 3.97))
        pane.append(row)
    grid("Lens · curved", pane, lens, 0, True, False, s < 0)

    def temple(name, nodes, material):
        loops = []
        for x, y, z, w, h in nodes:
            loops.append(
                [
                    fx(
                        x + 0.5 * w * copysign(abs(cos(a)) ** 0.45, cos(a)),
                        y,
                        z + 0.5 * h * copysign(abs(sin(a)) ** 0.45, sin(a)),
                    )
                    for a in np.arange(16) * tau / 16
                ]
            )
        return grid(name, loops, material, 1, True, True, s > 0)

    temple(
        "Square lug",
        [
            (64, -121.4, 5, 8, 7.8),
            (64.9, -121, 5.3, 9.78, 9.35),
            (65.2, -117.9, 5.1, 10.48, 10.2),
            (66.38, -113, 5.62, 7.69, 9.05),
            (68, -111.1, 5.57, 5.56, 8.49),
        ],
        acetate,
    )
    temple(
        "End piece",
        [(68, -112, 5.7, 5.68, 9.52), (68.25, -109, 5.9, 5.22, 8.1), (68.94, -105.23, 6, 5.12, 8.09)],
        acetate,
    )
    for k in range(3):
        y = -105.77 + 3.46 * k
        temple(
            "Hinge · satin facet " + str(k + 1),
            [
                (69 + 0.44 * k, y, 6, 5.53, 8.16),
                (69.07 + 0.44 * k, y + 0.22, 6, 5.57, 8.36),
                (69.35 + 0.44 * k, y + 3.17, 6.22, 5.51, 8.36),
                (69.44 + 0.44 * k, y + 3.39, 6.23, 5.46, 8.15),
            ],
            steel,
        )
    temple("Hinge core", [(68.6, -106, 6, 5.05, 7.86), (70.66, -94, 6, 5.06, 7.75)], nickel)
    temple(
        "Temple",
        [
            (70.29, -95.6, 6.21, 5.59, 8.32),
            (70.68, -91.6, 6.4, 5.11, 7.94),
            (72.82, -70, 8.24, 4.52, 7.05),
            (74.61, -47, 10.58, 4.34, 6.51),
            (75.25, -35.62, 11.06, 4.19, 6.95),
            (75, -27, 10.67, 4.21, 6.66),
        ],
        acetate,
    )
    temple(
        "Temple · tip",
        [
            (75.13, -33, 10.94, 4.38, 6.93),
            (74.72, -21.5, 10.32, 4.48, 6.76),
            (72.48, -9.6, 3.31, 4.66, 8.41),
            (70.55, -4.2, -12, 5.11, 9.21),
            (70, -1.81, -18.96, 3.81, 5.14),
        ],
        rub,
    )
    tube("Hinge · axis", [fx(66.9, -112, 2.35), fx(66.9, -112, 9.68)], 1.32, nickel, False, 12)
    ball("Rest", fx(8.42, CY - 19.32, -7.12), (2.15, 3.81, 6.5), acetate, (0.16, -s * 0.2, 0.0))
# Rounded bridge dips in the middle and grows into the top corners of the eyewires.
bridge = []
for x, b, t, cy in [
    (-14, 0.12, 7.91, -0.17),
    (-10, -2.14, 6.4, -0.23),
    (-7.35, -4.28, 5.46, -0.54),
    (-5.64, -5.42, 5.11, -0.8),
    (-4.38, -3.54, 4.97, -0.9),
    (-2.39, -2.62, 4.71, -1.03),
    (0, -2.35, 4.64, -1.08),
    (2.39, -2.62, 4.71, -1.03),
    (4.38, -3.54, 4.97, -0.9),
    (5.64, -5.42, 5.11, -0.8),
    (7.35, -4.28, 5.46, -0.54),
    (10, -2.14, 6.4, -0.23),
    (14, 0.12, 7.91, -0.17),
]:
    row = []
    for a in np.arange(20) * tau / 20:
        v = (b + t) * 0.5 + (t - b) * 0.5 * copysign(abs(sin(a)) ** 0.55, sin(a))
        row.append((x, surface(x, v) + cy + 2.16 * copysign(abs(cos(a)) ** 0.65, cos(a)), EYE + v + 3.97))
    bridge.append(row)
grid("Saddle bridge", bridge, acetate, 2, True, True)
