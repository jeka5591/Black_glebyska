import os,bpy,numpy as np,sys,bmesh
from math import *
from mathutils import Vector,Matrix,Euler
D=os.path.dirname(os.path.abspath(__file__))+os.sep
O=os.path.abspath(os.path.join(D, '../../Models/Plum'))+os.sep
os.makedirs(O,exist_ok=True)
os.chdir(D)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Plum'
args=sys.argv[sys.argv.index('--')+1:]
full='save' in args
def add(o,group): group.objects.link(o);return o
def collection(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
asset=collection('01   |   Plum')
def make_mat(lite):
 m=bpy.data.materials.new('Plum   |   Satin rubber'+(' Lite' if lite else ''))
 m.use_nodes=True;m.diffuse_color=(.208,.062,.36,1)
 nt=m.node_tree;nodes=nt.nodes;links=nt.links
 bs=nodes['Principled BSDF']
 bs.location=(20,230);nodes['Material Output'].location=(408,230)
 bs.inputs['Specular IOR Level'].default_value=.422
 bs.inputs['IOR'].default_value=1.446
 bs.inputs['Subsurface Weight'].default_value=.049
 bs.inputs['Subsurface Radius'].default_value=(1.,.51,.79)
 bs.inputs['Subsurface Scale'].default_value=.00138
 def tex(file,y,raw=False):
  o=nodes.new('ShaderNodeTexImage');o.location=(-724,y)
  o.image=bpy.data.images.load(D+('lite_' if lite else '')+file+'.png')
  if raw:o.image.colorspace_settings.name='Non-Color'
  return o.outputs[0]
 links.new(tex('Plum',340),bs.inputs['Base Color'])
 sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-338,0)
 links.new(tex('Surface',0,True),sep.inputs['Color'])
 links.new(sep.outputs[1],bs.inputs['Roughness'])
 links.new(sep.outputs[2],bs.inputs['Metallic'])
 n=nodes.new('ShaderNodeNormalMap');n.location=(-338,-313)
 links.new(tex('Grain',-329,True),n.inputs['Color'])
 links.new(n.outputs['Normal'],bs.inputs['Normal'])
 return m
def build(lite=False):
 name='Plum_Lite' if lite else 'Plum'
 src=np.load('Lite.npz' if lite else 'Plum.npz')
 A=int(src['sides']);base=src['base'];flex=src['flex'];uv=src['uv'];H=len(uv)
 def idx(i,j):return 1+(i-1)*A+j%A if 0<i<H-1 else (len(base)-1 if i else 0)
 faces=[];coords=[]
 for i in range(H-1):
  for j in range(A):
   pairs=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
   if i==0:pairs.pop(0)
   if i==H-2:pairs.pop(3)
   faces.append([idx(h,k) for h,k in pairs])
   coords.extend([((j+.5 if h in (0,H-1) else k)/A,uv[h]) for h,k in pairs])
 me=bpy.data.meshes.new(name+' • continuous surface');me.from_pydata(base,[],faces);me.update()
 assert not me.validate(verbose=True)
 me.uv_layers.new(name='Surface').data.foreach_set('uv',np.asarray(coords,dtype='f').ravel())
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 obj=add(bpy.data.objects.new(name,me),asset)
 obj.data.materials.append(make_mat(lite))
 obj.shape_key_add(name='Basis')
 key=obj.shape_key_add(name='Flex');key.data.foreach_set('co',flex.astype('f').ravel());key.value=0.
 obj.active_shape_key_index=1
 obj['Dimensions']='180 mm • 71 mm base • scale in metres'
 for pts in [base,flex]:
  bm=bmesh.new();bm.from_mesh(me)
  for v in bm.verts:v.co=pts[v.index]
  bm.normal_update()
  print('CHECK',name,len(me.vertices),'watertight',all(e.is_manifold for e in bm.edges),'volume',round(bm.calc_volume(signed=True)*1e6,2),'ml')
  assert all(e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0
  from mathutils.bvhtree import BVHTree
  tree=BVHTree.FromBMesh(bm);bm.faces.ensure_lookup_table()
  hits=[(i,j)for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
  assert not hits,hits[:5]
  bm.free()
 if full:
  bpy.ops.object.select_all(action='DESELECT')
  obj.select_set(True);bpy.context.view_layer.objects.active=obj
  bpy.ops.export_scene.gltf(filepath=O+name+'.glb',export_format='GLB',use_selection=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_morph=True,export_morph_normal=True,export_animations=False,export_materials='EXPORT',export_cameras=False,export_lights=False)
 return obj
if full:
 ll=build(True);bpy.data.objects.remove(ll,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True)
model=build()
sc.unit_settings.system='METRIC'
sc.unit_settings.length_unit='MILLIMETERS'
sc.render.engine='CYCLES'
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
if full:
 for im in bpy.data.images:
  if im.source=='FILE' and im.users:
   if not im.packed_file:im.pack()
   im.filepath='//textures/'+os.path.basename(im.filepath)
 bpy.ops.object.select_all(action='DESELECT')
 model.select_set(True);bpy.context.view_layer.objects.active=model
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    v=a.spaces.active;v.region_3d.view_distance=.327;v.region_3d.view_location=(0,0,.086);v.region_3d.view_rotation=Vector((-.38,1,-.28)).to_track_quat('-Z','Y');v.region_3d.view_perspective='PERSP'
    v.overlay.show_overlays=False;v.clip_start=.0008;v.clip_end=10;v.shading.color_type='TEXTURE'
    v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
 for m in model.data.materials:
  for node in m.node_tree.nodes:
   if node.type=='TEX_IMAGE' and node.image.colorspace_settings.name=='sRGB':node.select=True;m.node_tree.nodes.active=node
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=O+'Plum.blend',compress=True)
