# Slight forward lean and weight on one foot
for o in sc.objects:
 if o.type!='MESH':continue
 group_id=int(o.users_collection[0].name[:2])
 data=o.data
 pts=np.empty(len(data.vertices)*3,np.float32);data.vertices.foreach_get('co',pts)
 pts=pts.reshape(-1,3)
 x,y,z=pts.T
 if group_id<=3:
  pivot=np.array([0.,-.015,1.51])
  rot=np.asarray(mathutils.Euler((.028,.018,.042)).to_matrix())
  pts[:]=(pts-pivot)@rot.T+pivot+[.024,-.009,-.0015]
 else:
  blend=np.clip((z-.17)/.7,0,1)
  shoulder=np.clip((1.521-z)/.362,0,1)
  hand=np.clip((1.33-z)/.46,0,1)*np.clip((abs(x)-.182)/.061,0,1)
  reach=np.where(x<0,-.021,.004)*hand
  vertical=-.0325*x*shoulder*blend-.015*hand
  if group_id==7:
   reach=0;vertical=0
   y+=.021*np.tanh(x*18)*(1-blend)
  y+=x*.092*blend-.016*np.clip((z-1.071)/.421,0,1)+reach
  z+=vertical
  x+=.024*np.clip((z-.035)/1.44,0,1)+np.where(x<0,-.007,.003)*hand
 data.vertices.foreach_set('co',pts.ravel());data.update()
