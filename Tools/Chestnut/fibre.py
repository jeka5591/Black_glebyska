"""Striated cortex and hair colour for larger game-mesh locks."""

from pigments import *

w, h = 1024, 896
y, x = np.mgrid[:h, :w].astype("f")


def line(s=1):
    t = gen.normal(size=max(3, round(w / s)))
    a = np.interp(
        (x + 1.07 * np.sin(7.0 * y / h + 6 * np.sin(x / w * 12)) + 0.59 * np.sin(16 * y / h + x * 0.03))
        % w,
        np.arange(len(t)) * w / len(t),
        t,
        period=w,
    )
    return a.astype("f")


a, b, c, u = line(1), line(2.6), line(10), texture(w, h, 1.0)
level = (11 * a + 9 * b + 6 * c + 1.7 * u + 4 * texture(w, h, 26)) * (0.87 + 0.13 * np.cos(5 * y / h))
color = np.array([85, 58, 39]) + level[:, :, None] * [1.0, 0.839, 0.698]
color *= np.interp(y / h, [0, 0.15, 0.46, 0.88, 1], [1.16, 1.08, 0.97, 0.78, 0.62])[:, :, None]
save("chestnut.jpg", color, 95)
normal("cuticle.jpg", 0.48 * a + 0.34 * b + 0.07 * u, 0.65)


# Opacity atlas for three curved hair ribbons per lock, in four variations.
# Draw the fibres directly into their UV strips with a soft edge for mipmaps.
def atlas():
    w, h = 256, 1024
    t = np.linspace(0, 1, h)[:, None]
    U = np.arange(w)[None, :]
    result = []
    for tile in range(4):
        den = np.zeros((h, w), "f")
        col = den.copy()
        un = gen.uniform
        for i in range(132):
            y = un(-1, 1) * un(0.18, 1.0) if i < 115 else un(-0.85, 0.85)
            a, b = un(0.0, 6.28, 2)
            u = (
                127.5
                + 99 * y
                + un(3, 13) * np.sin(t * un(3, 10) + a)
                + un(2.4, 8.7) * np.sin(t * un(5, 15) + b)
                + 1.85 * np.sin(t * 29 + a + b)
            )
            width = un(0.69, 2.88) * (1 - 0.32 * abs(y))
            strength = un(0.89, 1.48)
            d = np.clip((t - un(-0.28, 0.116)) * 7.5, 0, 1) * np.clip((un(0.72, 1.12) - t) * 7, 0, 1)
            tone = (
                un(38, 94)
                + (1 - t) * un(-20, -1)
                + un(5, 17) * np.sin(8 * t + a)
                + gen.normal(0, 2.2, (h, 1))
            )
            for j in range(-4, 5):
                q = np.clip(np.int32(u + 0.5) + j, 1, w - 2)
                region = (np.arange(h), q[:, 0])
                alpha = np.clip((width * d + 0.72 - abs(q - u)) * strength, 0, 1)
                col[region] = (1 - alpha[:, 0]) * col[region] + alpha[:, 0] * tone[:, 0]
                den[region] = np.maximum(den[region], alpha[:, 0])
        den *= np.minimum(1, np.minimum(t * 42, (1 - t) * 27))
        lum = np.maximum(34, col)
        rgb = lum[:, :, None] * [1, 0.713, 0.527] + np.stack([lum * 0, lum * 0.01, lum * 0.04], 2)
        result.append(np.concatenate([rgb, den[:, :, None] * 255], axis=2))
    Image.fromarray(np.uint8(np.clip(np.hstack(result), 0, 255))).save("data/strands.png")


atlas()
