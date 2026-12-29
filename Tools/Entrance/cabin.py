"""Append the actual Lift.blend, handle its original photographic cutaways and dock at the first portal."""
lift_path=Path(os.environ.get('LIFT_SOURCE',OUT.parent/'Lift/Lift.blend')).resolve()
if not lift_path.is_file():raise FileNotFoundError(lift_path)
with bpy.data.libraries.load(str(lift_path),link=False) as (source,loaded):
 loaded.collections=[n for n in source.collections if n[:2]!='12']
cab=group('30 · Lift 400 kg')
loc_cab=P((-W-.818,lc1,.0125))
cab_root=bpy.data.objects.new('Cabin',None)
cab.objects.link(cab_root)
cab_root.location=loc_cab
cab_root.rotation_euler.z=pi/2
cab_root.empty_display_size=.165
cab_root['capacity_kg']=400
names=['Floor','Rear','Sides','Mirror','Notices','Ceiling','Camera','Portal','Left','Right','Panel']
sub={}
bpy.ops.object.select_all(action='DESELECT')
for c in loaded.collections:
 if not c:continue
 if c.name.startswith('Key'):name='Car'+c.name
 else:name='Car'+names[int(c.name[:2])-1]
 for o in list(c.objects):
  if o.type!='MESH':continue
  o.animation_data_clear();o.hide_render=False;o.hide_viewport=False
  if o.name.startswith('Dot matrix pixels'):continue
  n=name
  if o.name.startswith('Door stop'):
   n='CarLeft' if sum(p.co.x for p in o.data.vertices)<0 else 'CarRight'
  cab.objects.link(o)
  c.objects.unlink(o)
  sub.setdefault(n,[]).append(o)
  for md in o.modifiers:
   if md.type=='BEVEL' and md.width<=.001:md.segments=2
  o.select_set(True)
 bpy.data.collections.remove(c)
# The integrated car is parked at the lobby level, so the pixels read 1.
v=[];fs=[]
for j,row in enumerate(['00110','01110','10110','00110','00110','00110','11111']):
 for i,val in enumerate(row):
  if val=='1':
   k=len(v)
   for t in circles(9):v.append((.493089,-.3892-.0044*i-.00172*cos(t),1.941-.0044*j+.00172*sin(t)))
   fs.extend([(k,k+u,k+u+1)for u in range(1,8)])
me=bpy.data.meshes.new('Matrix')
me.from_pydata(v,[],fs)
me.materials.append(bpy.data.materials['LED segments'])
ob=bpy.data.objects.new('Matrix',me);cab.objects.link(ob)
sub['CarPanel'].append(ob)
ob.select_set(True)
bpy.context.view_layer.objects.active=ob
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for name,obs in sub.items():
 for o in obs:o.select_set(True)
 ob=obs[0];bpy.context.view_layer.objects.active=ob
 if len(obs)>1:bpy.ops.object.join()
 ob.name=name
 cen=sum((ob.matrix_world@P(corner) for corner in ob.bound_box),P())/8.
 ob.data.transform(shift(-cen)@ob.matrix_world)
 ob.matrix_world=shift(cen)
 ob.parent=cab_root
 ob.data.name=name+' mesh'
 ob.select_set(False)
 if name in ['CarLeft','CarRight']:
  ob.location.y-=.0305
  ob.location.z+=.00085
 objects[name]=ob
bpy.context.view_layer.update()
# The two sets of leaves slide along their own local axes and share one animation.
sc.render.fps=30
sc.frame_start=1;sc.frame_end=61
for name in ['LiftALeft','LiftARight','CarLeft','CarRight']:
 ob=objects[name]
 axis=0 if name.startswith('Car') else 1
 direction=-1 if name.endswith('Left') else 1
 offset=ob.location[axis]
 for f in [1,6,12,22,32,42,50,56,61]:
  u=(f-1)/60.
  ob.location[axis]=offset+direction*.435*u*u*(3-2*u)
  ob.keyframe_insert(data_path='location',index=axis,frame=f,group='LiftDoors')
 action=ob.animation_data.action;action.name=name+'_slide'
 for curve in action.fcurves:
  for key in curve.keyframe_points:key.interpolation='BEZIER'
 ob['travel_m']=.435
 ob['closed_local']=offset
for name,when in [('Закрыто',1),('Открыто',61)]:sc.timeline_markers.new(name,frame=when)
sc.frame_set(1)
bpy.context.view_layer.update()
print('Docked cabin',len(sub),'parts',loc_cab,flush=True)
