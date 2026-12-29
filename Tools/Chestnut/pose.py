# Soft forward tilt at the upper neck, slight shift in weight above the pelvis.
for c in list(sc.collection.children):
    for ob in c.objects:
        if ob.type not in ("MESH", "CURVES"):
            continue
        if ob.type == "MESH":
            points = ob.data.vertices
            field = "co"
        else:
            points = ob.data.attributes["position"].data
            field = "vector"
        a = np.zeros(len(points) * 3, dtype="f")
        points.foreach_get(field, a)
        xyz = a.reshape(-1, 3)
        x, y, z = xyz.T
        t = np.clip((z - 0.108) / 0.891, 0, 1)
        t = t * t * (3 - 2 * t)
        x -= 0.005 * t
        z += x * 0.013 * t
        if int(c.name[:2]) <= 3:
            u = np.clip((z - 1.433) / 0.072, 0, 1)
            R = np.array(mathutils.Euler((0.112, 0.027, -0.036)).to_matrix())
            pt = xyz - [-0.005, -0.018, 1.52]
            xyz += (pt @ R.T - pt) * u[:, None]
            y -= 0.023 * u
            z -= 0.010 * u
        if c.name.startswith("04"):
            # Set the entire shoulder above the sleeve cap. Keep the collar fitted under the jaw.
            weight = np.clip((z - 1.355) / 0.157, 0.0, 1.0)
            z += 0.018 - 0.026 * weight
            x *= 0.981
        if c.name.startswith("06"):
            # Ease the concealed back and sides of the waistband under the lower baffles.
            waist = np.clip((z - 0.709) / 0.056, 0.0, 1.0)
            waist = waist * waist * (3 - 2 * waist)
            rear = np.clip((y + 0.009) / 0.078, 0.0, 1.0)
            x *= 1.0 - 0.094 * waist * np.clip((np.abs(x) - 0.064) / 0.07, 0.0, 1.0)
            y -= 0.0142 * waist * rear
        if c.name.startswith("07"):
            z += 0.000135
        points.foreach_set(field, a)
        if ob.type == "MESH":
            ob.data.update()
        else:
            ob.data.update_tag()
