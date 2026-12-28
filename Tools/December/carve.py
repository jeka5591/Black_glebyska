"""Generate two independent implicit surfaces in mm. Requires VTK, NumPy, SciPy."""
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
import math
here=Path(__file__).parent
gridstep=.675
origin=(-57.,-65.,-95.)
u,v,z=np.ogrid[origin[0]:48:gridstep,origin[1]:39:gridstep,origin[2]:127:gridstep]
u,v,z=map(np.float32,(u,v,z))
X,Y,Z=[np.ravel(x) for x in (u,v,z)]
def unit(v):
 return v / np.linalg.norm(v)
def softmin(a,b,k):
 h=np.maximum(k-np.abs(a-b),0.)
 return np.minimum(a,b)-h*h*(.25/k)
def exp2(a):
 return np.exp(-a*a)
def implicit(sign):
 # u runs from thumb side to little finger; v points dorsally. z increases downwards.
 rr=PchipInterpolator([-92,-87,-69,-42,-23,-10,5,20,29,33,38],np.array([
  (2,1.8,2,.8),(25,16,2,.8),(29.5,20,1,1.1),(26,16.9,1,0),(27.5,16.5,.4,.7),(31.6,17,-.1,.4),
  (35,15.2,.1,.4),(36.7,13.3,-.6,.6),(36,10.8,-1,1),(29,7.2,-4,.3),(4,2,-7,.6)
 ]))(np.clip(z,-92,38)).astype('f')
 a,b,c,d=np.moveaxis(rr,-1,0)
 # The little finger starts further toward the wrist, with gentler rise over the metacarpals.
 padding=.75*exp2((z+15)/21)
 curvature=2.3*exp2((u+2)/26)-3.4*exp2((u-31)/16)-1.9*exp2((u+31)/12)
 y=v-d-curvature*exp2((z-19)/37)
 q=2.25+.51*exp2((z-20)/24)
 x=(u-c)/a
 knuckle_line=34-.0065*(u+10)**2
 field=((np.abs(y/b)**q+np.abs(x)**q)**(1/q)-1)*b
 field=np.maximum(field,np.maximum(z-knuckle_line,-89-z))
 field+=.6*exp2((z+33-.025*u)/1.45)*exp2((v+16)/9)
 # concave palmar surface
 field+=2.6*exp2((v+14)/8)*exp2((u+2)/19)*exp2((z-12)/23)
 field+=.49*exp2((v+14)/7)*exp2((z-15-.19*u-.009*u*u)/1.25)
 field+=.53*exp2((v+15)/10)*exp2((z-4+.29*u)/1.55)
 def ellipse(loc,r,k,slant=0):
  nonlocal field
  l,r0,h=loc
  rx,ry,rz=r
  f=(np.sqrt(((u-l-slant*(z-h))/rx)**2+((v-r0)/ry)**2+((z-h)/rz)**2)-1)*ry
  field=softmin(field,f,k)
 ellipse((-17,-9,-3),(16,12.4,28),6.2,-.33)
 ellipse((21,-8,3),(12,9.3,23),6,.18)
 ellipse((-23,1,-29),(7,10,12),2.75,.23)
 ellipse((22,.2,-29),(6.1,11,10),2.8,-.25)
 def sweep(start,end,ra,rb,k,scale=1):
  nonlocal field
  start=np.asarray(start,dtype=np.float32);end=np.asarray(end,dtype=np.float32)
  L=np.minimum(start,end)-max(ra,rb)-k-2;H=np.maximum(start,end)+max(ra,rb)+k+2
  i,j,g=[slice(*np.searchsorted(a,[b,c])) for a,b,c in zip((X,Y,Z),L,H)]
  ux=u[i]-start[0];vy=v[:,j]-start[1];zz=z[:,:,g]-start[2]
  d=end-start
  t=np.clip((ux*d[0]+vy*d[1]+zz*d[2])/(d@d),0,1)
  dist=np.sqrt(((ux-d[0]*t)/scale)**2+(vy-d[1]*t)**2+(zz-d[2]*t)**2)
  f=dist-(ra+(rb-ra)*t)
  field[i,j,g]=softmin(field[i,j,g],f,k)
 # Following the resting cascade. The two sides have slightly different finger flexion.
 nails=[]
 for digit,(x0,y0,z0,L1,L2,L3,first,bend,last,r0,splay) in enumerate((
   (-26.4,-.7,24,31,20.8,14,9,38,61,9.35,-1.7),
   (-7.15,2.1,26,34.4,23.5,14.4,12,43,72,9.28,-.48),
   (11.4,1.3,24,31.2,21.8,13.8,15,50,78,8.85,.21),
   (27.7,-1.95,19,25.9,16.6,12.3,18,53,81,7.6,1.6))):
  rise=2.65*sign
  base=np.array([x0,y0,z0])
  verts=[base]
  for h,ra in enumerate([first,bend,last]):
   theta=np.deg2rad(ra+rise)
   verts.append(verts[-1]+[splay*(1-h*.36),-[L1,L2,L3][h]*np.sin(theta),[L1,L2,L3][h]*np.cos(theta)])
  # Dorsal tendons merge gradually toward the wrist.
  for x0_,y0_ in [(x0,0)]:
   field-=1.4*exp2((u-x0_*(.72+.28*np.clip((z+38)/62,0,1)))/3.2)*exp2((z+2)/27)*exp2((v-12.5)/4.3)
  ellipse((x0*.95,y0+1.1,z0-.4),(r0*1.03,r0*1.04,12),3.7)
  p0,p1,p2,p3=verts
  # Proximal, intermediate and distal phalanges with subtly expanded interphalangeal joints.
  sweep(p0,.40*p0+.60*p1,r0,r0*.885,2.65)
  sweep(.40*p0+.60*p1,p1,r0*.878,r0*.973,1.65)
  sweep(p1,.41*p1+.59*p2,r0*.97,r0*.819,1.45)
  sweep(.41*p1+.59*p2,p2,r0*.812,r0*.85,1.5)
  sweep(p2,p3,.82*r0,.774*r0,1.29)
  T=unit(p3-p2);S=unit(np.cross(T,[-1.,0,0])*-1)
  normal=unit(S+[.12*(digit-1.42),0.,0.]); normal=unit(normal-T*np.dot(normal,T))
  nails.append((p3,T,normal,r0*.774,min(L3,12.3)*.95))
  # Finger folds orthogonal to the flexing digit.
  for h,joint in enumerate(verts[1:3]):
   tangent=unit(verts[h+2]-verts[h]);n=unit(np.cross(tangent,[-1.,0,0])*-1)
   i,j,g=[slice(*np.searchsorted(a,[b-15,b+15])) for a,b in zip((X,Y,Z),joint)]
   ux=u[i]-joint[0];vy=v[:,j]-joint[1];zz=z[:,:,g]-joint[2]
   f=ux*tangent[0]+vy*tangent[1]+zz*tangent[2]+.025*ux*ux
   cross=ux*n[0]+vy*n[1]+zz*n[2]
   field[i,j,g]+=(.54*exp2((f+.86)/.84)+.38*exp2((f-1.38)/.88))*exp2((cross-r0*.88)/3.9)*exp2(ux/6.62)
   field[i,j,g]+=.9*exp2((f+.44)/1.16)*exp2((cross+r0*.80)/4.5)
 # Thumb in opposition and fleshy first web space.
 a=np.array([-16.,-8.,-10.])
 b=np.array([-26.,-19.,12.])
 c=np.array([-34.,-31.4+sign*2,36.])
 d=np.array([-35.,-36.5+sign*2,54.7])
 sweep(a,b,13.5,12,6)
 sweep(b,b*.53+c*.47,12,10.55,3.8)
 sweep(b*.53+c*.47,c,10.3,10.46,2.23)
 sweep(c,d,9.73,8.77,2.12)
 sweep((-22,-8,4),(-28,-20,17),9.2,7.4,6.6)
 T=unit(d-c)
 N=unit(np.array([-.91,-.35,.03]))
 N=unit(N-T*(N@T))
 nails.append((d,T,N,8.77,14.7))
 return gaussian_filter(field,.46),nails
def surface(field):
 im=vtk.vtkImageData();im.SetDimensions(*field.shape);im.SetOrigin(*origin);im.SetSpacing(*([gridstep]*3))
 im.GetPointData().SetScalars(numpy_to_vtk(np.asarray(field,'f').ravel(order='F'),deep=True))
 iso=vtk.vtkFlyingEdges3D();iso.SetInputData(im);iso.SetValue(0,0);iso.ComputeNormalsOff();iso.Update()
 keep=vtk.vtkPolyDataConnectivityFilter();keep.SetInputConnection(iso.GetOutputPort());keep.SetExtractionModeToLargestRegion();keep.Update()
 dec=vtk.vtkQuadricDecimation();dec.SetInputConnection(keep.GetOutputPort())
 dec.SetVolumePreservation(True);dec.SetTargetReduction(1-18200/keep.GetOutput().GetNumberOfCells());dec.Update()
 sm=vtk.vtkWindowedSincPolyDataFilter();sm.SetInputConnection(dec.GetOutputPort());sm.SetPassBand(.18);sm.SetNumberOfIterations(15);sm.NormalizeCoordinatesOn();sm.Update()
 md=sm.GetOutput()
 vv=vtk_to_numpy(md.GetPoints().GetData()).copy()
 ff=vtk_to_numpy(md.GetPolys().GetData()).copy().reshape(-1,4)[:,1:]
 print('count',len(vv),len(ff))
 return vv,ff
def fit_nail(center,t,n,r,L):
 # Nail embedded just below distal pad at the periphery, with small free edge.
 width=unit(np.cross(t,n));pts=[]
 for s in np.linspace(0,1,19):
  row=[]
  for a in np.linspace(-1,1,17):
   rad=r*.657*(1-.10*(2*s-1)**4)
   x=a*rad
   w=(s-.707)*L-.96*a*a*(2*s-1)
   rr=r*(1-.062*min(w,0)/r)
   rise=np.sqrt(max(0,rr*rr-x*x-.96*max(w,0)**2))
   row.append(center+t*w+width*x+n*(rise+.22+.19*(1-a*a)-.41*a**6-.59*(1-s)**6))
  pts.append(row)
 return np.array(pts)
def rotate(v,side):
 u,w,z=np.moveaxis(v,-1,0)
 theta=np.radians(11.9+side*2.7+.036*z)
 X=261+w*np.cos(theta)-u*np.sin(theta)-.022*z
 Y=-47+u*np.cos(theta)+w*np.sin(theta)-.105*z
 Z=805-z+.11*w-.019*u
 return np.stack((side*X,Y,Z),axis=-1).astype('f')
def generate():
 stash={}
 for sign,label in [(-1,'r'),(1,'l')]:
  result,nails=implicit(sign)
  v,f=surface(result)
  v=rotate(v,sign)
  A,B,C=np.moveaxis(v[f],1,0)
  V=np.sum(A*np.cross(B,C))/6
  if V < 0: f=f[:,::-1]
  stash[label+'verts']=v;stash[label+'faces']=f.astype('i')
  stash[label+'nails']=np.stack([rotate(fit_nail(*data),sign) for data in nails])
  print(label,abs(V),v.min(0),v.max(0))
  e=np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1)
  counts=np.unique(e,axis=0,return_counts=True)[1]
  print('edges:',np.unique(counts,return_counts=True),'Euler',len(v)+len(f)-len(counts))
 np.savez_compressed(here/'hands_pair.npz',**stash)
if __name__=='__main__':generate()
