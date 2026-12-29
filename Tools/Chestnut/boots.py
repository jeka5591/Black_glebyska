"""Dark walking boots, segmented lugs, brushed toe cap, reflective bands, cord laces."""

upper = mapped(
    mat("Boots / nubuck", "191916", 0.52, 0.022, 0.043, tex="data/nubuck.jpg"), "data/nubuck_n.jpg", 0.474
)
rubber = mat("Boots / graphite rubber", "232220", 0.552, 0, 0, 1340)
black = mat("Boots / crepe sole", "121213", 0.685, 0, 0, 1460)
bias = mat("Boots / dry seam", "363635", 0.661, 0, 0.03, 2167)
seal = mat("Boots / leather stay", "121415", 0.476, 0.043, 0.027, 1325)
meshcloth = mat("Boots / Cordura", "1a1b1b", 0.701, 0, 0.102, 1388)
reflect = mat("Boots / silver trim", "a6a8a2", 0.393, 0.46, 0.0, 2710)
thread = mat("Boots / stitching", "555553", 0.6)
gunmetal = mat("Boots / eyelet", "444649", 0.365, 0.734)
lace = mat("Boots / black cord", "151517", 0.588, 0, 0.087, 1890)
dot = mat("Boots / tracer", "9b9991", 0.51, 0.14)
# Width, footbed asymmetry, welt height, arch contour and toe spring along the last.
sections = [
    (-196, 0.4, -10, 49, 49.34, 13),
    (-195, 11, -10, 49.8, 53, 12),
    (-191, 22, -9.6, 49.4, 61, 10),
    (-182, 35, -8.6, 47.4, 68, 6),
    (-169, 46.6, -7.2, 45.1, 74.9, 3),
    (-144, 54.1, -5.7, 42.2, 78.66, 1),
    (-118, 56, -2, 40.5, 83, 0),
    (-94, 56.5, 0.4, 39.6, 90.71, 0),
    (-76, 53.42, 1.9, 40.53, 101.4, 0),
    (-54, 49.02, 2.4, 42.9, 122.4, 1),
    (-36, 47.7, 2.7, 43.27, 153.3, 3.8),
    (-26, 47.3, 2.4, 43.6, 182, 5.3),
    (-17, 47.2, 2, 43.6, 205, 5.6),
    (6, 48.69, 0.2, 43.42, 213, 3.1),
    (26, 48.6, -0.9, 43.5, 207, 0.5),
    (46, 47.64, -2.16, 43.61, 186, 0),
    (63, 44, -2.86, 44.88, 170, 0),
    (76, 37, -3.3, 45.1, 159.43, 0.57),
    (84, 29, -3, 44.95, 142.8, 1.4),
    (90, 19, -3.55, 45.4, 117.4, 1.8),
    (93, 8, -3.6, 45.6, 83.8, 1.9),
    (94, 0.33, -4, 45.7, 46.1, 2.16),
]
rows = [
    float(y)
    for a, b in zip(sections, sections[1:])
    for y in np.linspace(a[0], b[0], max(1, ceil((b[0] - a[0]) / 5)), endpoint=False)
] + [94.0]
for s in [-1, 1]:
    theta = 0.175 - 0.079 * s

    def shoe(x, y, z):
        return P(
            (
                s * (92.5 - 1.6 * s + x * cos(theta) - y * sin(theta)),
                -3.6 + 11 * s + x * sin(theta) + y * cos(theta),
                z,
            )
        )

    def shell(y, t, extra=0.0):
        a, x0, z0, h, lo = lookup(sections, y)
        w = t * pi / 2
        # The toe is shaped separately from the inclined shaft.
        r = (0.57 * sin(y * 0.49 + t * 5) + 0.78 * cos(t * 9 + 0.194 * y)) * ga((y + 111) / 35)
        x = x0 + (a + extra + r) * sin(w)
        z = z0 + (h - z0) * max(0.00001, cos(w)) ** 0.744 + (extra + r) * cos(w)
        z -= 1.4 * ga((y + 105 + t * 7) / 3) * ga(t / 0.74)
        return shoe(x, y, z)

    def fit(name, rows, ma, rev, sub=0):
        a = np.asarray(rows)
        du = np.r_[0, np.cumsum(np.median(np.linalg.norm(np.diff(a, axis=1), axis=2), axis=0))]
        dv = np.r_[0, np.cumsum(np.median(np.linalg.norm(np.diff(a, axis=0), axis=2), axis=1))]
        uv = np.stack(np.meshgrid(du / 178.0, dv / 178.0), 2)
        grid(name, a, ma, sub, False, False, rev, uv)

    fit("Boot · last", [[shell(y, t) for t in np.linspace(-1, 1, 39)] for y in rows], upper, s < 0, 1)

    # Outsole, rubber toe roll and the pressed channels around the sole.
    def band(z, pad):
        verts = []
        for j in [1, -1]:
            for y in rows[::j]:
                a, x0, z0, h, lo = lookup(sections, y)
                verts.append(
                    shoe(
                        x0 + j * (a * (1 + pad * 0.0176)),
                        (y + 48) * (1 + pad * 0.00692) - 48.0,
                        lo + (z0 - lo) * z,
                    )
                )
        return verts

    grid(
        "Boot · cobbled heel",
        [
            band(z, pad)
            for z, pad in [
                (0.071, -3),
                (0.08, 2),
                (0.12, 4),
                (0.195, 4.7),
                (0.235, 4.6),
                (0.26, 3.43),
                (0.295, 3.1),
            ]
        ],
        black,
        1,
        True,
        True,
        s < 0,
    )
    grid(
        "Boot · protective rand",
        [
            band(z, pad)
            for z, pad in [
                (0.245, 1.6),
                (0.275, 3.61),
                (0.329, 5.1),
                (0.411, 5.13),
                (0.449, 4.14),
                (0.48, 4.47),
                (0.526, 4.84),
                (0.789, 4.34),
                (0.824, 3.82),
                (0.855, 4.11),
                (0.908, 4.18),
                (0.978, 3.62),
                (1.041, 2.91),
                (1.063, 0.6),
                (1.035, -1.47),
                (0.987, -3.6),
            ]
        ],
        rubber,
        1,
        True,
        True,
        s < 0,
    )
    for z, pad in [(0.808, 4.37), (0.953, 3.96)]:
        tube("Boot · welt", band(z, pad), 0.599, black, True, 6)
    # Lug tracks, inclined toward the centre with a separate waist and heel.
    for y in np.arange(-182, 83, 17.13):
        a, x0, z0, h, lo = lookup(sections, y)
        for j in [-1, 1]:
            v = []
            for r in [0.0, 0.174, 0.31]:
                row = []
                for forward, f in [(-1, 0), (1, 0), (1, 1), (0.59, 1.035), (-1, 1)]:
                    yy = y + forward * (5.17 + 2.94 * r) - 4.21 * f
                    a, x0, z0, h, lo = lookup(sections, yy)
                    row.append(shoe(x0 + j * (4 + (a - 0.41) * f), yy, lo + r * z0))
                v.append(row)
            grid("Boot · tread block", v, black, 0, True, True, j * s > 0)

    # Curved separate overlay from the round toe up to the vamp.
    def guard(t, u, r=1.48):
        edge = -111.0 - 9 * ga(t / 0.63) + 33 * abs(t) ** 3
        return shell(-196.0 + (196.0 + edge) * u, t, r)

    ts = np.linspace(-1, 1, 44)
    fit(
        "Boot · reinforced toe",
        [
            [guard(t, u, lift) for t in ts]
            for u, lift in [
                (0, 0.69),
                (0.013, 1.16),
                (0.055, 1.41),
                (0.10, 1.57),
                (0.16, 1.7),
                (0.26, 1.74),
                (0.43, 1.74),
                (0.59, 1.73),
                (0.73, 1.72),
                (0.91, 1.63),
                (0.991, 1.52),
                (1, 1.2),
                (1.01, -0.17),
            ]
        ],
        upper,
        s < 0,
        1,
    )
    for u in [0.93, 0.978]:
        tube("Boot · vamp seam", [guard(t, u, 1.92) for t in ts], 0.48, bias, False, 5)
    # Eye stays, reflective piping and double stitch around the heel counter.
    for j in [-1, 1]:

        def overlay(name, nodes, ma, pad):
            vs = []
            for i in np.linspace(0, len(nodes) - 1, 4 * len(nodes)):
                k = min(len(nodes) - 2, int(i))
                y1, t1, y2, t2 = np.array(nodes[k]) * (1.0 - (i - k)) + np.array(nodes[k + 1]) * (i - k)
                vs.append(
                    [
                        shell(y1 + u * (y2 - y1), j * (t1 + u * (t2 - t1)), pad)
                        for u in np.linspace(0, 1, 11)
                    ]
                )
            fit(name, vs, ma, j * s < 0, 1)

        overlay(
            "Boot · textile quarter",
            [
                (-102, 0.38, -88, 0.938),
                (-72, 0.25, -60, 0.956),
                (-52, 0.243, -43, 0.958),
                (-35, 0.2, -29, 0.943),
                (-18, 0.215, -11, 0.932),
                (-3, 0.26, 6, 0.945),
                (14, 0.31, 18, 0.951),
                (39, 0.38, 45, 0.952),
                (64, 0.34, 61, 0.946),
                (81, 0.274, 79, 0.952),
                (89, 0.269, 89, 0.981),
            ],
            meshcloth,
            1.25,
        )
        overlay(
            "Boot · curved stay",
            [
                (-112, 0.09, -112, 0.61),
                (-99, 0.19, -91, 0.49),
                (-68, 0.228, -65, 0.454),
                (-42, 0.212, -33, 0.472),
                (-23, 0.221, -11, 0.456),
                (-19, 0.24, 4, 0.43),
            ],
            seal,
            3.36,
        )
        overlay(
            "Boot · back counter",
            [
                (19, 0.66, 9, 0.952),
                (41, 0.574, 34, 0.97),
                (67, 0.515, 64, 0.978),
                (81, 0.55, 77, 0.977),
                (89, 0.29, 90, 0.98),
                (93, 0.18, 93, 0.972),
            ],
            seal,
            2.81,
        )
        for y in [-32, 1]:
            overlay(
                "Boot · reflective slant",
                [(y, 0.514, y - 41, 0.811), (y + 5.1, 0.514, y - 35.9, 0.811)],
                reflect,
                3.54,
            )
        tube(
            "Boot · quarter seam",
            [shell(y, j * (0.897 + 0.018 * sin(0.072 * y)), 2.96) for y in np.linspace(-83, 78, 43)],
            0.625,
            thread,
            False,
            5,
        )
        tube(
            "Boot · heel-stay seam",
            [shell(y, j * (0.61 + 0.055 * cos(y * 0.05)), 2.97) for y in np.linspace(25, 87, 27)],
            0.596,
            bias,
            False,
            5,
        )
    # Continuous tongue with cord eyelets, threaded crisscross lacing and pale tracers.
    laces = [
        (-104.0, 0.245),
        (-85.0, 0.273),
        (-68.0, 0.269),
        (-53.0, 0.256),
        (-40.4, 0.263),
        (-31.5, 0.242),
        (-25.8, 0.241),
    ]
    fit(
        "Boot · tongue",
        [[shell(y, t, 2.7) for t in np.linspace(-0.243, 0.243, 17)] for y in np.linspace(-111, -7, 42)],
        seal,
        s < 0,
        1,
    )
    for y, m in laces:
        for j in (-1, 1):
            pos = shell(y, m * j, 5.54)
            ax = (shell(y, m * j + 0.021, 5.54) - pos).normalized()
            ay = (shell(y + 1, m * j, 5.54) - pos).normalized()
            tube(
                "Boot · eyelet",
                [pos + 3.46 * (cos(a) * ax + sin(a) * ay) for a in np.arange(13) * tau / 13],
                1.09,
                gunmetal,
                True,
                6,
            )

    def cord(points):
        tube("Boot · flecked cord", points, 2.071, lace, False, 7)
        for k in range(2, len(points) - 1, 5):
            a = points[k]
            b = points[k + 1]
            tube("Lace · pale tracer", [a, a.lerp(b, 0.453)], 2.129, dot, False, 6)

    for i, (y, m) in enumerate(laces):
        for j in [-1, 1]:
            if i == 0 and j < 0:
                continue
            y2, m2 = laces[max(i - 1, 0)]
            span = []
            for t in np.linspace(0, 1, 22):
                u = -j * m2 * (1 - t) + j * m * t
                off = 5.28 + (3.48 + 2.36 * j) * sin(t * pi)
                pt = shell(y2 + (y - y2) * t, u, off)
                pt.y -= 3.9 * sin(pi * t) * clamp((y + 65) / 23)
                span.append(pt)
            cord(span)
    for a in [-1, 1]:
        start = shell(-25.8, 0.24 * a, 5.61)
        local = [start] + [
            shoe(a * x, y, z)
            for x, y, z in [
                (16, -46, 163),
                (5, -47, 159),
                (16, -52, 154),
                (36, -59, 142),
                (41, -56, 132),
                (28, -52, 135),
                (4, -48, 153),
            ]
        ]
        tube("Lace · tied loop", smooth(local, 5), 2.09, lace, False, 7)
        line = smooth(
            [
                shoe(a * x, y, z)
                for x, y, z in [(6, -48, 159), (22, -62, 142), (39, -72, 123), (47, -85, 89), (57, -96, 63)]
            ],
            5,
        )
        tube("Lace · end", line, 1.95, lace, False, 6)
        tube(
            "Lace · black aglet",
            [line[-1], line[-1] + P((s * a * 1.05, -3.78, -10.98))],
            2.08,
            seal,
            False,
            7,
        )
