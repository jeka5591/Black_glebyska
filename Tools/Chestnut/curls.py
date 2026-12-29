"""Curled forelock, crown, temples and graduated nape. Each lock has a solid game
core, smaller individual strands for GLB, and a fine Cycles hair system for Blender."""

rng = np.random.default_rng(411)
unif = rng.uniform
sable = mat("Hair / chestnut root", "37231a", 0.623, 0, 0.043)
bark = mat("Hair / chestnut wave", "553b2b", 0.53, 0.022, 0.069, 0, 0, "data/chestnut.jpg")
mapped(bark, "data/cuticle.jpg", 0.746)
bs = bark.node_tree.nodes["Principled BSDF"]
bs.inputs["Specular IOR Level"].default_value = 0.167
bs.inputs["Anisotropic"].default_value = 0.37
tone = [
    mat("Hair / curl " + str(i), c, 0.493, 0, 0.054)
    for i, c in enumerate(["382314", "462d21", "5a3d28", "735139", "8e6549"])
]
fine = mat("Curls / melanin fibres", "583820", 0.455)
nt = fine.node_tree
p = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
p.parametrization = "MELANIN"
p.location = (90, -175)
for name, value in [
    ("Melanin", 0.629),
    ("Melanin Redness", 0.256),
    ("Roughness", 0.469),
    ("Radial Roughness", 0.43),
    ("Random Color", 0.264),
    ("Random Roughness", 0.23),
]:
    p.inputs[name].default_value = value
nt.links.new(p.outputs[0], nt.nodes["Material Output"].inputs["Surface"])


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 0.00001)


def spline(points, n):
    a = np.array(points, float)
    t = np.interp(
        np.linspace(0, 1, n),
        np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=-1))]
        / np.sum(np.linalg.norm(np.diff(a, axis=0), axis=-1)),
        np.arange(len(a)),
    )
    i = np.minimum(len(a) - 2, t.astype(int))
    u = (t - i)[:, None]
    l, b, c, d = a[np.maximum(i - 1, 0)], a[i], a[i + 1], a[np.minimum(i + 2, len(a) - 1)]
    return b + 0.5 * u * (c - l + u * (2 * l - 5 * b + 4 * c - d + u * (3 * b - 3 * c + d - l)))


def batch():
    return [[], [], [], 0]


locks = batch()
tips = [batch() for _ in tone]
strands = []
thickness = []


def ribbon(collection, verts, uv=None):
    n, m, _ = verts.shape
    ids = np.arange(n * m).reshape(n, m) + collection[3]
    t = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], 2)
    collection[0].append(verts.reshape(-1, 3))
    collection[1].append(t.reshape(-1, 4))
    if uv is not None:
        collection[2].append(uv.reshape(-1, 2))
    collection[3] += n * m


def emit(b, n, m):
    if b[0]:
        mesh(n, np.vstack(b[0]), np.vstack(b[1]).tolist(), m, uv=np.vstack(b[2]) if b[2] else None)


# Dark roots end well behind the eyebrows and hug the nape.
scalp = []
for z, cy, rx, ry, h in [
    (1545, 30, 34, 21, 11),
    (1559, 28, 52, 34, 19),
    (1591, 9, 66, 74, 32),
    (1619, -3, 79, 99, 39),
    (1652, -12, 81, 107, 22),
    (1689, -14, 76, 99, 3),
    (1717, -18, 56, 71, 2),
    (1727, -14, 35, 39, 0),
    (1728, -17, 2, 2, 0),
]:
    scalp.append([(rx * sin(a), cy - ry * cos(a), z + h * cos(a)) for a in np.arange(60) * tau / 60])
grid("Curls · undergrowth", scalp, sable, 2, True, True)


def grow(path, r, zone=0, features=False):
    n = 47 if features else (37 if zone == 1 else 28)
    curve = spline(path, n)
    # Introduce slight variation between the curls at the forehead.
    if features:
        shift = curve[:, 0] + 0.6 * curve[:, 2]
        curve[:, 0] += 2.63 * np.cos(shift * 0.158)
        curve[:, 1] += 3.1 * np.sin(shift * 0.269)
        curve[:, 2] += 2.54 * np.sin(shift * 0.144)

    t = np.linspace(0.0, 1.0, n)[:, None]
    # Raise the fringe over the eye openings, loosen the part on the left,
    # leave a curl dipping over the outside edge of the other temple.
    x, y, z = curve.T
    low = np.clip((1698 - z) / 77, 0, 1)
    front = np.clip((-y - 72) / 45, 0, 1)
    low_side = low * (1 - front) * np.clip((-y + 35) / 50, 0, 1)
    d = 0.5 + 0.5 * np.cos((x - 30) * 0.081)
    z += low * front * (21.1 + 3.92 * np.sin(x * 0.066) - 7.0 * np.exp(-(((x - 63) / 22) ** 2)))
    z += low_side * np.clip((abs(x) - 55) / 25, 0, 1) * 11.5
    y += np.clip((-y - 115) / 29, 0, 1) * 4.6
    x += np.sin(z * 0.067 + y * 0.021) * 3.2 + np.cos(z * 0.035 - 0.084 * y) * 1.58
    z += 15.6 * np.clip((z - 1640) / 107.0, 0.0, 1.0)
    z += 4.73 * np.cos(x * 0.066 + y * 0.062) + np.cos(y * 0.145) * 1.93
    y += 8.7 * np.clip((y - 28) / 38, 0, 1)
    y += 2.68 * np.sin(z * 0.106 + x * 0.073)
    # Break up repeated contours where neighbouring clumps overlap.
    x *= 1.005 - 0.054 * low
    y += np.clip((z - 1690) / 63, 0, 1) * 5.4
    # Propagate a smooth local frame along the curl without introducing flips.
    tang = unit(np.gradient(curve, axis=0))
    out = unit((curve - [0, -18, 1624]) * [1, 0.9, 0.82])
    side = np.zeros_like(tang)
    side[0] = unit(np.cross(out[0], tang[0]))
    for j in range(1, n):
        side[j] = unit(side[j - 1] - tang[j] * np.dot(tang[j], side[j - 1]))
    outward = unit(np.cross(tang, side))
    phase = unif(0, tau)
    twist = unif(-1.85, 1.85) * t + 0.39 * np.sin(t * 7 + phase) + unif(-0.52, 0.52)
    wid = side * np.cos(twist) + outward * np.sin(twist)
    nor = outward * np.cos(twist) - side * np.sin(twist)
    curve += np.sin(13 * t + phase) * outward * (r * 0.106) + np.cos(21 * t + phase) * side * r * 0.126
    taper = np.interp(
        t,
        [0, 0.09, 0.19, 0.38, 0.56, 0.72, 0.83, 0.94, 0.985, 1.0],
        [0.16, 0.52, 0.86, 0.98, 1.0, 0.863, 0.64, 0.28, 0.069, 0.004],
    )
    radius = r * taper * (1 + 0.11 * np.sin(t * 17 + phase) + 0.055 * np.cos(t * 28 + phase))
    A = radius * wid
    B = radius * nor * unif(0.58, 0.8)
    m = 16 if features else (13 if zone == 1 else 10)
    a = np.linspace(0, tau, m)[None, :, None]
    relief = (
        1
        + 0.101 * np.sin(a * 3 + phase + t[:, None, :])
        + 0.072 * np.cos(a * 5 + phase + np.sin(7 * t[:, None, :]))
    )
    shell = curve[:, None, :] + (0.71 * relief) * (A[:, None, :] * np.cos(a) + B[:, None, :] * np.sin(a))
    uv = np.empty((n, m, 2))
    uv[:, :, 0] = unif(0.037, 0.59) + np.linspace(0, unif(0.22, 0.38), m)
    uv[:, :, 1] = unif(0.008, 0.127) + t * unif(0.723, 0.87)
    ribbon(locks, shell, uv)
    # A few narrower clumps make the silhouette hold up in GLB without render hairs.
    for j in range(6 if features else 2 if zone else 1):
        theta = unif(0, tau) + unif(-0.4, 0.4) * np.sin(8 * t + phase) + t * unif(-0.61, 0.91)
        c = curve + (A * np.cos(theta) + B * np.sin(theta)) * unif(0.83, 1.17)
        c += nor * unif(-5.4, 5.4) * np.sin(pi * t) + t**2.7 * (wid * unif(-6, 6) + tang * unif(-4.4, 9))
        ang = np.linspace(0, tau, 6)[None, :, None]
        c = c[:, None, :] + (unif(0.27, 0.992) * taper**0.72)[:, None, :] * (
            np.cos(ang) * wid[:, None, :] + 0.76 * np.sin(ang) * nor[:, None, :]
        )
        ribbon(tips[int(np.clip(round(rng.normal(2, 1.05)), 0, 4))], c)
    count = 454 if features else 229 if zone else 128
    if "draft" in args:
        count = max(12, count // 3)
    T = t[None, :, :]

    def rnd(lo, hi):
        return unif(lo, hi, (count, 1, 1))

    th = rnd(0, tau) + rnd(-0.61, 0.61) * np.sin(rnd(2.1, 7.63) * T + phase) + T * rnd(-0.74, 0.74)
    q = phase + rnd(0, tau)
    scuff = np.where(rnd(0, 1) > 0.894, 3.38, 1.0)
    rad = rnd(0.27, 1.19) + 0.123 * np.sin(8 * T + q) + 0.095 * np.cos(12 * T + q)
    part = (
        rnd(-1.9, 1.9) * np.sin(11 * T + q)
        + rnd(-0.88, 0.88) * np.sin(20 * T + q)
        + scuff * rnd(-6, 6) * T**2.2
    )
    lift = scuff * rnd(-4.3, 6.19) * np.sin(T * pi) + rnd(-1.6, 1.64) * np.sin(14 * T + q)
    fan = scuff * rnd(-8, 11) * T**2.8
    paths = (
        curve[None]
        + rad * (A * np.cos(th) + B * np.sin(th))
        + wid * part
        + nor * lift
        + tang * fan
        + wid * rnd(-1.3, 1.3) * np.sin(29 * T + q)
        + nor * rnd(-0.99, 0.99) * np.sin(23 * T + q)
    )
    paths += rng.normal(0, 0.142, (count, n, 3)) + rng.normal(0, 0.001, (count, n, 1)) * tang
    sizes = rnd(0.046, 0.083) * np.interp(T, [0, 0.1, 0.76, 0.957, 1], [0.55, 1, 0.93, 0.56, 0.076])
    if "draft" in args:
        sizes *= 1.33
    strands.append(paths.astype("f"))
    thickness.append(sizes.astype("f"))


# Soft curls around the nape, the temples and both sides of the crown.
for band, count in enumerate([20, 25, 26, 21, 15]):
    for i in range(count):
        a = (i + 0.41 * band + unif(-0.19, 0.19)) * tau / count
        d = np.array([sin(a), -cos(a), 0])
        sideways = np.array([cos(a), sin(a), 0])
        up = np.array([0, 0, 1.0])
        front = max(0, cos(a))
        back = max(0, -cos(a))
        if band == 0 and (front > 0.03 or abs(cos(a)) < 0.32):
            continue
        if band == 1 and front > 0.76:
            continue
        width = [69, 88, 92, 79, 51][band]
        width = width * (1 + 0.149 * abs(cos(a))) + unif(-6, 6)
        elev = [
            1574 - 33 * back + 14 * front,
            1616 - 36 * back + 16 * front,
            1654 - 23 * back + 7 * front,
            1694 - 16 * back,
            1721 - 6 * back,
        ][band] + unif(-8, 8)
        ctr = np.array([0, -16, 0]) + d * width + up * elev
        # Cap fractures into separate irregular helices with axes tilted in slightly different directions.
        v = unif(-0.74, 0.74)
        ori = unif(-0.83, 0.77)
        across = sideways * cos(v) + d * sin(v)
        axis = unit(d * cos(v) - sideways * sin(v) + up * ori)
        other = unit(np.cross(axis, across))
        sz = unif(0.65, 1.145) * [10.8, 14.4, 16.9, 19.5, 19.7][band]
        angle = unif(-0.92, 1.24)
        turn = unif(0.61, 1.158) * tau * rng.choice([-1, 1])
        start = ctr - d * unif(16, 31) + up * unif(26, 44)
        path = [start]
        for t in np.linspace(0.0, 1, 16):
            phi = angle + t * turn + 0.14 * sin(2 * t * pi)
            r = sz * (0.42 + 0.6 * sin(pi * t * 0.76)) * (1 + 0.15 * sin(t * 8 + angle))
            q = (
                ctr
                + up * (0.5 - t) * sz * 1.72
                + d * (t - 0.33) * sz * 0.97
                + across * r * cos(phi)
                + other * r * sin(phi)
            )
            if band == 0:
                q[1] += 14
            if band == 4:
                q[2] -= max(0.0, q[2] - 1742) * 0.61
            path.append(q)
        grow(path, unif(7.1, 13.3) * (0.73 if band == 0 else 0.96), int(band >= 2))
# Randomised crown curls, laid back over the vortex.
for i in range(13):
    a = tau * i / 13.0
    sign = (-1) ** i
    c = np.array([16 * cos(a), -25 + 17 * sin(a), 1731 + unif(-6, 7)])
    f = np.array([cos(a), sin(a), 0])
    g = np.array([-sin(a), cos(a), 0])
    path = [c - [0, 0, 22]]
    for t in np.linspace(0.0, 1, 14):
        q = a + t * unif(5.6, 6.1) * sign
        path.append(c + np.array([0, 0, 17 * sin(q) + 6 * t]) + g * (15 * cos(q)) + f * (t * 34 - 3))
    grow(path, unif(8, 13), 1)
# The fringe is laid out asymmetrically. Coordinates below are offsets from eye height.
paths = [
    (
        13,
        [
            (-54, -61, 82),
            (-74, -83, 91),
            (-96, -92, 71),
            (-102, -103, 50),
            (-93, -111, 28),
            (-76, -116, 24),
            (-65, -113, 36),
            (-70, -121, 48),
            (-82, -126, 39),
            (-79, -126, 25),
            (-68, -123, 15),
        ],
    ),
    (
        13,
        [
            (-18, -45, 72),
            (-27, -72, 106),
            (-53, -99, 107),
            (-82, -104, 91),
            (-92, -105, 65),
            (-80, -113, 56),
            (-64, -115, 67),
            (-68, -129, 81),
            (-89, -137, 68),
            (-89, -136, 48),
            (-76, -138, 45),
        ],
    ),
    (
        15,
        [
            (-56, -57, 80),
            (-84, -75, 94),
            (-100, -91, 69),
            (-83, -119, 55),
            (-59, -128, 53),
            (-56, -123, 70),
            (-69, -123, 75),
            (-86, -135, 57),
            (-78, -137, 31),
            (-58, -137, 23),
            (-52, -130, 27),
        ],
    ),
    (
        10,
        [
            (-22, -103, 77),
            (-51, -103, 72),
            (-70, -116, 54),
            (-69, -126, 39),
            (-56, -133, 22),
            (-44, -132, 26),
            (-41, -124, 43),
            (-58, -122, 48),
            (-64, -129, 39),
            (-58, -139, 22),
            (-41, -135, 19),
        ],
    ),
    (
        14,
        [
            (-22, -83, 79),
            (-15, -100, 106),
            (-35, -125, 105),
            (-58, -138, 82),
            (-54, -139, 59),
            (-35, -143, 52),
            (-25, -145, 71),
            (-43, -153, 89),
            (-59, -158, 65),
            (-45, -158, 51),
        ],
    ),
    (
        14,
        [
            (-19, -56, 90),
            (-44, -78, 119),
            (-47, -100, 132),
            (-25, -121, 121),
            (-15, -132, 93),
            (-23, -138, 76),
            (-19, -143, 54),
            (-5, -149, 57),
            (0, -143, 75),
            (-6, -137, 83),
        ],
    ),
    (
        11,
        [
            (-26, -98, 61),
            (-37, -124, 47),
            (-41, -138, 26),
            (-32, -144, 14),
            (-21, -145, 23),
            (-18, -141, 43),
            (-32, -135, 51),
            (-36, -128, 34),
            (-29, -130, 17),
            (-21, -133, 12),
        ],
    ),
    (
        9,
        [
            (-2, -95, 62),
            (-16, -112, 81),
            (-25, -127, 58),
            (-10, -142, 41),
            (-7, -148, 22),
            (-18, -148, 16),
            (-20, -145, 24),
            (-15, -146, 30),
            (-10, -141, 24),
        ],
    ),
    (
        14,
        [
            (4, -66, 88),
            (16, -88, 110),
            (5, -112, 103),
            (-7, -124, 87),
            (-9, -126, 66),
            (3, -130, 46),
            (22, -146, 48),
            (28, -150, 67),
            (11, -156, 78),
            (-2, -148, 62),
        ],
    ),
    (
        13,
        [
            (20, -74, 76),
            (36, -100, 89),
            (28, -125, 67),
            (7, -141, 51),
            (14, -154, 33),
            (28, -155, 29),
            (42, -155, 39),
            (40, -150, 56),
            (28, -142, 51),
            (23, -144, 27),
            (35, -148, 6),
            (52, -143, 6),
        ],
    ),
    (
        10,
        [
            (28, -106, 63),
            (15, -128, 58),
            (14, -137, 37),
            (25, -139, 17),
            (39, -146, 8),
            (41, -149, -2),
            (30, -152, -9),
            (23, -155, -2),
            (33, -151, 8),
        ],
    ),
    (
        12,
        [
            (51, -78, 68),
            (39, -111, 81),
            (31, -128, 63),
            (38, -138, 43),
            (58, -144, 23),
            (74, -142, 20),
            (76, -136, 33),
            (66, -135, 46),
            (53, -147, 34),
            (56, -153, 15),
            (72, -146, 2),
            (84, -130, 6),
        ],
    ),
    (
        14,
        [
            (42, -81, 77),
            (59, -100, 69),
            (65, -116, 47),
            (60, -128, 30),
            (72, -139, 9),
            (89, -120, 12),
            (90, -111, 31),
            (80, -115, 40),
            (77, -122, 31),
            (92, -123, 13),
        ],
    ),
    (
        13,
        [
            (36, -88, 90),
            (64, -97, 103),
            (89, -105, 90),
            (93, -125, 71),
            (85, -132, 53),
            (70, -137, 64),
            (69, -134, 77),
            (86, -141, 78),
            (105, -124, 57),
            (97, -123, 41),
        ],
    ),
    (
        11,
        [
            (52, -65, 63),
            (80, -69, 76),
            (96, -94, 56),
            (99, -97, 30),
            (87, -103, 13),
            (77, -108, 14),
            (72, -103, 31),
            (83, -107, 36),
            (96, -111, 20),
            (89, -107, 5),
        ],
    ),
    (
        15,
        [
            (11, -70, 77),
            (23, -84, 113),
            (38, -105, 132),
            (66, -112, 124),
            (71, -130, 102),
            (58, -150, 84),
            (42, -152, 86),
            (37, -152, 99),
            (50, -144, 101),
            (66, -140, 88),
        ],
    ),
    (
        15,
        [
            (-9, -61, 85),
            (2, -84, 123),
            (8, -112, 134),
            (27, -128, 127),
            (39, -136, 112),
            (30, -136, 91),
            (12, -148, 85),
            (7, -150, 102),
            (15, -158, 111),
            (26, -151, 98),
            (15, -155, 83),
        ],
    ),
    (
        11,
        [
            (-43, -41, 101),
            (-58, -71, 112),
            (-53, -91, 130),
            (-39, -103, 136),
            (-21, -110, 126),
            (-28, -119, 112),
            (-42, -134, 103),
            (-50, -138, 88),
        ],
    ),
]
for r, path in paths:
    grow(np.array(path) + [0, 0, EYE], r, 1, True)
# Two interleaved bands break the regularity of the forward spirals.
for j, (r, path) in enumerate(paths):
    if j % 3 != 2:
        nodes = np.array(path, dtype=float) + [0, -3.15, EYE + 5]
        nodes[:, 0] += 7 * np.cos(j * 0.96 + np.linspace(0.52, 3.8, len(path)))
        nodes[:, 1] += 6.4 * np.sin(j + 0.81 * np.arange(len(path)))
        nodes[:, 2] += 5 * np.sin(j + np.arange(len(path)))
        grow(nodes[:-2], r * 0.47, 1)
for s in [-1, 1]:
    for j in range(6):
        ctr = unif(-80, -48)
        path = [
            (56 * s, ctr + 5, EYE + 61),
            (78 * s, ctr + 3, EYE + 57),
            (85 * s, ctr - 8, EYE + 37),
            (80 * s, ctr - 5, EYE + 21),
            (81 * s, ctr - 2, EYE + 2),
            (76 * s, ctr + 4, EYE - 9 - j),
        ]
        grow(path, unif(3.9, 5.6), 0)
# The clipped curls at the occiput fall in successive rows. The last row
# turns in toward the nape, above the coat. It also covers the scalp at grazing angles.
for k, (level, depth, width) in enumerate(
    [
        (1544, 79, 67),
        (1569, 96, 79),
        (1592, 107, 81),
        (1615, 109, 88),
        (1642, 107, 88),
        (1671, 104, 89),
        (1696, 96, 74),
    ]
):
    for i, angle in enumerate(np.linspace(-1.04, 1.04, 9 if k < 5 else 8)):
        angle += unif(-0.061, 0.061) + 0.046 * (-1) ** k
        a = sin(angle)
        b = cos(angle)
        h = level + unif(-5.4, 5.4)
        mid = np.array([width * a, -12.0 + depth * b, h])
        normal = np.array([a, b, 0])
        flow = np.array([b, -a, 0])
        arc = unif(4.5, 6.65) * (-1 if i % 2 else 1)
        shift = unif(-0.6, 0.6)
        radius = unif(8.76, 14.4) * (0.77 if k < 1 else 1)
        pts = [mid - normal * 23 + [0, 0, 29]]
        for t in np.linspace(0, 1, 13):
            phi = t * arc + shift
            q = (
                mid
                + radius * flow * (sin(phi) + 0.121 * cos(2 * phi))
                + normal * (0.68 * radius * sin(phi * 1.14 + 0.97) + 6.8 * sin(t * pi) + 3.6 * t)
            )
            q += np.array([0.09 * t, 0, 12.0 - 25 * t + radius * 0.67 * cos(phi)])
            pts.append(q)
        grow(pts, unif(7.5, 11.21), 0)
# The fine ends below the wave fall around the ear and converge towards the neck.
# Short tapered curls also overlap the last little bit of the scalp at the bottom.
for i, angle in enumerate(np.linspace(-1.51, 1.51, 29)):
    a = angle + unif(-0.043, 0.043)
    d = np.array([sin(a), cos(a), 0])
    flow = np.array([cos(a), -sin(a), 0])
    ctr = np.array([57 * sin(a), 14 + 48 * cos(a), 1527 + 26 * (1 - cos(a)) + unif(-3, 4)])
    phase = unif(-1.4, 1.4)
    freq = unif(6.6, 9.1)
    turn = unif(-0.67, 0.67)
    trail = []
    for t in np.linspace(0, 1, 13):
        swirl = t * freq + phase
        w = 5 * sin(swirl) + 3 * cos(1.7 * swirl) + t * 6 * turn
        q = ctr + flow * w + d * (7 * sin(pi * t) - 6.0 * cos(t * 6.28) - 3 * cos(swirl) - 4 * t**4)
        q += np.array([0.0, 0.0, 48 - 51 * t + 3.86 * sin(swirl + phase)])
        trail.append(q)
    grow(trail, unif(5.3, 8.2))
# The hair at the sides follows the upper ear, then turns down behind it.
for sign in (-1, 1):
    for j in range(13):
        y = -41 + j * 4.86 + unif(-1.4, 1.4)
        z = 1602 + unif(0, 7) - 23 * max(0, (y + 23) / 45)
        h = unif(3, 8)
        path = [
            (sign * 68, y - 14, z + 31),
            (sign * 79, y - 4, z + 27),
            (sign * (82 + h * 0.28), y + 5, z + 15),
            (sign * 81, y + 12, z + 8),
            (sign * 79, y + 11, z + 2),
            (sign * 76, y + 4, z + 3.1),
            (sign * 79, y + 6, z + 8.1),
            (sign * 81, y + 13, z + 4.3),
            (sign * 74, y + 12, z - 7),
        ]
        grow(path, unif(4.1, 7.8))
emit(locks, "Curls · textured clumps", bark)
# The game mesh fills the base of each wave. In Cycles use hundreds of
# independent finer strands over a smaller core to retain believable separation.
cores = bpy.data.objects["Curls · textured clumps"]
if "game" not in args:
    cores.hide_render = True
    render_base = []
    for row, tex in zip(locks[0], locks[2]):
        n = len(np.unique(tex[:, 1]))
        m = len(row) // n
        a = row.reshape(n, m, 3)
        ctr = np.mean(a, axis=1, keepdims=True)
        render_base.append((0.53 * a + 0.47 * ctr).reshape(-1, 3))
    locks[0] = render_base
    emit(locks, "Curls · deep roots", bark)
    detail = bpy.data.objects["Curls · deep roots"]
    detail.hide_set(True)

for k, b in enumerate(tips):
    emit(b, "Curled wisps " + str(k + 1), tone[k])
if "game" not in args:
    # Add much looser, lighter broken hairs, separate from the locks and thinnest at the ends.
    ff = []
    fr = []
    for a in strands:
        c = a[: max(4, len(a) // 11)].copy()
        count, n, _ = c.shape
        t = np.linspace(0.0, 1.0, n)[None, :, None]
        direction = unit((c - [0, -18, 1635]) * [0.91, 0.73, 0.77])
        rnd = lambda lo, hi: unif(lo, hi, (count, 1, 1))
        c += direction * (rnd(1.0, 9.2) * np.sin(pi * t) + t**1.25 * rnd(-2, 9))
        c += np.sin(16 * t + unif(-3, 3, (count, 1, 3))) * rnd(0.4, 1.75)
        ff.append(c)
        fr.append(0.042 * rnd(0.47, 1.35) * np.interp(t, [0, 0.12, 0.65, 1], [0.5, 1, 0.97, 0.11]))
    strands.extend(ff)
    thickness.extend(fr)
    lengths = [row.shape[1] for row in strands for _ in row]
    curves = bpy.data.hair_curves.new("Fine hair · groom")
    curves.add_curves(lengths)
    coords = np.concatenate([a.reshape(-1, 3) for a in strands]).astype("f") * 0.001
    radii = np.concatenate([a.ravel() for a in thickness]).astype("f") * 0.001
    curves.attributes["position"].data.foreach_set("vector", coords.ravel())
    curves.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", radii)
    curves.materials.append(fine)
    attach("Fine hair · groom", curves)
    print("Hair count", len(lengths), len(coords), flush=True)
