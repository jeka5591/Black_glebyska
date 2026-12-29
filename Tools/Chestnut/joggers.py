"""Heathered sweatpants with knee folds, inseams and gathered ankles."""

grey = mapped(
    mat("Trousers / graphite marl", "3d3936", 0.741, 0, 0.116, tex="data/fleece.jpg"),
    "data/fleece_n.jpg",
    0.4,
)
ribbing = mat("Trousers / ankle elastic", "35322f", 0.756, 0, 0.105, 1320)
sewing = mat("Trousers / seam", "312e2c", 0.715, 0, 0.086)


def mod(a):
    return (a + pi) % tau - pi


def softsign(x):
    return copysign(abs(x) ** 0.927, x)


for s in [-1, 1]:
    x0 = 92.5 - 1.6 * s
    y0 = -3.6 + 11 * s
    profile = [
        (175, x0, y0, 55, 61),
        (186, x0, y0, 56, 62),
        (199, x0, y0 - 4, 61, 68),
        (211, x0 + 1, y0 - 3, 67, 75),
        (222, x0 + 1, y0 - 1, 67, 75),
        (246, x0 + 1, y0, 64, 69),
        (266, x0 + 3, y0 + 2, 71, 76),
        (298, x0 + 5, y0 + 6, 67, 76),
        (333, x0 + 4, y0 + 9, 61, 72),
        (387, x0 + 3, y0 + 11, 63, 76),
        (453, x0 + 3, y0 + 6, 63, 78),
        (505, x0 + 2, y0 - 11, 60, 74),
        (536, x0 + 1, y0 - 16, 64, 79),
        (603, 93, 0, 70, 88),
        (689, 89, 13, 76, 99),
        (773, 84, 20, 83, 106),
        (852, 80, 21, 89, 108),
    ]
    # Fold center, height, bias, reach, width, depth.
    folds = [
        (-0.64, 222 + 4 * s, -23, 1.3, 6.1, 9.3),
        (0.46, 244 + 11 * s, 26 * s, 1.1, 8.5, 8.1),
        (0.88, 267 - 10 * s, -29, 0.86, 8.78, 6),
        (-1.04, 275 + 14 * s, 36, 1.3, 12.2, 6),
        (1.87, 297 + 13 * s, -22 * s, 0.96, 12.71, 6),
        (2.14, 238, -17 * s, 1.14, 10.6, 8),
        (-2.51, 236 + 6 * s, 29, 1.03, 8.35, 7.27),
        (-0.09, 332 - 12 * s, 32, 0.97, 14.06, 5.4),
        (0.7, 475 + 11 * s, -48, 1.19, 7.35, 4.87),
        (-1.19, 512 + 8 * s, 43, 1.24, 11.06, 4.64),
        (-2.618, 534 + 14 * s, 23.41, 0.88, 9.2, 7.32),
        (2.79, 500 + 17 * s, -21.6, 1.4, 11.43, 6.1),
        (2.63, 466 - 4 * s, 29, 1.3, 12.66, 5.34),
        (0.12, 563 + 4 * s, 18, 1.05, 16, 3.8),
    ]

    def section(z, t, offset=0):
        centre, cy, a, d = lookup(profile, z)
        cuff = clamp((338 - z) / 140)
        shift = sin(0.022 * z + 0.7 * s) * 0.061
        w = t + shift
        r = (
            1.28 * sin(3 * w + z * 0.016)
            + 2.31 * sin(5 * w + z * 0.014 + 0.7 * s)
            + 0.91 * sin(9 * w - z * 0.01)
        )
        r += 2.21 * ga(mod(t - 0.09 + 0.12 * sin(z * 0.016)) / 0.23)
        r -= 3.17 * ga(mod(t + 0.49 - 0.12 * cos(z * 0.014)) / 0.162) * ga((z - 381) / 212)
        r -= 2.2 * ga(mod(t - 1.57) / 0.085) + 2.2 * ga(mod(t + 1.57) / 0.098)
        for angle, h, m, width, scale, amt in folds:
            dist = mod(t - angle)
            dz = (z - h - m * dist + 6.85 * dist * dist) / scale
            if -4 < dz < 5:
                r += amt * ga(dist / width) * (-ga(dz) + 0.76 * ga((dz - 1.43) * 0.806))
        r += cuff * (1.9 * sin(13 * t + 0.019 * z) + 1.2 * sin(22 * t - 0.027 * z))
        r += offset
        X = (a + r) * softsign(sin(w))
        Y = -(d + r) * softsign(cos(w))
        twist = (0.078 - 0.025 * s) + (0.143 - 0.067 * s) * cuff
        height = z + cuff * (
            9.98 * ga(mod(t) / 1.14) - 4.5 * sin(3 * t + 0.57 * s) + 3 * sin(6 * t + s) + s * 3.1
        )
        return P(
            (
                s * (centre + X * cos(twist) - Y * sin(twist)) + 1.1 * sin(0.019 * z),
                cy + X * sin(twist) + Y * cos(twist),
                height,
            )
        )

    angles = np.arange(64) * tau / 64
    post = (
        [176, 179, 187, 190, 195, 198]
        + list(np.arange(201, 303, 3.65))
        + list(np.arange(304, 432, 8))
        + list(np.arange(432, 575, 5.7))
        + list(np.arange(575, 851, 9))
    )
    strips = [[section(z, t) for t in angles] for z in post]
    uv = np.stack(np.meshgrid(np.arange(64) / 64 * 2.7, np.asarray(post) / 180), 2)
    grid("Joggers · fleece drape", strips, grey, 1, True, True, s < 0, uv)
    cuff = [
        [section(z, t, o) for t in angles]
        for z, o in [(183, -6), (174, -4), (173, 1), (176, 3.8), (193, 4.6), (201, 2.4), (201, -2)]
    ]
    grid("Ankle · knitted elastic", cuff, ribbing, 1, True, False, s < 0)
    for t in (pi / 2, -pi / 2):
        tube("Joggers · overlock", [section(z, t, 0.68) for z in post], 0.738, sewing, False, 6)
    for z in (178, 193):
        tube("Ankle · stitch", [section(z, t, 4.5) for t in angles], 0.54, sewing, True, 5)
