sc.render.engine='CYCLES'
sc.cycles.samples=36
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=True
sc.cycles.sample_clamp_indirect=2.8
sc.render.use_persistent_data=True
sc.world=bpy.data.worlds.new('November sky')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.212,.233,.31,1)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.resolution_percentage=100
def aim(o,source,target):
 o.location=source;o.rotation_euler=(P(target)-P(source)).to_track_quat('-Z','Y').to_euler()
def lamp(name,source,at,dims,power,kelvin):
 l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size,l.size_y=dims;l.energy=power;l.color=kelvin
 o=attach(name,l);aim(o,source,at)
lamp('Lightbox / key',(-1.32,-1.88,2.75),(0,-.061,1.21),(1.72,2.24),85,(1,.906,.841))
lamp('Silk / fill',(1.72,-1.42,1.93),(0,0,1.14),(1.5,2.14),39,(.89,.919,1))
lamp('Edge / skylight',(1.15,.72,2.27),(0,.021,1.35),(.78,1.69),75,(.7,.83,1))
lamp('Edge / warm',(-1.68,.73,1.59),(0,.12,1.03),(.51,1.81),42,(1,.9,.82))
lamp('Eyes / catch',(-.39,-1.34,1.96),(0,-.09,1.61),(.39,.21),3.7,(1,.98,.955))
seamless=mat('Studio / neutral slate','778693',.94)
profile=[(120,-.54),(2470,-.54)]+[(2470+1640*sin(a),1639.46-1640*cos(a))for a in np.linspace(.015,pi/2,36)]+[(4110,6000)]
surface=grid('Infinite sweep',[[(r*sin(a),r*cos(a),z)for a in np.arange(120)*tau/120]for r,z in profile],seamless,0,True,True)
surface.data.polygons[-1].use_smooth=False
views={}
def camera(name,pos,at,frame,w,h):
 c=bpy.data.cameras.new(name);ob=attach(name,c)
 aim(ob,pos,at);c.clip_start=.025;c.clip_end=30;c.lens=36*(P(at)-P(pos)).length/frame;c.display_size=.1
 views[name]=(ob,w,h)
camera('Portrait',(.155,-1.25,1.616),(.012,-.058,1.556),.488,924,1100)
camera('Study',(0,-1.152,1.61),(.004,-.052,1.626),.323,920,998)
camera('Full',(-.192,-3.335,1.44),(.013,.004,.88),1.948,920,1380)
camera('Reverse',(-1.15,3.376,1.526),(0,.082,.871),1.98,880,1290)
camera('Profile',(.927,-.466,1.612),(.013,-.009,1.565),.476,950,960)
camera('Pack',(-.54,2.095,1.31),(.008,.22,1.044),.721,900,1000)
camera('Footwear',(-.195,-1.03,.333),(0,-.076,.105),.598,880,551)
def select_camera(name,scale=1):
 sc.camera,w,h=views[name]
 sc.render.resolution_x=int(w*scale);sc.render.resolution_y=int(h*scale)
select_camera('Full')
if 'store' in args:exec(Path('store.py').read_text())
