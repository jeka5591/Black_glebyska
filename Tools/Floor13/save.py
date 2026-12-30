"""Portable, packed master scene and a separate, animation-free game mesh."""
bpy.ops.object.select_all(action='DESELECT')
if 'blendonly' not in args:
 for obj in [root,*objects.values()]:
  obj.select_set(True)
  if obj.type=='MESH' and any(len(p.vertices)>4 for p in obj.data.polygons):
   md=obj.modifiers.new('GLB triangulation','TRIANGULATE')
   md.min_vertices=5;md.keep_custom_normals=True
 bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=str(OUT/'Floor13.glb'),export_format='GLB',export_apply=True,use_selection=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_animations=False,export_materials='EXPORT',export_cameras=False,export_lights=False)
 for o in objects.values():
  md=o.modifiers.get('GLB triangulation')
  if md:o.modifiers.remove(md)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=root
for matdata in bpy.data.materials:
 if not matdata.use_nodes:continue
 for node in matdata.node_tree.nodes:
  if node.type=='TEX_IMAGE' and node.image.colorspace_settings.name=='sRGB':
   node.select=True;matdata.node_tree.nodes.active=node
for im in bpy.data.images:
 if im.source=='FILE' and im.users:
  if not im.packed_file:im.pack()
  im.filepath='//textures/'+os.path.basename(im.filepath)
sc.render.filepath='//renders/Floor13_'
sc.render.use_persistent_data=False
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   view=a.spaces.active;view.region_3d.view_distance=3.12;view.region_3d.view_location=(0,2.1,1.34)
   view.region_3d.view_rotation=P((0,1,-.04)).to_track_quat('-Z','Y')
   view.region_3d.view_perspective='CAMERA';view.region_3d.view_camera_zoom=3
   view.clip_start=.01;view.clip_end=160
   view.overlay.show_overlays=False;view.shading.color_type='TEXTURE'
   view.shading.show_cavity=True;view.shading.cavity_type='WORLD';view.shading.curvature_ridge_factor=1.1
   view.shading.light='STUDIO';view.shading.show_specular_highlight=True
description=Path('About.txt').read_text() if Path('About.txt').exists() else '13 этаж'
bpy.data.texts.new('О модели.txt').write(description)
(OUT/'About.txt').write_text(description)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Floor13.blend'),compress=True)
