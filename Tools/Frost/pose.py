# Keep the soles grounded and turn towards the camera from the upper body.
for c in list(sc.collection.children):
 for ob in c.objects:
  if ob.type!='MESH':continue
  vv=ob.data.vertices
  assert len(vv)>0,ob.name
  xyz=np.zeros(len(vv)*3,dtype='f')
  vv.foreach_get('co',xyz)
  a=xyz.reshape(-1,3)
  x,y,z=a.T
  t=np.clip((z-.105)/.865,0,1)
  t=t*t*(3-2*t)
  x+=.008*t
  z+=x*.014*t
  if int(c.name[:2])<=2:
   v=np.clip((z-1.42)/.09,0,1)
   R=np.array(mathutils.Euler((.008,.033,.052)).to_matrix())
   pt=a-[.008,0,1.517]
   a+=(pt@R.T-pt)*v[:,None]
   y-=.012*v
  vv.foreach_set('co',xyz)
  ob.data.update()
