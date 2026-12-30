"""Small geometric regression test for the docked lobby and the outward opening entrance."""
from mathutils import Vector
import bpy,math
sc=bpy.context.scene
d=bpy.data.objects
def ray(a,b):
 v=Vector(b)-Vector(a)
 hit,p,n,i,o,T=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(a),v.normalized(),distance=v.length)
 return (o.name,p) if hit else (None,None)
def check_closed_lift():
 # Trace the jambs, the guide channels and the central seal from just behind
 # the front trim. Include very oblique views up and down along the leaves.
 center=5.344
 rays=0
 for side in (-1,1):
  for u in (0,.001,.205,.405,.409,.411):
   for z in (.018,.0195,.022,.49,1.57,1.998,2.002):
    a=Vector((-.9975-.098,center+side*u,z))
    for across in (-3,-.6,0,.6,3):
     for height in (-4,0,3):
      hit,_=ray(a,a+Vector((-.19,.19*across,.19*height)))
      assert hit in ('LiftB','LiftBLeft','LiftBRight'),('Gap at second lift',a,across,height,hit)
      rays+=1
 print('Closed second lift, blocked sightlines',rays)
def test():
 check_closed_lift()
 for frame in [1,31,61]:
  sc.frame_set(frame)
  bpy.context.view_layer.update()
  for name in ['LiftALeft','LiftARight','CarLeft','CarRight']:
   ob=d[name]
   print(name,frame,tuple(round(x,4)for x in ob.matrix_world.translation))
  for j in range(17):
   dy=(j-8)*.05
   for z in [.07,.24,.8,1.33,1.69,1.94]:
    a=(-.657,3.639+dy,z)
    b=(-2.139,3.639+dy,z)
    hit,_=ray(a,b)
    if frame==1 and abs(dy)>.006:assert hit in ('LiftALeft','LiftARight'),(a,hit)
    if frame==61:assert not hit,(a,hit)
 heights=[]
 for i in range(120):
  x=-.848-i*.0072
  hit,pos=ray((x,3.639,.31),(x,3.639,-.12))
  assert hit,('No floor found',x)
  heights.append(pos.z)
 assert max(heights)-min(heights)<.026
 print('Cabin to hall. Max variation (m)',max(heights)-min(heights))
 leaf=d['Leaf'];angle=leaf.rotation_euler.z
 leaf.rotation_euler.z=math.pi/2
 bpy.context.view_layer.update()
 for i in range(-1,5):
  for z in [.062,.13,.61,1.,1.723,1.918]:
   a=(i*.1,-1.34,z)
   b=(i*.1,1.604,z)
   hit,pos=ray(a,b)
   assert not hit,(a,hit,pos)
 leaf.rotation_euler.z=angle
 sc.frame_set(1)
 for im in bpy.data.images:
  if im.source=='FILE' and im.users:assert im.packed_file,im.name
 print('Entrance, lobby, cabin and packed textures OK')
test()
