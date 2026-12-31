for m in bpy.data.materials:
 if m.use_nodes:
  for n in m.node_tree.nodes:
   if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB':n.select=True;m.node_tree.nodes.active=n
for im in bpy.data.images:
 if im.source=='FILE' and im.users:
  if not im.packed_file:im.pack()
  im.filepath='//textures/'+os.path.basename(im.filepath)
view()
sc.render.filepath='//renders/Lift_'
sc.cycles.samples=64;sc.render.use_persistent_data=False
bpy.ops.object.select_all(action='DESELECT')
for s in bpy.data.screens:
 for a in s.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.region_3d.view_distance=2.8;v.region_3d.view_location=(0,0,1.05);v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=10
   v.clip_start=.0008;v.clip_end=160
   v.overlay.show_overlays=False;v.shading.color_type='TEXTURE'
   v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.curvature_ridge_factor=1.1
   v.shading.light='STUDIO';v.shading.show_specular_highlight=True
description="""Пассажирский лифт • 400 кг

Восстановленная по видео и изображениям версия. Размер кабины оценён приблизительно и составляет 1,05 × 1,20 × 2,20 м. Объявления и нечитаемый текст заменены оригинальными иллюстрациями и набранным текстом без персональных данных.

Lift.blend — редактируемая сцена Blender 4.3.2 со встроенными текстурами. Выбирайте вид на временной шкале и нажимайте F12.
1 — кабина от входа
2 — закрытые двери
3 — кнопки
4 — индикатор
5 — вид изнутри
6 — потолок

Для отрисовки кадров 1 и 2 стенка перед камерой временно скрывается. На кадрах с 3 по 6 отображается вся модель. На клавише вызова диспетчера изображена жёлтая пиктограмма без подсветки. Выбранный этаж 13 выделен голубой окантовкой.

Lift.glb — статическая сцена Godot 4. Единица масштаба равна метру. Центр пола в начале координат, вход со стороны +Z. Кнопки и створки разделены на объекты для дальнейшего программирования. Коллизии и анимация отсутствуют.

Для рабочего зеркала в Godot 4.7.2 скопируйте Lift.glb, Lift.tscn, LiftMirror.gd и LiftMirror.gdshader из Models/Lift в одну папку своего проекта. Добавьте Lift.tscn на сцену. В ней есть свет и отражение от активной камеры внутри кабины. Для исключения повторных отражений зарезервирован слой 20. Рабочие створки и коллизии есть в общей сцене Models/Entrance/Entrance.tscn.
"""
bpy.data.texts.new('О модели.txt').write(description)
(O/'Info.txt').write_text(description)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Lift.blend'),compress=True)
sc.frame_set(5)
for ob in list(sc.objects):
 if ob.type!='MESH':bpy.data.objects.remove(ob,do_unlink=True)
 else:
  ob.animation_data_clear();ob.hide_render=False;ob.select_set(True);bpy.context.view_layer.objects.active=ob
  for md in ob.modifiers:
   if md.type=='BEVEL' and md.width<=.001:md.segments=2
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for c in bpy.data.collections:
 obs=list(c.objects)
 if not obs:continue
 for ob in obs:ob.select_set(True)
 ob=obs[0];bpy.context.view_layer.objects.active=ob
 if len(obs)>1:bpy.ops.object.join()
 ob.name=c.name
 c0=sum((ob.matrix_world@P(p)for p in ob.bound_box),P())/8
 ob.data.transform(Matrix.Translation(-c0)@ob.matrix_world)
 ob.matrix_world=Matrix.Translation(c0)
 if any(len(p.vertices)>4 for p in ob.data.polygons):
  md=ob.modifiers.new('Triangulate','TRIANGULATE');md.min_vertices=5
 bpy.ops.object.select_all(action='DESELECT')
for m in bpy.data.materials:m.use_backface_culling=False
bpy.ops.export_scene.gltf(filepath=str(O/'Lift.glb'),export_format='GLB',export_apply=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_animations=False,export_materials='EXPORT',export_cameras=False,export_lights=False)
