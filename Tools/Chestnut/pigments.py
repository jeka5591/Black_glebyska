"""Generate new, seam-padded albedo and tangent maps in the sculpt's own UV layout."""

import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

os.chdir(Path(__file__).parent)


def sat(x):
    return np.clip(x, 0.0, 1.0)


def g(x):
    return np.exp(-x * x)


def save(name, c, q=95):
    Image.fromarray(np.uint8(np.clip(c + 0.5, 0, 255))).save("data/" + name, quality=q, subsampling=0)


gen = np.random.default_rng(83251)


def texture(w, h, n):
    a = gen.standard_normal((max(2, round(h / n)), max(2, round(w / n))), dtype="f")
    return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))


def normal(name, z, amount):
    v, u = np.gradient(z)
    n = np.stack([-u * amount, v * amount, np.ones_like(u)], 2)
    save(name, 127.5 + 127.5 * n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 0.0001), 94)


def eye():
    h, w = 320, 672
    y, x = np.mgrid[0:h, 0:w].astype("f")
    x = (x + 0.5 - w / 2) * 45 / w
    y = (y + 0.5 - h / 2) * 21.43 / h
    a = np.arctan2(y, x)
    r = np.hypot(x, y)
    scl = np.array([185, 174, 157], "f") - sat(np.abs(x) / 13)[:, :, None] * [27, 44, 40]
    scl += texture(w, h, 3)[:, :, None] * 1.3
    for side in (-1, 1):
        for j in range(13):
            t = gen.uniform(-5, 5)
            v = (y - t) + np.sin(x * gen.uniform(0.8, 2) + t) * 0.21
            scl -= g(v / 0.039)[:, :, None] * sat((x * side - 6.1) * 0.35)[:, :, None] * [6, 19, 17]
    s = texture(w, h, 1.3)
    b = texture(w, h, 3)
    ray = a + 0.009 * np.sin(11 * a + r) + 0.018 * np.sin(4 * a + 2 * r)
    line = sum(
        np.sin(i * ray + gen.uniform(0, 6.3) + r * gen.uniform(-0.72, 0.72))
        for i in [31, 47, 63, 76, 88, 121, 136, 157, 164, 218, 237, 251]
    )
    l = 6 * line + 2 * s + 3 * b + 14 * np.cos(7 * a + 0.5 * r)
    colour = np.array([85, 78, 61]) + (l * sat((6 - r) * 1.1))[:, :, None]
    colour += g((r - 3.27 - 0.13 * np.sin(10 * a)) / 0.67)[:, :, None] * [27, 14, 1]
    colour += np.sin(a)[:, :, None] * [9, 11, 14]
    r += 0.017 * line
    colour += sat((r - 5.01) * 1.68)[:, :, None] * ([31, 32, 28] - colour)
    colour += sat((2.61 - r) * 7.1)[:, :, None] * ([12, 10, 9] - colour)
    # Slight shade cast by upper lid and eyelashes.
    shade = 1.0 - 0.39 * sat((3.72 - y) / 6.7) ** 1.17
    save("iris.png", (scl + sat((6.17 - r) * 4.6)[:, :, None] * (colour - scl)) * shade[:, :, None])


def skin():
    p = np.load("data/sculpt.npz")
    n = 1792
    P = p["uv"] * [n, -n] + [0, n]
    xyz = np.zeros((n, n, 3), "f")
    mask = np.zeros((n, n), bool)
    for f in p["faces"]:
        pts = P[f]
        lim = np.int32(pts.min(0)), np.int32(pts.max(0) + 1)
        yy, xx = np.mgrid[lim[0][1] : lim[1][1], lim[0][0] : lim[1][0]]
        bar = np.stack([xx + 0.5, yy + 0.5, xx * 0 + 1], 2) @ np.linalg.inv(
            np.column_stack([pts, np.ones(3)])
        )
        ok = bar.min(2) > -1.0e-6
        xyz[yy[ok], xx[ok]] = bar[ok] @ p["v"][f]
        mask[yy[ok], xx[ok]] = 1
    dist, ids = ndi.distance_transform_edt(~mask, return_indices=True)
    X, Y, Z = xyz[tuple(ids)].transpose(2, 0, 1)
    A = abs(X)
    u = texture(n, n, 1)
    v = texture(n, n, 2.1)
    grain = texture(n, n, 3.8)
    s = texture(n, n, 9)
    q = texture(n, n, 27)
    d = texture(n, n, 73)

    def rgb(a):
        return a[:, :, None]

    warm = np.array([204.0, 153.0, 127.0], "f")
    c = warm + rgb(3.44 * u + 2.35 * v + 2.07 * grain + 2.03 * s + 1.72 * q + 1.73 * d)
    c += rgb(0.47 * q + 0.48 * d + 0.49 * s) * [1.2, -2.8, -1.7]
    pores = sat((-0.93 * v - 0.58 * u + 0.08 * s - 1.11) * 1.5)
    pits = sat((-0.79 * grain + 0.52 * q - 0.45 * s - 0.39 * u - 2.59) * 1.25)
    rough = 0.9 + 0.57 * g((Y + 38) / 15) * g(X / 24)
    c -= rgb(rough * (pores * 8.6 + pits * 18.6)) * [1, 1.12, 0.97]

    def da(x, y, w, h, col):
        c[:] += rgb(g((X - x) / w) * g((Y - y) / h)) * col

    for a in [-1, 1]:
        da(a * 46, -26, 20, 19, [6, -10, -6])
        da(a * 50, -46, 15, 20, [1, -3, 1])
        da(a * 31, 2, 24, 13, [-29, -33, -28])
        da(a * 38, -9, 16, 6, [-14, -12, -6])
        da(a * 34, -10.9, 17, 3.2, [8, 5, 4])
        da(a * 12, -2, 7, 12, [-10, -14, -13])
        da(a * 12, -33, 9, 10, [5, -8, -5])
        da(a * 15.3, -42.5, 2, 3, [-17, -24, -16])
        da(a * 19.1, -40, 1.9, 4.55, [-24, -23, -20])
        da(a * 17.84, -36, 2, 4.1, [7, 6, 4])
        da(a * 25.8, -69, 2.91, 2.16, [-29, -33, -31])
        da(a * 4.2, -57, 2.1, 4.1, [6, 3, 1])
        da(a * 12.7, -44.3, 4, 2, [-38, -32, -27])
        da(a * 9.5, -43.1, 4, 1.7, [-53, -50, -44])
        da(a * 8.65, -44, 3.44, 1.1, [-32, -31, -25])
        da(a * 17, -47.2, 3, 2, [-9, -10, -5])
        da(a * 27.2, -60, 2.05, 4.5, [1, -2, -1])
        da(a * 26, -64.7, 3.8, 4.9, [-7, -9, -9])
        da(a * 24.8, -73, 4.1, 3.7, [5, 3, 2])
        da(a * 21, -49, 2.3, 5.9, [-10, -9, -6])
        da(a * 16, -29, 3.9, 8.1, [7, 4, 3])
        da(a * 41, -49, 23, 11, [-4, -3, -1])
        da(a * 34, 16, 19, 5, [-16, -18, -16])
    da(0, -37, 10, 11, [6, -7, -4])
    da(0, -48.3, 3.8, 2.4, [17, 10, 8])
    da(0, -53, 8, 2.7, [-13, -11, -7])
    da(0, -85.7, 14, 3.8, [-11, -12, -12])
    da(0, -105, 19, 8, [5, 3, 2])
    da(0, -66, 32, 9, [-3, -4, -1])
    t = A - 32
    crease = g((Y - 7.77 + 0.018 * t * t + 0.017 * t) / 0.86) * g(t / 13)
    c -= rgb(crease) * [37, 33, 27]
    c -= rgb(g((Y + 6.85 - 0.014 * t * t) / 0.82) * g(t / 12)) * [13, 14, 12]
    brow = g((Y - 14.9 - 3.05 * np.sin((A - 11) / 13.0) + 4.3 * sat((A - 28) / 25) ** 2) / 3.03) * g(
        ((A - 32) / 19.0) ** 2
    )
    c -= rgb(brow * (0.97 + 0.19 * s + 0.18 * u)) * [71, 57, 51]
    # Lip edges follow the same knots as the vermilion border in sculpt.py.
    top = np.interp(A, [0, 6.32, 13.34, 19.5, 23.18, 25.6], [-64.23, -62.91, -64.24, -66.48, -67.61, -69.1])
    low = np.interp(
        A, [0, 6.74, 13.55, 18.92, 22.67, 25.62], [-80.26, -80.11, -78.38, -75.91, -72.97, -69.1]
    )
    h = Y - X * 0.025 + v * 0.083 + s * 0.153
    lips = sat((26 - A) * 0.46) * sat((top + 1.13 - h) * 0.48) * sat((h - low + 1) * 0.52)
    lipline = -70 + 0.88 * (A / 25) ** 2 - 0.31 * g((A - 5.26) / 2.87)
    ridge = np.sin(5.2 * X + 0.32 * q + 0.068 * (Y + 69) * X + 1.6 * np.sin(0.8 * X + Y * 0.06))
    upper = sat((h - lipline + 0.35) * 1.33)
    c += rgb(lips) * ([2, -29, -17] - rgb(upper) * [21, 15, 11] + rgb(ridge * 6.5 + q * 2))
    c -= rgb(g((h - lipline) / 0.89) * sat(26 - A)) * [53, 46, 41]
    c += rgb(lips * g((h + 75) / 2.4) * g(X / 15)) * [5, 9, 7]
    # Specific moles on the cheek under the metal hinge, plus sparse fine pigmentation.
    for a, b, w, col in [
        (-55.3, -28.3, 0.99, [75, 61, 45]),
        (-58.5, -22.3, 0.69, [36, 35, 27]),
        (-52.3, -16.2, 0.56, [27, 30, 26]),
        (-33.7, -32, 0.48, [25, 29, 25]),
        (37, -60, 0.62, [21, 24, 20]),
        (-9.8, -27, 0.33, [43, 39, 36]),
        (21, -90, 0.75, [20, 24, 21]),
    ]:
        da(a, b, w, 1.16 * w, -np.array(col))
    freckles = sat((grain * 0.6 + q * 0.5 + 0.43 * v + 0.26 * d + 0.16 * s - 2.12) * 2.8)
    c -= rgb(freckles * g((Y + 29) / 20)) * [38, 40, 31]
    fade = sat(1.0 - dist / 42.0)
    fade *= sat((Z + 55) / 32) * sat((Y + 119) / 7 + 0.4)
    c = warm + rgb(fade) * (c - warm)
    save("complexion.jpg", c, 97)
    height = (
        0.165 * u
        + 0.25 * v
        + 0.095 * grain
        + 0.19 * s
        - rough * (0.41 * pores + 0.53 * pits)
        + 0.39 * ridge * lips
    )
    normal("skin_detail.jpg", height * fade, 0.264)
    gloss = 134 + 9 * d + 8.9 * s + 4.9 * u - 18 * g(X / 17) * g((Y + 26) / 20) - 20 * lips + 8 * pores
    save("skin_orm.jpg", np.stack([255 + u * 0, gloss, u * 0], axis=2), 90)


if __name__ == "__main__":
    eye()
    skin()
