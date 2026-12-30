"""Film the landing from eye level and at detail distances. All views are rectilinear."""
def light(label,pt,target,power,size,tone='fff3e0',height=0):
 d=bpy.data.lights.new(label,'AREA' if target else 'POINT')
 d.energy=power;d.color=color(tone)[:3]
 o=bpy.data.objects.new(label,d);collection.objects.link(o)
 o.location=pt
 if target:
  d.shape='RECTANGLE' if height else 'DISK'
  d.size=size
  if height:d.size_y=height
  o.rotation_euler=(P(target)-P(pt)).to_track_quat('-Z','Y').to_euler()
 else:d.shadow_soft_size=size
 return o
def camera(tag,pt,target,lens,w,h,exp):
 d=bpy.data.cameras.new(tag)
 d.lens=lens;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.016;d.clip_end=90
 o=bpy.data.objects.new('Cam_'+tag,d);collection.objects.link(o)
 o.location=pt;o.rotation_euler=(P(target)-P(pt)).to_track_quat('-Z','Y').to_euler()
 o['width']=w;o['height']=h;o['EV']=exp
 return o
def select_camera(tag):
 o=bpy.data.objects['Cam_'+tag]
 sc.camera=o;sc.render.resolution_x=o['width'];sc.render.resolution_y=o['height']
 sc.view_settings.exposure=o['EV']
sc.world=bpy.data.worlds.new('За стенами')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.008
group('90 · Свет')
light('Свет холла',(.575,2.849,2.471),(-.41,2.169,.373),11.7,.52,'eef4ff',.173)
light('Отражение от пола',(.221,1.509,.26),(.364,1.202,2.599),1.35,1.32,'f1e7db')
light('Отражение от стены',(.814,1.401,1.527),(-.634,.41,1.308),1.49,.86,'e6eeff',.941)
light('Лампа над щитом',(.796,5.673,2.192),None,33,.107,'fff1d7')
light('Свет вдоль квартир',(-.259,5.05,2.576),(-1.831,5.18,.935),3.26,.68,'f5f2ea',.531)
light('Мягкий свет с площадки',(-.329,3.588,2.234),(-.912,3.715,1.269),1.27,.641,'ffead6')
light('Отражение у стояка',(2.842,4.729,1.974),(1.54,5.842,1.249),1.05,.84,'ffecd8')
light('У мусоропровода',(.636,-.48,2.45),(-.19,-1.05,.56),3.06,.4,'e0ebff')
light('Тамбур • отражение',(-.192,-.313,1.006),(-.36,-1.44,.872),.77,.577,'fff1d9')
group('91 · Камеры')
camera('Hall',(.81,.107,1.411),(-.54,3.169,1.216),18.2,1592,1360,.86)
camera('Bank',(.887,3.254,1.373),(-.657,1.017,1.106),18.1,1584,1254,1.25)
camera('Fire',(.508,2.741,1.536),(-.677,3.874,1.365),23,1464,1380,1.06)
camera('Lettering',(-.012,3.522,1.506),(-.988,3.646,1.428),49,1152,1312,1.32)
camera('Gate',(.07,2.153,1.483),(.053,4.148,1.183),24.5,1312,1480,1.12)
camera('Landing',(-1.968,4.65,1.41),(1.13,5.44,1.323),24,1552,1336,1.04)
camera('East',(-.38,4.892,1.43),(1.714,5.427,1.219),19.6,1600,1304,1.05)
camera('West',(.13,4.646,1.424),(-2.219,5.315,1.206),20.4,1544,1344,1.38)
camera('Panel',(.271,4.515,1.539),(.944,5.92,1.536),30,1480,1256,.72)
camera('Meters',(.992,5.179,1.37),(1.267,5.91,1.306),38,1312,1384,.89)
camera('Chute',(.15,-.239,1.404),(-.432,-1.318,.985),23,1072,1468,1.55)
camera('Service',(-.131,2.518,1.404),(.017,.091,1.192),24,1256,1432,1.45)
camera('Hatch',(.714,1.933,1.24),(-.002,.636,2.557),23,1368,1392,1.39)
camera('Latch',(-.201,.57,1.204),(-.58,.03,1.018),48,1280,1248,1.56)
camera('Button',(-.585,2.987,1.215),(-.963,3.06,1.14),55,1048,1328,1.38)
camera('Return',(.632,5.799,1.465),(-.174,3.732,1.297),23,1424,1320,1.2)
camera('Vent',(.251,5.799,1.557),(-1.719,4.863,1.652),22,1560,1350,1.39)
camera('Cross',(-1.494,4.712,1.603),(.71,5.712,1.421),23,1704,1344,1.1)
camera('WestDoor',(-.911,4.567,1.311),(-2.325,5.484,1.18),18.9,1384,1488,1.42)
camera('Stencil',(.237,2.733,1.433),(-.911,3.717,1.32),24,1392,1496,.86)
select_camera('Hall')
