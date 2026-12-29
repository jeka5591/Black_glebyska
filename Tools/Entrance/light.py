group('90 · Light')
def light(name,pt,target,energy,size,col='fff8f1',height=0):
 data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.color=color(col)[:3]
 data.shape='RECTANGLE' if height else 'DISK'
 data.size=size
 if height:data.size_y=height
 o=bpy.data.objects.new('Cam_'+name if data.type=='PERSP' else name,data);collection.objects.link(o)
 o.location=pt;o.rotation_euler=(P(target)-P(pt)).to_track_quat('-Z','Y').to_euler()
 return o
def camera(name,pt,target,lens,w,h,exposure=0):
 data=bpy.data.cameras.new(name);data.lens=lens;data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_start=.007
 o=bpy.data.objects.new('Cam_'+name if data.type=='PERSP' else name,data);collection.objects.link(o)
 o.location=pt;o.rotation_euler=(P(target)-P(pt)).to_track_quat('-Z','Y').to_euler()
 o['width']=w;o['height']=h;o['EV']=exposure
 return o
sc.world=bpy.data.worlds.new('December sky')
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=color('e3eeff');bg.inputs[1].default_value=.397
light('Sky | west',(-2.2,-4.41,4.22),(.26,0,1.53),463,4.6,'e1efff')
light('Sky | court',(3.6,-2.36,3.54),(-.32,0,1.17),570,3.18,'fffbef')
light('Reader light',(-.354,-.022,1.438),(-.354,-.016,1.396),.005,.009,'ff991e')
group('91 · Cameras')
camera('Entrance',(.47,-2.48,1.39),(-.015,0,1.063),43,1040,1300,.47)
camera('Intercom',(-.255,-.519,1.436),(-.381,-.002,1.394),74,940,1160,.67)
def select_camera(name,scale=1):
 o=bpy.data.objects['Cam_'+name]
 sc.frame_set(int(o.get('photo_frame',1)))
 sc.camera=o
 sc.render.resolution_x=round(o['width']*scale);sc.render.resolution_y=round(o['height']*scale);sc.view_settings.exposure=o['EV']
select_camera('Entrance')
camera('Porch',(.379,-6.84,.821),(1.192,-.69,.374),31.8,1580,1320,.39)
camera('Approach',(.056,-4.874,.908),(.996,-.083,1.061),31,1480,1140,.53)
camera('Facade',(.818,-3.279,1.342),(1.124,-.18,1.036),25,1500,1032,.59)
camera('Steps',(-.327,-3.649,.968),(-.002,0,1.089),38,1080,1296,.64)
group('90 · Light')
light('Tube | spill',(.835,4.074,2.33),(-.475,4.018,1.278),13.1,.546,'fff9ed',.105)
light('Entry | bounce',(.219,.265,1.524),(0,1.67,.669),1.64,.224,'dfeaff',.429)
group('91 · Cameras')
camera('Lobby',(.081,.45,1.413),(-.049,5.46,1.28),23,1300,1230,1.4)
camera('Inside',(.309,1.243,1.492),(-.198,4.902,1.315),20,1450,1160,1.4)
camera('Return',(-.068,4.925,1.533),(.019,.334,1.21),23,1140,1340,1.7)
camera('Lifts',(.855,2.521,1.414),(-.742,4.567,1.285),18,1480,1140,1.45)
camera('Boxes',(-.717,2.674,1.557),(.775,5.621,1.214),22,1390,1120,1.4)
camera('Far',(.261,3.743,1.547),(-.194,5.949,1.327),21,1140,1170,1.51)
camera('Threshold',(-.18,2.723,1.486),(.048,.014,1.064),27,1080,1290,1.91)
camera('Mail',(-.323,4.173,1.46),(.577,5.7,1.364),25,1332,1100,1.42)
camera('Vestibule',(.007,4.364,1.497),(.01,.02,1.198),32,992,1320,1.11)
camera('Wall',(-.915,4.069,1.381),(.96,4.337,1.381),19,1490,1040,1.04)
if 'module' not in args:
 group('90 · Light')
 for s in [-1,1]:
  loc=loc_cab+P((0,.245*s,2.185))
  lamp=light('Passenger lights',loc,loc-P((0,0,1.8)),6.7,.951,'f0f8ff',.214)
 group('91 · Cameras')
 camera('Cabin',(.756,3.396,1.394),(-1.543,3.685,1.198),32,1200,1350,.98)
 camera('Connected',(.642,2.39,1.388),(-1.243,3.966,1.194),21.63,1540,1190,1.16)
 camera('Reverse',(-2.187,3.697,1.477),(.913,3.888,1.284),24.7,1230,1350,.97)
 camera('Sill',(-.241,3.297,1.636),(-1.38,3.702,.19),24,1152,1160,.99)
 camera('Passage',(-.591,3.535,1.179),(-1.931,3.748,1.143),20.6,1100,1380,.84)

group('90 · Light')
light('Porch fill',(2.817,-1.906,1.937),(-.15,.019,1.23),27,1.16,'e0eeff',1.72)
light('Courtyard',(-.576,-4.615,1.943),(.115,-.538,1.281),46,2.35,'d7e2ff',1.743)
group('91 · Cameras')
camera('Outside',(.487,-5.976,1.136),(1.134,-.46,.651),33,1552,1332,.53)
camera('Street',(.112,-6.134,1.073),(1.139,-.461,.713),38.5,1450,1380,.52)
camera('Alcove',(.152,-4.753,.912),(1.056,-.4,1.119),30,1540,1120,.55)
camera('Entry',(-.037,.482,1.543),(-.082,5.23,1.199),29,1180,1385,1.2)
camera('Aisle',(-.059,1.481,1.49),(-.08,4.794,1.306),23.75,1210,1328,1.12)
camera('Bank',(.719,2.261,1.394),(-.53,4.296,1.184),21,1540,1200,1.07)
camera('Link',(.693,3.107,1.417),(-1.081,3.926,1.179),28,1340,1380,.9)
camera('Gate',(.735,3.677,1.362),(-1.35,3.647,1.137),29,1160,1390,.83)
camera('LiftLobby',(.62,2.124,1.476),(-.602,4.436,1.201),22,1560,1220,1.21)
camera('Doorway',(-.19,3.582,1.312),(-1.581,3.682,1.206),22,1110,1340,.54)
camera('Corridor',(-.329,5.17,1.518),(.076,.319,1.16),25,1270,1410,1.13)
for ob in collection.objects:
 ob['photo_frame']=61 if ob.name[4:] in ['Connected','Cabin','Reverse','Passage','Sill','Link','Gate','LiftLobby','Doorway'] else 1
camera('March',(.324,-6.406,.682),(1.175,-.774,.224),31.5,1450,1250,.37)
camera('Stair',(.48,-6.235,.777),(1.134,-.498,.519),36,1400,1310,.48)
camera('Touch',(-.184,-.719,1.449),(-.38,-.019,1.337),74,940,1236,.53)
camera('Front',(-.066,-2.962,1.384),(-.003,0,1.048),45,1120,1260,.58)
camera('Wear',(.364,3.126,1.125),(-.49,3.699,.003),31,1328,1104,1.21)['photo_frame']=61
camera('Exit',(-2.154,3.665,1.565),(.327,3.752,.526),23,1260,1400,1.06)['photo_frame']=61
camera('Crossing',(-1.715,3.642,1.061),(-.115,3.699,.013),27,1460,1120,1.02)['photo_frame']=61
select_camera('Connected' if 'module' not in args else 'Entrance')
