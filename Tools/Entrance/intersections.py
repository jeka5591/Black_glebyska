import bpy
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
def tree(name):
 o=bpy.data.objects[name]
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=ob.data
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
fixed=['LiftA','LiftACall','InteriorWalls','CarPortal','CarCeiling','CarOperating','CarSides','CarFloor','Floor','CarPanel']
fixed={n:tree(n)for n in fixed if bpy.data.objects.get(n)}
for f in range(1,62):
 sc.frame_set(f)
 bpy.context.view_layer.update()
 old={}
 for n in ['LiftALeft','LiftARight','CarLeft','CarRight']:
  t=tree(n)
  for other,obj in {**fixed,**old}.items():
   hits=t.overlap(obj)
   assert not hits, ('overlap',f,n,other,len(hits))
  old[n]=t
print('Clearance scan complete.')
