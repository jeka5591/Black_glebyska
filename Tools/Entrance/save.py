"""One packed blend, the complete location with animation and two portable prop exports."""
def glb(name,obs,moving=False):
 bpy.ops.object.select_all(action='DESELECT')
 for ob in obs:ob.select_set(True)
 bpy.context.view_layer.update()
 flags={}
 if moving:
  flags=dict(export_animation_mode='SCENE',export_frame_range=True,export_anim_scene_split_object=False,export_force_sampling=True,export_frame_step=2,export_nla_strips_merged_animation_name='LiftDoors',export_optimize_animation_size=True)
 bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',export_apply=True,use_selection=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_animations=moving,export_materials='EXPORT',export_cameras=False,export_lights=False,**flags)
 print('Saved',name,flush=True)
select_camera('Entrance')
for k,o in objects.items():
 if any(len(p.vertices)>4 for p in o.data.polygons):
  md=o.modifiers.new('GLB triangulation','TRIANGULATE');md.min_vertices=5
  md.keep_custom_normals=True
if 'blendonly' not in args:
 ic=[o for n,o in objects.items() if n.startswith('Key_') or n=='Intercom']
 old=objects['Intercom'].location.copy()
 objects['Intercom'].location=(0,0,0)
 glb('Intercom',ic)
 objects['Intercom'].location=old
 glb('Door',ic+[objects[k] for k in ('Frame','Fixed','Leaf','Pull','Glass')])
 sc.name='LiftDoors'
 glb('Entrance',list(objects.values())+[cab_root],True)
 sc.name='Entrance'
for o in objects.values():
 md=o.modifiers.get('GLB triangulation')
 if md:o.modifiers.remove(md)
bpy.ops.object.select_all(action='DESELECT')
select_camera('Connected')
bpy.context.view_layer.objects.active=objects['Leaf']
for m in bpy.data.materials:
 if not m.use_nodes:continue
 for node in m.node_tree.nodes:
  if node.type=='TEX_IMAGE' and node.image.colorspace_settings.name=='sRGB':
   node.select=True;m.node_tree.nodes.active=node
for im in bpy.data.images:
 if im.source=='FILE' and im.users:
  if not im.packed_file:im.pack()
  im.filepath='//textures/'+os.path.basename(im.filepath)
sc.render.filepath='//renders/Entrance_'
sc.render.use_persistent_data=False
for s in bpy.data.screens:
 for a in s.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.region_3d.view_distance=3.12;v.region_3d.view_location=(0,0,1.05);v.region_3d.view_rotation=P((0,1,-.04)).to_track_quat('-Z','Y');v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=4
   v.clip_start=.002;v.clip_end=160
   v.overlay.show_overlays=False;v.shading.color_type='TEXTURE'
   v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.curvature_ridge_factor=1.1
   v.shading.light='STUDIO';v.shading.show_specular_highlight=True
description=Path('About.txt').read_text() if Path('About.txt').is_file() else 'Вход и лифт'
bpy.data.texts.new('О модели.txt').write(description)
(OUT/'About.txt').write_text(description)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Entrance.blend'),compress=True)
