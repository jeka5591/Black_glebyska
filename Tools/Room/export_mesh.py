bpy.ops.object.select_all(action='DESELECT')
for ob in sc.objects:
 if ob.type=='MESH':ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for batch in sc.collection.children:
 objs=[ob for ob in batch.objects if ob.type=='MESH']
 if not objs:continue
 for ob in objs:ob.select_set(True)
 root=objs[0];bpy.context.view_layer.objects.active=root
 if len(objs)>1:bpy.ops.object.join()
 root.name=batch.name;root.data.name=batch.name
 root.data.transform(root.matrix_world);root.matrix_basis=Matrix.Identity(4)
 bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=O+'Room.glb',export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_normals=True,export_extras=False,export_animations=False)
