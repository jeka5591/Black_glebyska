from shutil import copy2

select_camera("Full")
sc.cycles.samples = 64
sc.render.use_persistent_data = False
sc.render.filepath = "//stills/Chestnut_"
for name in ["About.txt", "LICENSE-MediaPipe.txt"]:
    bpy.data.texts.new(name).write((D / name).read_text())
    copy2(D / name, OUT / name)
for im in bpy.data.images:
    if im.source == "FILE" and im.users:
        if im.packed_file is None:
            im.pack()
        im.filepath = "//maps/" + Path(im.filepath).name
for window in bpy.data.screens:
    for area in window.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.region_3d.view_distance = 2.549
            view.region_3d.view_location = (0, 0, 0.871)
            view.region_3d.view_perspective = "CAMERA"
            view.region_3d.view_camera_zoom = 10
            view.clip_start = 0.005
            view.clip_end = 160
            view.overlay.show_overlays = False
            view.shading.color_type = "TEXTURE"
            view.shading.show_cavity = True
            view.shading.cavity_type = "WORLD"
            view.shading.light = "STUDIO"
bpy.ops.object.select_all(action="DESELECT")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Chestnut.blend"), compress=True)
exec(Path("gamehair.py").read_text())
for o in list(sc.objects):
    if (
        o.users_collection[0].name.startswith("08")
        or o.type == "CURVES"
        or o.name.startswith("Curls · deep roots")
    ):
        bpy.data.objects.remove(o, do_unlink=True)
        continue
    o.hide_render = False
    for mod in list(o.modifiers):
        if mod.type == "SUBSURF":
            if len(o.data.polygons) > 1980:
                mod.levels = 0
            elif o.name.startswith("Skin · continuous"):
                mod.levels = 3
            else:
                mod.levels = min(2, mod.levels)
        elif mod.type == "BEVEL" and mod.segments >= 3:
            mod.segments = 2
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
bpy.ops.object.convert(target="MESH")
bpy.ops.object.select_all(action="DESELECT")
for section in list(sc.collection.children):
    obs = [o for o in section.objects if o.type == "MESH"]
    if not obs:
        continue
    base = obs[0]
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = base
    if len(obs) > 1:
        bpy.ops.object.join()
    base.name = section.name
    base.data.name = base.name + " / mesh"
    base.data.validate(clean_customdata=False)
    base.data.update()
    bpy.ops.object.select_all(action="DESELECT")
for material in bpy.data.materials:
    material.use_backface_culling = False
bpy.ops.export_scene.gltf(
    filepath=str(OUT / "Chestnut.glb"),
    export_format="GLB",
    export_apply=True,
    export_yup=True,
    export_animations=False,
    export_cameras=False,
    export_lights=False,
    export_materials="EXPORT",
    export_copyright="Adapted MediaPipe canonical face mesh and landmark connectivity. Copyright 2020-2021 The MediaPipe Authors. Apache License 2.0. See About.txt",
)
