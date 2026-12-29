"""Soft facial planes, lids, nose, pinnae and fitted neck. All measurements in mm."""

import random
from mathutils.bvhtree import BVHTree

rng = random.Random(43781)
p = np.load("data/sculpt.npz")
V = p["v"]
for ids in p["lids"]:
    for j, i0 in enumerate(ids):
        if 0 < j < 8:
            V[i0, 1] -= 0.86 * sin(pi * j / 8)
        elif j > 8:
            V[i0, 1] += 0.22 * sin(pi * (j - 8) / 8)
skin = mat("Skin / cheek and nose", "d19e89", 0.49, 0, 0, 0, 0.134, "data/complexion.jpg")
mapped(skin, "data/skin_detail.jpg", 0.87, "data/skin_orm.jpg")
skin2 = mat("Skin / neck and ears", "cb957a", 0.545, 0, 0, 1595, 0.19)
ear = mat("Pinna / inner warmth", "b66f60", 0.58, 0, 0, 1550, 0.17)
lid = mat("Lid / rose waterline", "ad6958", 0.43, 0, 0, 1580, 0.13)
fold = mat("Lid / upper fold", "995741", 0.56, 0, 0, 0, 0.09)
lash = mat("Lash / root", "43291c", 0.68)
mouth = mat("Lip / inner edge", "61272a", 0.639)
cornea = mat("Eye / patterned iris and sclera", "574531", 0.157, 0, 0, 0, 0, "data/iris.png")
cornea.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.38
sable = mat("Brow / dark umber", "432919", 0.56)
light = mat("Brow / auburn", "69422e", 0.605)
verts = [facepoint(*v) for v in V]
poly = p["faces"].tolist()
uvs = p["uv"].tolist()
edge = list(map(int, p["rim"]))
if any((edge[0], edge[1]) in list(zip(f, f[1:] + f[:1])) for f in poly):
    edge.reverse()
last = edge
# Continuously extend the cheeks towards the base of the ear, the cranium and the underside of the jaw.
for k in range(1, 21):
    t = k / 21 * pi * 0.5
    following = []
    for i in edge:
        x, y, z = verts[i]
        top = clamp((z - EYE + 3) / 67)
        chin = clamp((EYE - 63 - z) / 54)
        px = x * (cos(t) + (0.076 + 0.046 * top) * sin(2 * t))
        py = (1 - sin(t)) * y + sin(t) * 72 + 9 * sin(2 * t) * top - 36 * chin * sin(2 * t)
        pz = EYE - 1 + (z - EYE + 1) * cos(t) + (31 * top - 7.5 * (1 - top) + 4.8 * chin) * sin(2 * t)
        following.append(len(verts))
        verts.append(P((px, py, pz)))
        uvs.append((0.018, 0.011))
    for j in range(len(edge)):
        poly.append([last[j - 1], last[j], following[j], following[j - 1]])
    last = following
poly.append(last)
ob = mesh("Skin · continuous head", verts, poly, skin, 3, uvs)
face_end = len(p["faces"])
ob.data.materials.append(skin2)
for f in list(ob.data.polygons)[face_end:]:
    f.material_index = 1
neck = []
for z, y, r, d in [
    (1357, -1, 76, 69),
    (1420, -3, 64, 59),
    (1470, -8, 53, 49),
    (1507, -16, 48, 53),
    (1548, -21, 51, 59),
    (1573, -23, 54, 60),
]:
    neck.append(
        [
            ((r + 2 * ga((abs(cos(a)) - 0.66) / 0.16)) * cos(a), y + d * sin(a), z)
            for a in np.arange(60) * tau / 60
        ]
    )
grid("Neck · collar insert", neck, skin2, 2, True, True)
tree = BVHTree.FromPolygons(verts, poly)


def trace(x, z):
    hit = tree.ray_cast(P((x, -182, z)), P((0, 1, 0)))[0]
    return hit if hit else P((x, -91, z))


def fibres(paths, material, label):
    vv = []
    ff = []
    for path, r in paths:
        for j, point in enumerate(path):
            base = len(vv)
            rad = r * (1 - j / (len(path) - 0.92))
            vv.extend(
                [point + P((0, -rad, 0)), point + P((rad, rad, 0)), point + P((-rad, rad, 0.2 * rad))]
            )
            if j:
                for m in range(3):
                    ff.append([base + m - 3, base + (m + 1) % 3 - 3, base + (m + 1) % 3, base + m])
    mesh(label, vv, ff, material)


for i, ids in enumerate(p["lids"]):
    sign = (-1, 1)[i]
    upper = [verts[j] for j in ids[:9]]
    lower = [verts[j] for j in ids[[0, 15, 14, 13, 12, 11, 10, 9, 8]]]
    eye = []
    tex = []
    for w in np.linspace(-0.15, 1.15, 19):
        strip = []
        for t in np.linspace(0.001, 7.999, 61):
            v = cubic(lower, t).lerp(cubic(upper, t), float(w))
            v.y -= 0.91 * sin(pi * w) * sin(t * pi / 8) - 0.25
            strip.append(v)
            tex.append((0.5 + (v.x - sign * 31.21 + 1.31) / 42.9, 0.5 + (v.z - EYE - 0.76) / 20.38))
        eye.append(strip)
    grid("Eye · corneal arc", eye, cornea, 1, False, False, sign > 0, tex)
    for arc, r, m in [(upper, 0.497, lash), (lower, 0.25, lid)]:
        pts = smooth(arc, 5)
        tube(
            "Lid · margin",
            [v - P((0, 0.14, 0)) for v in pts],
            [r * (0.39 + 0.61 * sin(pi * k / 40)) for k in range(41)],
            m,
            False,
            8,
        )
    paths = []
    for upperlid, curve, num in [(True, upper, 84), (False, lower, 43)]:
        for j in range(num):
            u = 0.16 + 7.13 * j / num
            start = cubic(curve, u)
            L = rng.uniform(1.98, 4.55) * (0.67 + 0.33 * sin(pi * u / 7))
            dx = sign * rng.uniform(0.36, 1.94)
            dz = rng.uniform(0.1, 0.86)
            if not upperlid:
                L *= 0.61
                dz = -1.52
            paths.append(
                (
                    [
                        start,
                        start + P((dx * 0.4, -L * 0.61, -0.24 if upperlid else -0.75)),
                        start + P((dx, -L, dz)),
                    ],
                    0.079 if upperlid else 0.045,
                )
            )
    fibres(paths, lash, "Fine eyelashes")
    for j, mm in enumerate([sable, light]):
        paths = []
        for k in range(385 if not j else 148):
            q = rng.betavariate(1.4, 1.45)
            x = 11.2 + q * 42.7
            z = EYE + 12.98 + 3.33 * sin(pi * q) - 3.4 * q**2 + rng.gauss(0, 1.81) * (1.12 - 0.46 * q)
            a = trace(x * sign, z)
            b = trace((x + rng.uniform(2.3, 6.51)) * sign, z + 4.4 - 7.61 * q + rng.uniform(-1.83, 1.44))
            h = (a + b) * 0.5 - P((0, 1.4, -0.79))
            paths.append(([a + P((0, -0.17, 0)), h, b + P((0, -0.59, 0))], rng.uniform(0.074, 0.136)))
        fibres(paths, mm, "Brow · brushed arch")

    def E(x, y, z):
        return P((x * sign, y, EYE + z))

    # Unequal thickness around the concha, lobule and helix.
    shape = []
    for frac, rx in [
        (0.001, 61),
        (0.48, 61),
        (0.85, 65),
        (1.0, 70),
        (1.01, 74),
        (0.947, 78),
        (0.856, 79.8),
        (0.742, 74),
        (0.57, 74.9),
        (0.32, 73),
        (0.001, 72),
    ]:
        row = []
        for a in np.arange(48) * tau / 48:
            v = frac * cos(a)
            h = frac * sin(a)
            row.append(
                E(
                    rx + 1.4 * v + 2.42 * h - 3.63 * h * h,
                    -29 + v * (15.44 + 3.85 * h) + 4.31 * h,
                    -17.5 + 30.7 * h + 1.2 * v,
                )
            )
        shape.append(row)
    grid("Ear · pinna", shape, skin2, 2, True, True, sign < 0)
    ball("Concha", E(74, -33, -17), (1.44, 8.52, 14), ear, (0.2, 0, 0.18 * sign))
    tube(
        "Ear · antihelix",
        smooth([E(75, -34, -35), E(77, -25, -26), E(78, -23, -15), E(78, -30, 1)]),
        1.85,
        skin2,
        False,
        8,
        1,
    )
    tube("Ear · fossa", smooth([E(77, -24, -14), E(78, -21, -9), E(77, -20, -2)]), 1.29, skin2, False, 8, 1)
    ball("Tragus", E(74.6, -40, -20), (4, 5.8, 6.2), skin2)
    ball("Ear · canal", E(75.16, -35, -16), (1.27, 3.98, 5.12), fold)
a = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
b = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
pts = smooth([(verts[x] + verts[y]) / 2 - P((0, 1.47, 0)) for x, y in zip(a, b)], 5)
tube(
    "Mouth · resting line",
    pts,
    [0.12 + 0.34 * (sin(pi * j / 50) ** 0.65) for j in range(51)],
    mouth,
    False,
    9,
    1,
)
grid("Mouth · closure", [smooth([verts[x] for x in arc]) for arc in (a, b)], mouth, 1, False)
