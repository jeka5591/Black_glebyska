group('Ceiling fixture')
tube('Bezel',[(-335,-126,2574),(-335,-126,2534)],139,white,48)
ball('Opal glass',(-335,-126,2536),(132,132,53),mat('Opal','fff4df',.37,glow=8),.9,36)
group('Studio')
def place(obj,pos,target):
 o=bpy.data.objects.new(obj.name,obj)
 o.location=P(pos)
 if target:o.rotation_euler=(P(target)-P(pos)).to_track_quat('-Z','Y').to_euler()
 col.objects.link(o)
 return o
def light(name,pos,target,power,size,rgb):
 l=bpy.data.lights.new(name,'AREA' if target else 'POINT')
 if target:l.shape='DISK';l.size=size
 else:l.shadow_soft_size=size
 l.energy=power;l.color=rgb
 return place(l,pos,target)
light('Morning',(-.251,1.825,1.56),(-.187,0,.948),75,1.04,(.83,.92,1))
light('Ceiling',(-.335,-.126,2.403),(-.335,-.126,.2),78,.55,(1,.82,.63))
light('Ambient',(-.335,-.126,2.23),None,23,.21,(1,.81,.62))
light('Cooler',(.684,1.597,1.1),None,.16,.05,(.03,.82,1))
cam=place(bpy.data.cameras.new('Window view'),(-.034,-2.748,1.434),(-.036,.244,1.125));sc.camera=cam
cam.data.lens=17;cam.data.clip_start=.965
sc.render.resolution_percentage=100
def view(name='Room',scale=1200):
 sc.render.resolution_x=scale;sc.render.resolution_y=int(scale*.75)
view();sc.use_nodes=True;nt=sc.node_tree;nt.nodes.clear()
r=nt.nodes.new('CompositorNodeRLayers');r.location=(-540,100)
g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.threshold=1.5;g.size=6;g.mix=-.85;g.location=(-260,100)
nt.links.new(r.outputs['Image'],g.inputs[0]);c=nt.nodes.new('CompositorNodeComposite');nt.links.new(g.outputs[0],c.inputs[0])
sc.cycles.sample_clamp_indirect=3.0
sc.cycles.use_adaptive_sampling=True
sc.cycles.use_denoising=False
sc.view_settings.exposure=-.34
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=O+'Room.blend',compress=True)
exec(open(D+'export_mesh.py').read())
