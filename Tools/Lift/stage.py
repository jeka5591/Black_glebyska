group('12  ·  Photos')
def aim(o,p):
 o.rotation_euler=(P(p)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,loc,at,a,b,power,c):
 l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=a;l.size_y=b;l.energy=power;l.color=c
 o=add(bpy.data.objects.new(name,l));o.location=loc;aim(o,at);return o
for s in [-1,1]:
 lamp('LED',(.245*s,0,2.185),(.245*s,0,.4),.214,.951,10.25,(.95,.985,1.))
views={}
def cam(name,loc,at,lens,w,h):
 c=bpy.data.cameras.new(name);o=add(bpy.data.objects.new(name,c));o.location=loc;aim(o,at)
 c.lens=lens;c.clip_start=.6 if name=='Hall' else (.92 if name=='Across' else .01);c.clip_end=30;c.display_size=.04;views[name]=(o,w,h)
cam('Hall',(.022,-1.15,1.16),(.148,.52,1.112),18.6,881,1340)
cam('Across',(.054,1.466,1.206),(-.009,-.591,1.115),26,881,1340)
cam('Buttons',(.143,-.301,1.359),(.498,-.406,1.094),31.6,839,1080)
cam('Console',(-.028,-.313,1.77),(.495,-.414,1.61),17.68,764,1162)
cam('Interior',(-.17,-.55,1.33),(.131,.3,1.399),17.6,976,1294)
cam('Luminaire',(.002,-.265,.987),(0,-.013,2.199),29.3,897,1144)
for i,(c,w,h) in enumerate(views.values()):
 sc.timeline_markers.new(c.name,frame=i+1).camera=c
sc.frame_start=1;sc.frame_end=6
for cs in bpy.data.collections:
 if cs.name.startswith(('08','09','10','02','05')):
  for obj in cs.objects:
   for i in [1,2,3,6]:
    obj.hide_render=bool((cs.name[:2] in ['08','09','10'] and i==1)or(cs.name[:2] in ['02','05'] and i==2))
    obj.keyframe_insert(data_path='hide_render',frame=i)
def view(name='Hall',scale=1):
 t=list(views).index(name)+1
 sc.frame_set(t)
 sc.camera,w,h=views[name]
 sc.render.resolution_x=int(w*scale);sc.render.resolution_y=int(h*scale)
 sc.render.resolution_percentage=100
view()
sc.render.use_persistent_data=True
sc.use_nodes=True
nt=sc.node_tree;nt.nodes.clear()
r=nt.nodes.new('CompositorNodeRLayers');r.location=(-320,0)
g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.size=7;g.mix=-.85;g.threshold=1.5
nt.links.new(r.outputs['Image'],g.inputs[0])
out=nt.nodes.new('CompositorNodeComposite');out.location=(320,0)
nt.links.new(g.outputs['Image'],out.inputs[0])
exec(open('save.py').read())
