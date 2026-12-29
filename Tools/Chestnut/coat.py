"""Channel-quilted jacket. Width, arm pitch, panel rake and collar are matched
to the standing views. Each stitch line follows the padded surface beneath it."""

import random

rng = random.Random(631)
nylon = mapped(
    mat("Puffer / navy microfibre", "171f2b", 0.583, 0.015, 0.054, tex="data/navy.jpg"),
    "data/navy_n.jpg",
    0.47,
)
nylon.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.229
ink = mat("Puffer / shadowed seam", "0a0f16", 0.642, 0, 0.086)
bond = mat("Puffer / edge binding", "151a22", 0.609, 0, 0.054, 1680)
stitch = mat("Puffer / matching thread", "252d38", 0.651)
black = mat("Zip / woven tape", "0d1117", 0.77, 0, 0.035, 1580)
teeth = mat("Zip / black nickel", "272c30", 0.388, 0.412)
slider = mat("Zip / pull tab", "1e2228", 0.393, 0.53, 0, 1270)
lining = mat("Collar / brushed lining", "11141b", 0.812, 0, 0.166, 1120)
printmat = mat("Chest / ivory transfer", "e9e9dc", 0.438, 0, 0.032, 1661)


def sg(a, p):
    return copysign(abs(a) ** p, a)


def wrap(t):
    return (t + pi) % tau - pi


def soft(a):
    return a * a * (3 - 2 * a)


def ease(a):
    return soft(clamp(a))


def planeuv(rows, r):
    xyz = np.asarray(rows)
    du = np.mean(np.linalg.norm(np.diff(xyz, axis=1), axis=2), axis=0)
    dv = np.mean(np.linalg.norm(np.diff(xyz, axis=0), axis=2), axis=1)
    return np.stack(np.meshgrid(np.r_[0, np.cumsum(du)] / r, np.r_[0, np.cumsum(dv)] / r), 2)


def fabric(name, rows, sub=1, caps=True, rev=False, r=197):
    return grid(name, rows, nylon, sub, True, caps, rev, planeuv(rows, r))


def cuts(values, step):
    z = []
    for a, b in zip(values, values[1:]):
        z.extend([a, a + 1.89, a + 4.4])
        z.extend(np.linspace(a + 8, b - 8, max(3, round((b - a - 16) / step))))
        z.extend([b - 4.4, b - 1.89])
    z.append(values[-1])
    return z


def piping(name, fn, n, w, m):
    tube(name, [fn(t) for t in np.arange(n) * tau / n], w, m, True, 6)


# Elliptical sections and the actual chevron rise are independent so the seam
# keeps its profile as it follows the turn onto the back of the jacket.
body = [
    (743, 176, 129, 15),
    (751, 181, 137, 15),
    (798, 184, 139, 14),
    (876, 186, 136, 9),
    (953, 177, 128, 6),
    (1021, 172, 129, 7),
    (1092, 179, 135, 6),
    (1179, 185, 142, 1),
    (1248, 189, 145, 1),
    (1307, 198, 138, 1),
    (1344, 191, 131, 2),
    (1363, 181, 124, 3),
    (1395, 156, 108, 1),
    (1416, 130, 90, -1),
    (1434, 103, 84, -4),
    (1447, 72, 61, -5),
]
seams = [751, 792, 850, 924, 1006, 1092, 1176, 1259, 1342, 1443]


def trunk(z, t, extra=0):
    rx, ry, cy = lookup(body, z)
    c, s = cos(t), sin(t)
    ax = abs(s)
    front = clamp(2 * c)
    back = clamp(-2 * c)
    cut = wrap(t)
    waist = ga((z - 819) / 120)
    flank = ga((ax - 0.84) / 0.18)
    slope = ease((z - 751) / 151) * ease((1444 - z) / 184)
    # Front centre is the low point. Slightly broader baffles at the shoulder blades.
    rise = (46 + 3 * front + 5 * back) * slope * (sqrt(s * s + 0.004) - 0.066)
    pz = z + rise + 3.4 * sin(4 * t + z * 0.017) + 2.12 * sin(7 * t - 0.029 * z) + 2.6 * s - 2.7 * c
    pz += 1.38 * sin(13 * t + z * 0.054) * waist
    pz += 4.4 * ga((z - 1343) / 92) * back
    pz -= 4 * ease((z - 1356) / 54) * ax
    pz += 7.8 * ease((z - 1301) / 108) * ax
    w = min(seams, key=lambda v: abs(z - v))
    d = z - w
    edge = ga(d / 8.5)
    radius = (
        (8.7 + 1.72 * cos(4 * t + z * 0.028))
        + 2.91 * back
        + 1.95 * cos(z * 0.053 + 3 * t)
        + 1.62 * sin(6 * t + z * 0.009)
    )
    r = radius - (9.8 + 2.6 * back) * ga(d / 22) - 4.21 * ga(d / 7.9) - 2.21 * ga(d / 2.1)
    r *= ease((z - 741) / 24) * ease((1448 - z) / 77) * (1.0 - 0.41 * ease((z - 1324) / 52) * ax**2)
    r += 1.14 * sin(11 * t + sin(z / 16) + 0.036 * z) + 0.92 * sin(
        19 * t - 0.013 * z + 0.71 * cos(z * 0.047 + t)
    )
    r += edge * (1.15 * sin(32 * t + z * 0.071) + 0.64 * cos(53 * t - z * 0.011))
    r += ga((z - 789) / 42) * (2.66 * sin(22 * t + cos(0.12 * z)) + 1.19 * cos(39 * t - z * 0.017))
    for s0 in [-1, 1]:
        rel = t * s0
        rel = wrap(rel)
        # Pinch, fold, secondary ridge by the side seam and pockets.
        r -= 3.9 * ga((rel - pi / 2) / 0.029)
        r -= 3.2 * ga((rel - 0.87 - 0.055 * cos(z * 0.031)) / 0.112) * ga((z - 922) / 104)
        r += 5.2 * ga((rel - 0.716 - 0.12 * sin(z * 0.024)) / 0.095) * ga((z - 892) / 74)
        r -= 5.9 * ga((z - 1067 - 41 * sin(2 * rel) - 16 * s0) / 6.7) * ga((rel - 1.42) / 0.55)
        r += 3.2 * ga((z - 1056 - 39 * sin(2 * rel) - 16 * s0) / 8.1) * ga((rel - 1.38) / 0.51)
        for k in (0, 1, 2):
            line = 0.57 + 0.247 * k + 0.0018 * (z - 1321) + 0.016 * sin(0.039 * z + 2 * k + s0)
            r -= (6.3 - 1.49 * k) * ga((rel - line) / 0.042) * ga((z - 1347 + 12 * k) / 66)
            r += 2.74 * ga((rel - line + 0.055) / 0.052) * ga((z - 1347 + 12 * k) / 72)
        r -= (3 + 2 * back) * ga((rel - 2.82 - 0.14 * cos(z * 0.021 + s0)) / 0.071) * ga((z - 876) / 117)
    r += 0.69 * flank * (1.21 * sin(z * 0.119 + t * 4) + 0.94 * cos(z * 0.092 - t * 3))
    placket = ga(cut / 0.094)
    r = (1 - 0.74 * placket) * r - 5.22 * placket
    r += extra
    y = cy - (ry + r) * sg(c, 0.88)
    x = (rx + r) * sg(s, 0.923) + 2.7 * sin(0.018 * z) + 0.006 * (z - 1030)
    y -= 4.6 * ga(cut / 0.25) * ga((z - 1158) / 123)
    return P((x, y, pz))


sects = sorted(set([743, 746, 749] + cuts(seams, 6.65) + [1447]))
angs = np.arange(128) * tau / 128
fabric("Insulation · chevron baffles", [[trunk(z, t) for t in angs] for z in sects])
for z in seams[1:-1]:
    piping("Quilt · sunken stitching", lambda t: trunk(z, t, 1.4), 123, 0.457, ink)
for side in [-1, 1]:
    tube("Side seam", [trunk(z, side * pi * 0.5, 1.68) for z in sects], 0.855, bond, False, 6)
# Narrow turned binding, open cuff for the wrist, fine gathers.
belt = []
for z, e in [(744, 0), (741, 1), (741.2, 3.8), (744.4, 5.2), (751.4, 4.81), (755.5, 2.8), (756.6, 0.32)]:
    belt.append([trunk(z, t, e) for t in angs])
grid("Hem · folded elastic", belt, bond, 1, True, False)
piping("Hem stitch", lambda t: trunk(746, t, 5.38), 122, 0.52, stitch)


# Raised stand collar. Slight overlap at the nape is intentional.
def neck(a, f, extra=0):
    c, s = cos(a), sin(a)
    edge = ga(wrap(a) / 0.24)
    upper = 1503 - 12 * c - 7.5 * edge + 2 * sin(3 * a + 0.26) + 2.9 * s
    lower = 1386 - 6 * c + 6 * sin(3 * a)
    z = lower + (upper - lower) * f
    r = (
        -34 * (1 - f) ** 3.21 * (0.43 + 0.64 * max(0, c))
        + 6.5 * sin(3.13 * f)
        + 2.39 * cos(7 * a - 2.14 * f)
        + 1.61 * sin(10 * a + 9 * f)
        - 8.7 * f
    )
    r -= 5.9 * ga((f - 0.52 + 0.088 * sin(3 * a) - 0.04 * c) / 0.09) * (1 - edge)
    r -= 3.1 * ga((f - 0.74 + 0.056 * cos(a * 6)) / 0.039) * (1 - edge)
    return P(
        (
            (96 + 13 * (1 - f) + r + extra) * sg(s, 0.92) + 2.66 * sin(z * 0.018) + 0.006 * (z - 1030),
            -11 - (96 + 13 * (1 - f) + r + extra) * sg(c, 0.91) - 10.85 * edge,
            z,
        )
    )


cs = np.arange(96) * tau / 96
collar = [[neck(a, f) for a in cs] for f in np.linspace(0, 1, 24)]
for f, e in [(0.999, -1.23), (0.996, -3.3), (0.987, -6.8), (0.943, -11.2)]:
    collar.append([neck(a, f, e) for a in cs])
fabric("High collar · turned outside", collar, 1, False)
rows = []
for f, e in [
    (0.951, -10.9),
    (0.961, -16),
    (0.947, -19.6),
    (0.88, -23.0),
    (0.63, -26),
    (0.18, -26),
    (0.07, -30),
]:
    rows.append([neck(a, f, e) for a in cs])
grid("High collar · inside fleece", rows, lining, 1, True, False)
piping("Collar stitch", lambda a: neck(a, 0.965, 1.6), 96, 0.47, stitch)
# Sleeve caps are pulled over the shoulders, with much denser small folds under the elbow.
armprofile = [
    (755, 236, -49, 48, 53),
    (764, 236, -47, 53, 56),
    (811, 237, -40, 57, 65),
    (939, 242, -19, 56, 71),
    (1016, 235, 5, 55, 67),
    (1062, 232, 16, 58, 66),
    (1131, 224, 12, 56, 67),
    (1232, 217, 5, 59, 75),
    (1303, 204, 2, 63, 79),
    (1341, 193, 2, 59, 75),
    (1368, 183, 1, 49, 61),
    (1383, 161, 0, 32, 39),
    (1394, 143, 0, 3, 9),
]
cuffs = [762, 833, 890, 953, 1018, 1077, 1147, 1223, 1304, 1394]


def sleeve(side, z, t, ex=0):
    cx, cy, r, d = lookup(armprofile, z)
    cx += (8.2 if side > 0 else 4.2) * ease((1057 - z) / 301)
    c, s = cos(t), sin(t)
    inside = clamp(-s)
    elbow = ga((z - 985) / 92)
    cuff = ga((z - 788) / 94)
    seam = min(cuffs, key=lambda u: abs(z - u))
    u = z - seam
    pz = z + 1.9 * sin(4 * t + side * z * 0.021) + 1.55 * sin(t * 3 - z * 0.017) + c * 3
    pz += s * ease((z - 860) / 240) * 11.8 + 0.066 * side * c * (z - 866) * elbow
    pz -= s * 17 * ease((z - 1285) / 95)
    pz += c * side * 1.9 + 5.88 * ga((z - 823) / 92) * sin(2.6 * t + side * 2.7)
    value = 9.37 - (1 - 0.4 * clamp((955 - z) / 151)) * (
        8.1 * ga(u / 21) + 4.16 * ga(u / 6.19) + 1.62 * ga(u / 2.1)
    )
    value *= ease((1394 - z) / 51) * ease((z - 748) / 32)
    value += 1.51 * cos(5 * t - 0.019 * z + side) + 1.31 * sin(3 * t + 0.029 * z)
    value += 0.84 * sin(13 * t + 1.17 * cos(z * 0.062))
    value += cuff * (2.15 * sin(15 * t + z * 0.064) + 2.35 * sin(21 * t + 0.061 * z))
    value += ga((z - 768) / 26) * 1.17 * sin(34 * t - 0.095 * z)
    value += 1.5 * ga(u / 13) * sin(21 * t + side * 0.043 * z)
    value -= 3.9 * ga((wrap(t + pi * 0.43)) / 0.091)
    for k in range(6):
        p = 846 + 44 * k + side * 7 * cos(k * 8.6)
        dist = (
            z
            - p
            + 11.8 * sin(2 * t - k * 0.64 + 0.3 * side)
            + 21.5 * sin(t + k * 0.8)
            + 6.7 * cos(4 * t + 0.21 * k)
        )
        strength = (0.26 + 0.9 * ga(wrap(t + 0.5 * cos(k)) / 1.52)) * (0.31 + 0.8 * ga((p - 1005) / 95))
        value += strength * (
            -8.1 * ga(dist / 5.45) + 5.48 * ga((dist + 11) / 10) + 2.1 * ga((dist - 8) / 5)
        )
    for a in [-0.73, -0.28, 0.6, 1.19, 2.38]:
        f = wrap(t - a - 0.013 * (z - 1321) + 0.031 * sin(z * 0.06))
        value -= 4.36 * ga(f / 0.132) * ga((z - 1335) / 40)
    # The opening is biased to follow the palm on each side.
    stretch = ga((z - 751) / 39)
    if side < 0:
        value += stretch * (11.7 * ga(wrap(t + 0.876) / 0.58) + 3.6)
    else:
        value += stretch * (6.61 * ga(wrap(t - 1.936) / 0.71) + 2.46 + 3.1 * ga(wrap(t + 1.23) / 0.51))
    value += ex
    return P((side * (cx + (r + value) * s), cy - (d + value) * c, pz))


for side in [-1, 1]:
    arm = cuts(cuffs, 6.1)
    aa = np.arange(68) * tau / 68
    # The last ring is hidden at the shoulder. The wrist end must stay open.
    fabric("Sleeve · curved quilting", [[sleeve(side, z, t) for t in aa] for z in arm], 1, False, side < 0)
    for z in cuffs[1:-1]:
        piping("Sleeve · stitching", lambda t: sleeve(side, z, t, 1.48), 68, 0.466, ink)
    tube("Sleeve · inseam", [sleeve(side, z, -pi * 0.43, 1.51) for z in arm], 0.83, bond, False, 6)
    edge = [
        [sleeve(side, z, t, e) for t in aa]
        for z, e in [(751, -5), (751, 2), (754, 4.1), (764, 3.8), (769, 1.8), (769, 0)]
    ]
    grid("Cuff binding", edge, bond, 1, True, False, side < 0)
    inner = [
        [sleeve(side, z, t, e) for t in aa]
        for z, e in [
            (824, -13),
            (795, -9),
            (772, -5.7),
            (760, -4.5),
            (751, -4.1),
            (748, -2.8),
            (748, -0.1),
            (750, 1.3),
            (754, 1.9),
            (757, 2.1),
        ]
    ]
    grid("Cuff · stretch lining", inner, lining, 1, True, False, side < 0)
# Walking zipper tapes, with the cap edges eased over the top of the zipper.
stations = []
for v in np.arange(742, 1450, 1.82):
    x, y, z = trunk(float(v), 0, 1.57)
    stations.append((z, x, y))
cc = []
for f in np.linspace(0, 1, 34):
    x, y, z = neck(0, f, 2.7)
    cc.append((z, x, y))


def middle(h):
    x, y = lookup(stations, h)
    if h > 1370:
        xx, yy = lookup(cc, h)
        a = ease((h - 1370) / 31)
        x = (1 - a) * x + a * xx
        if h < 1446:
            y = min(y - (1 - ga((h - 1370) / 8)) * 1.01, yy)
        else:
            y = yy
    return P((x, y - 0.52, h))


ziprows = sorted(set(list(map(float, np.arange(740, 1483, 2.6))) + [1483]))


def tape(h, w=0, dy=0):
    return middle(h) + P((w, dy, 0))


for s in [-1, 1]:
    bind = []
    for z in ziprows:
        off = 0.51 * cos(z * 0.111) + 0.25 * sin(z * 0.21)
        bind.append(
            [
                tape(z, s * (k + off), y)
                for k, y in [
                    (1.8, -0.4),
                    (3.8, -1.98),
                    (6.1, -2.36),
                    (9.42, -0.57),
                    (13.28, 7.3),
                    (16.31, 16.3),
                ]
            ]
        )
    grid("Placket · rolled lip", bind, bond, 1, False, False, s < 0)
    tube(
        "Placket · fine cording",
        [tape(z, (6.4 + 0.24 * sin(0.067 * z)) * s, -2.41) for z in ziprows],
        0.41,
        stitch,
        False,
        5,
    )
grid("Zip · centre tape", [[tape(z, -6.8, -0.46), tape(z, 6.8, -0.46)] for z in ziprows], black, 0, False)
zipteeth = []
for k, z in enumerate(np.arange(741, 1481, 1.98)):
    s = (-1) ** k
    zipteeth.extend(
        [tape(z, -s * 2.39, -1.01), tape(z + 0.41, s * 0.12, -1.14), tape(z + 0.96, s * 2.32, -1)]
    )
tube("Zip · coil", zipteeth, 0.793, teeth, False, 5)


def clasp(label, pos, tilt, size=1):
    rot = Matrix.Rotation(tilt, 3, "Y")

    def locate(x, y, z):
        return pos + rot @ P((x * size, y * size, z * size))

    ball(
        label + " · carriage",
        locate(0, -2.5, 0),
        (6.11 * size, 2.86 * size, 8.35 * size),
        slider,
        (0, tilt, 0),
    )
    tube(
        label + " · hasp",
        [locate(0, y, z) for y, z in [(-2, 4.2), (-5, 5.1), (-7, 1), (-7, -3.1), (-2.2, -4.65)]],
        1.91 * size,
        teeth,
        False,
        8,
        1,
    )
    verts = []
    for u, z in [
        (-4, -2),
        (-5, -23),
        (5, -23),
        (4, -2),
        (-2.29, -4),
        (-2.72, -10),
        (2.72, -10),
        (2.29, -4),
    ]:
        verts.append(locate(u, -7.7 + 0.094 * z, z))
    o = mesh(
        label + " · pull tab", verts, [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)], slider
    )
    sol = o.modifiers.new("Metal gauge", "SOLIDIFY")
    sol.thickness = 0.00143 * size
    b = o.modifiers.new("Rolled rim", "BEVEL")
    b.width = 0.00062 * size
    b.segments = 2
    for z in [-17, -19.11]:
        tube(
            "Grip ridge",
            [locate(x, -8.07 + 0.094 * z, z) for x in [-3.34, 3.34]],
            0.49 * size,
            teeth,
            False,
            6,
        )


clasp("Main zipper", middle(1472), 0.128)
# Slant pockets. A dark centre, narrow lapped edges and a stopper at each end.
for side in [-1, 1]:

    def pocket(f, dx=0, dy=0):
        a = 0.964 - 0.205 * f - 0.025 * sin(pi * f) + 0.008 * side
        return trunk(822 + 156 * f, side * (a + dx * 0.00637), dy + 4.5)

    fp = np.linspace(0, 1, 55)
    for name, profile, ma in [
        ("Opening", [(-9, -7), (-4, -1.3), (0, -0.52), (4, -1.3), (9, -7)], black),
        ("Inner lip", [(-14, -9.6), (-11, -0.22), (-4, 1.29), (-1, 0.11), (-1, -1.2)], bond),
        ("Outer lip", [(1, -1.2), (1, 0.11), (4, 1.49), (11, -0.22), (15, -9.6)], bond),
    ]:
        grid(
            "Pocket · " + name,
            [[pocket(f, x, y) for x, y in profile] for f in fp],
            ma,
            1,
            False,
            False,
            side < 0,
        )
    for x in [-5.4, 6.4]:
        tube("Pocket · overlock", [pocket(f, x, 1.3) for f in fp], 0.45, stitch, False, 5)
    clasp("Pocket", pocket(0.975, 0, 1.39), -0.16 * side, 0.698)
    tube("Pocket · stop", [pocket(0, x, 1) for x in [-6, -1, 6]], 1, ink, False, 7)


# Ivory chest mark reconstructed along the curved quilt surface.
def brand(x, z, offset=0.81):
    angle = asin(((x + 2.35) / 202) ** (1 / 0.923))
    return trunk(1224 + z - 0.201 * (x - 90.0), angle, offset)


xs = [
    (62.6, 3.2, 1.23),
    (63.3, 6.43, -1.56),
    (64.9, 9.97, -3.76),
    (68, 13.4, -5.22),
    (69.63, 14.58, -5.56),
    (70.03, 7.2, -5.41),
    (72.3, 4.38, -5.11),
    (76.85, 3.14, -4.1),
    (84, 4.41, -1.97),
    (114, 11.31, 8.81),
    (121.5, 13.01, 12.76),
]
ribbon = []
for left, right in zip(xs, xs[1:]):
    for t in np.arange(5) / 5:
        x, h, l = np.array(left) * (1 - t) + np.array(right) * t
        ribbon.append([brand(x, v) for v in np.linspace(l, h, 6)])
ribbon.append([brand(xs[-1][0], v) for v in np.linspace(xs[-1][2], xs[-1][1], 6)])
grid("Puffer · chest transfer", ribbon, printmat, 1, False, False, True)
