"""Blender 4.3 geometry and packaging checks for the three saved assets."""

from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def run(filename):
    path = Path(filename).resolve()
    if path.suffix == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
        images = [im for im in bpy.data.images if im.source == "FILE" and im.users]
        assert len(images) >= 12 and all(im.packed_file for im in images)
        print(path.name, "packed textures:", len(images))
        for name in ("Full", "Portrait", "Reverse", "HandL", "HandR"):
            assert bpy.data.objects[name].type == "CAMERA", name
        groups = {c.name[:2]: list(c.objects) for c in bpy.context.scene.collection.children}
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
        assert not any(o.type in ("LIGHT", "CAMERA") for o in bpy.context.scene.objects)
        groups = {o.name[:2]: [o] for o in bpy.context.scene.objects if o.type == "MESH"}
        assert len(groups) == 7
        assert all(m for o in bpy.context.scene.objects if o.type == "MESH" for m in o.data.materials)
    dg = bpy.context.evaluated_depsgraph_get()

    def get_surface(section, low=None, high=None):
        coords = []
        faces = []
        for raw in groups[section]:
            if raw.type != "MESH":
                continue
            obj = raw.evaluated_get(dg)
            mesh = obj.data
            for face in mesh.polygons:
                a = face.vertices[:]
                if high is not None and min(mesh.vertices[i].co.z for i in a) > high:
                    continue
                if low is not None and max(mesh.vertices[i].co.z for i in a) < low:
                    continue
                faces.append(tuple(len(coords) + i for i in a))
            coords.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        assert np.isfinite(np.array(coords)).all()
        return BVHTree.FromPolygons(coords, faces), coords

    hand, verts = get_surface("05")
    for section, label in [("04", "jacket"), ("06", "joggers")]:
        cloth, _ = get_surface(section, 0.61, 0.89)
        hits = hand.overlap(cloth)
        clearance = [min(cloth.find_nearest(v)[3] for v in verts if v.x * s > 0) * 1000 for s in (-1, 1)]
        print(
            path.name,
            label,
            "intersections",
            len(hits),
            "closest hand vertices, mm (R, L)",
            [round(d, 2) for d in clearance],
            flush=True,
        )
        assert not hits, (path.name, label, len(hits))
    boots, verts = get_surface("07")
    low = min(p.z for p in verts)
    assert abs(low) < 0.002, (path.name, low)
    print(path.name, "ground, mm", round(low * 1000, 3), "OK", flush=True)


for filename in sys.argv[sys.argv.index("--") + 1 :]:
    run(filename)
