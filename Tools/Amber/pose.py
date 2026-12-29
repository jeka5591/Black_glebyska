# Soft weight shift with a small turn of the head. All of the mesh generators
# output in model space so the hand, cuff edge and straps deform together.
def pose(a,head=False):
 xy=a.copy()
 x,y,z=xy.T
 w=np.clip((z-45)/760,0,1)
 w=w*w*(3-2*w)
 x+=w*8.15
 x+=np.clip((z-820)/550,0,1)*4.7
 z+=.0075*x*w
 y-=np.clip((z-820)/650,0,1)*8
 if head:
  u=np.clip((z-1420)/86,0,1)
  R=np.asarray(mathutils.Euler((.028,-.012,.077)).to_matrix())
  q=xy-[13.,0.,1517.]
  xy+=(q@R.T-q)*u[:,None]
  y-=u*13.4
 return xy
for section in list(sc.collection.children):
 for ob in section.objects:
  if ob.type!='MESH':continue
  vv=ob.data.vertices
  assert len(vv),ob.name
  a=np.zeros(len(vv)*3,dtype='f')
  vv.foreach_get('co',a)
  vv.foreach_set('co',(pose(a.reshape(-1,3)*1000,int(section.name[:2])<=3)*.001).astype('f').ravel())
  ob.data.update()
if 'study' not in args:
 thumb_target=P(pose(np.array([handctx['thumb_center_mm']],float))[0]*.001)
 thumb_dir=P(handctx['thumb_normal'])
