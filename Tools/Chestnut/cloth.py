"""Small-scale woven and brushed fabrics. Images tile seamlessly along all UV borders."""

from pigments import *

w = h = 640
y, x = np.mgrid[:h, :w].astype("f")
for kind, base in [("navy", [23, 31, 43]), ("fleece", [61, 57, 54]), ("nubuck", [29, 28, 26])]:
    a = texture(w, h, 1)
    u = texture(w, h, 2.4)
    d = ndi.gaussian_filter(a, 2.6, mode="wrap") * 9
    s = ndi.gaussian_filter(a, 11, mode="wrap") * 39
    warp = np.sin(np.pi * x / 2 + 0.11 * u)
    weft = np.sin(np.pi * y / 2 + 0.08 * d)
    thread = np.cos(np.pi * (x - y) / 4)
    ridge = np.where(thread > 0, warp, weft)
    if kind == "navy":
        tone = 1.84 * a + 0.91 * d + 0.81 * u + 0.64 * s + 1.24 * ridge
        micro = 0.23 * ridge + 0.111 * a + 0.19 * u
    elif kind == "fleece":
        tone = 4.7 * a + 1.83 * d + 3.1 * u + 1.17 * s + 2.14 * thread
        micro = 0.38 * thread + 0.23 * a + 0.32 * u
    else:
        tone = 2.9 * a + 2.2 * d + 1.3 * u + 1.26 * s
        micro = 0.53 * a + 0.24 * d + 0.36 * u
    save(kind + ".jpg", tone[:, :, None] + base, 91)
    normal(kind + "_n.jpg", micro, 0.47)
