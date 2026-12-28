bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active=next(iter(leaf.objects))
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
def origin(ob,name,pos):
 ob.name=name;ob.data.name=name+' mesh'
 ob.data.transform(Matrix.Translation(-P(pos))@ob.matrix_world)
 ob.matrix_world=Matrix.Translation(pos)
 ob.data.update()
 return ob
def combine(group,name,pos=(0,0,0)):
 objects=[ob for ob in group.objects if not ob.name.startswith('Key_')]
 for ob in objects:ob.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 if len(objects)>1:bpy.ops.object.join()
 ob=objects[0];bpy.ops.object.select_all(action='DESELECT')
 return origin(ob,name,pos)
def parent(ob,par):
 W=ob.matrix_world.copy()
 ob.parent=par
 ob.matrix_parent_inverse=Matrix.Identity(4)
 ob.matrix_basis=par.matrix_world.inverted()@W
panel=combine(ic,'Intercom',loc)
for ob in ic.objects:
 if ob.name.startswith('Key_'):
  verts=[ob.matrix_world@P(corner) for corner in ob.bound_box]
  origin(ob,ob.name,sum(verts,P())/8)
  parent(ob,panel)
frameobj=combine(jamb,'Frame')
fixedobj=combine(left,'Fixed')
door=combine(leaf,'Leaf',(.626,-.018,.042))
pull=combine(hardware,'Pull',(xh,-.069,zh))
pane=combine(win,'Glass',(gx,.007,gz))
parent(pull,door);parent(pane,door)
bpy.context.view_layer.update()
tmpmods=[]
for ob in sc.objects:
 if any(len(p.vertices)>4 for p in ob.data.polygons):
  md=ob.modifiers.new('GLB triangulation','TRIANGULATE');md.min_vertices=5
  tmpmods.append((ob,md))
def export(name):
 bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=O+name+'.glb',export_format='GLB',export_apply=True,use_selection=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_animations=False,export_materials='EXPORT',export_cameras=False,export_lights=False)
for ob in ic.objects:ob.select_set(True)
panel.location=(0,0,0)
export('Intercom')
panel.location=loc
bpy.ops.object.select_all(action='SELECT')
export('Entrance')
for ob,md in tmpmods:ob.modifiers.remove(md)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=door;door.select_set(True)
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
sc.unit_settings.system='METRIC'
for s in bpy.data.screens:
 for a in s.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.region_3d.view_distance=3.12;v.region_3d.view_location=(0,0,1.05);v.region_3d.view_rotation=P((0,1,-.04)).to_track_quat('-Z','Y');v.region_3d.view_perspective='PERSP'
   v.clip_start=.0008;v.clip_end=160
   v.overlay.show_overlays=False;v.shading.color_type='TEXTURE'
   v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.curvature_ridge_factor=1.1
   v.shading.light='STUDIO';v.shading.show_specular_highlight=True
description="""Стальная дверь подъезда с домофоном
Лицевая сторона по двум фотографиям. Оборотная сторона и пространство за стеклом не моделировались. Общие размеры около 1,36 × 2,11 м. Размеры, профиль ручки, оттенок эмали и мелкие детали восстановлены приблизительно.

Entrance.blend — редактируемая модель для Blender 4.3 и новее. Текстуры встроены. Для просмотра свечения выберите Material Preview. Лицевая сторона ориентирована в сторону −Y.
Entrance.glb — входной блок для Godot 4. Начало координат в центре порога на уровне пола. Лицевая сторона направлена вдоль +Z. Добавьте освещение в сцену. Внешний ореол вокруг источников света зависит от настроек Glow в окружении.
Intercom.glb — отдельный домофон. Центр крепления на тыльной плоскости служит началом координат. Выступает вперёд примерно на 4 см. Если импортирован весь входной блок, второй домофон добавлять не нужно.

Frame — коробка и порог. Fixed — узкая неподвижная секция слева.
Leaf — полотно двери. Pull — ручка. Glass — рамка, уплотнитель, светлое стекло и сетка.
Intercom — панель с динамиком, индикатором и считывателем.
Key_0…Key_9, Key_K и Key_C — отдельные кнопки, для нажатия достаточно сместить клавишу внутрь примерно на 1 мм.

В файлах моделей нет скриптов, анимации, коллизий или фона. Стены, пол и свет использовались только для проверки изображения.
"""
bpy.data.texts.new('О модели.txt').write(description)
open(O+'About.txt','w').write(description)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=O+'Entrance.blend',compress=True)
