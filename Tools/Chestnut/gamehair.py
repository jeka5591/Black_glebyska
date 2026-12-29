"""Generate textured cutouts for realtime hair from the posed curved locks.
This step runs only for glTF, after the Blender scene has been saved."""


def hair_cards(cores):
    meshdata = cores.data
    coords = np.empty(3 * len(meshdata.vertices), "f")
    meshdata.vertices.foreach_get("co", coords)
    coords = coords.reshape(-1, 3) * 1000
    source = coords.copy()
    vert = poly = 0
    xyz = []
    tex = []
    polys = []
    base = 0
    rng = np.random.default_rng(90752)
    # Each solid lock is a grid. Its last column is a UV seam.
    while vert < len(coords):
        width = meshdata.polygons[poly].vertices[3] - vert
        count = {10: 28, 13: 37, 16: 47}[width]
        ring = coords[vert : vert + width * count].reshape(count, width, 3)[:, :-1]
        centre = np.mean(ring, 1)
        # Reconstruct the local axes from the first harmonic of the swept cross-section.
        ph = tau * np.arange(width - 1) / (width - 1)
        osc = ring - centre[:, None]
        axis = np.sum(osc * np.cos(ph)[None, :, None], 1) * 2 / (width - 1)
        side = np.sum(osc * np.sin(ph)[None, :, None], 1) * 2 / (width - 1)
        # Keep a dense, smoothly shaded core underneath the cutouts.
        sub = source[vert : vert + width * count].reshape(count, width, 3)
        sub[:] = 0.697 * sub + 0.303 * centre[:, None]
        uvline = np.linspace(0, 1, count)
        phase = rng.uniform(0, tau) + 0.27 * np.sin(tau * uvline + rng.uniform(-2, 2))
        A = np.arange(count) * 2
        for line in range(3):
            phi = (phase + tau * line / 3.0)[:, None]
            right = side * np.cos(phi) - axis * np.sin(phi)
            normal = axis * np.cos(phi) + side * np.sin(phi)
            mid = centre + rng.uniform(0.76, 1.08) * normal
            span = right * rng.uniform(1.43, 1.95)
            xy = np.stack([mid - span, mid + span], 1)
            xy += (1 - abs(uvline * 2 - 1))[:, None, None] * rng.uniform(-1.26, 1.26, (1, 2, 3))
            xyz.append(xy.reshape(-1, 3))
            k = rng.integers(4)
            u = np.array([[k + 0.013, k + 0.987]]) / 4.0
            uv = np.zeros((count, 2, 2))
            uv[:, :, 0] = u if rng.random() < 0.5 else u[:, ::-1]
            uv[:, :, 1] = 1 - uvline[:, None]
            tex.append(uv.reshape(-1, 2))
            a = A[:-1] + base
            polys.append(np.stack([a, a + 1, a + 3, a + 2], 1))
            base += 2 * count
        vert += width * count
        poly += (width - 1) * (count - 1)
    assert poly == len(meshdata.polygons)
    meshdata.vertices.foreach_set("co", (source * 0.001).astype("f").ravel())
    meshdata.update()
    velvet = mat("Hair / veil", "433023", 0.72, 0, 0, tex="data/strands.png")
    nodes = velvet.node_tree.nodes
    surface = nodes["Principled BSDF"]
    surface.inputs["Specular IOR Level"].default_value = 0.117
    velvet.node_tree.links.new(nodes.active.outputs["Alpha"], surface.inputs["Alpha"])
    velvet.surface_render_method = "DITHERED"
    mesh(
        "Fringe · interleaved fibres", np.vstack(xyz), np.vstack(polys).tolist(), velvet, uv=np.vstack(tex)
    )
    print("Realtime hair ribbons", len(xyz))


active = bpy.data.collections["03 · Curls"]
hair_cards(bpy.data.objects["Curls · textured clumps"])
