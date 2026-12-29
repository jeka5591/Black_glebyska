"""Printed schoolbag with three gussets, goal net and moulded soccer patch."""
from math import *
import numpy as np
cloth=mat('Bag / storm print','3f4148',.59,0,.22,1480,0,'pack_camo.png')
net=mat('Bag / goal print','515161',.535,0,.093,1090,0,'pack_net.png')
trim=mat('Bag / piping','181823',.413)
tape=mat('Bag / twill tape','25252e',.678,0,.15,1132)
slate=mat('Bag / lining','383844',.642,0,.16,1555)
accent=mat('Bag / welded detail','a8abb5',.47,.15)
zipmat=mat('Bag / gunmetal','73757f',.29,.77)
white=mat('Bag / retroreflective strips','e7edf4',.333,.15)
shellwhite=mat('Bag / pearl','e5e6e9',.48,.062,0,1241)
black=mat('Bag / charcoal','35343b',.42,.12,0,1363)
coal=mat('Bag / acetal','191921',.354,.08)
def sp(x,p=.64):
    return copysign(abs(x)**p,x)
def unit(v):
    return np.array(v)/max(np.linalg.norm(v),1e-8)
def bagpt(mode,a,y,w=0):
    # Three compartments share a curved silhouette with a flattened bottom.
    width,height,c=[(166,242,1027),(160,229,1022),(149,205,1003)][mode]
    r=sp(sin(a),.602)
    h=sp(cos(a),.695 if cos(a)>0 else .525)
    k=1.37*sin(7*a+.021*y)+.89*sin(13*a+.045*y)+.37*cos(25*a)+w
    return np.array([r*(width*(1-.07*h-.05*h**4)+k),y-13*h-4*r*r,c+h*(height+k)])
def loop(mode,y,w=0,n=96):
    return [bagpt(mode,a,y,w) for a in np.arange(n)*tau/n]
def gusset(mode,sections,part=cloth):
    count=88
    rows=[loop(mode,y,v,count) for y,v in sections]
    for row in rows:row.append(row[0])
    uv=[(i/count,(y-94)*.0024+mode*.071) for y,v in sections for i in range(count+1)] if part==cloth else None
    grid('Bag | expansion panel',rows,part,loop=False,uv=uv)
def cord(mode,y,w,r,m):
    tube('Bag | welting',loop(mode,y,w),r,m,loop=True,sides=6)
def zipper(mode,y,a0,a1):
    gusset(mode,[(y+d,w)for d,w in [(-14,-3),(-11,1),(-9,2),(-4,1),(0,.7),(5,1.1),(9,2),(11,1),(14,-2)]],tape)
    for d,w,r,m in [(-10,1.5,1.4,trim),(10,1.5,1.4,trim),(-2.2,2,1.55,coal),(2.2,2,1.55,coal),(0,2,.56,slate)]:
        cord(mode,y+d,w,r,m)
    for a in (a0,a1):
        p=bagpt(mode,a,y,4)
        normal=unit(bagpt(mode,a,y,8)-p)
        ball('Zip | slider',p,(4,6.6,10),zipmat)
        tube('Zip | wire loop',[p+normal*3+(0,dy,dz) for dy,dz in ((4,1),(5,-10),(3,-14),(-3,-14),(-4,-10),(-4,1))],1.28,zipmat,sides=6,sub=1)
        row=[]
        for d,w in [(-10,3.8),(-15,4.4),(-37,5),(-40,4.4),(-41,1)]:
            row.append([p+normal*(5-.135*d+2*cos(t))+(0,w*sin(t)-.114*d,d) for t in np.arange(10)*tau/10])
        grid('Zip | rubber grip',row,slate,caps=True)
gusset(0,[(129,-27),(136,-13),(142,-8),(156,-3),(171,0),(190,1),(217,0),(238,-1),(260,-3),(271,-11),(276,-19)])
cord(0,166,0,2.1,trim)
zipper(0,204,-1.23,1.17)
gusset(1,[(238,-9),(247,-1),(260,0),(273,1.1),(285,0),(302,-3),(314,-8),(318,-15)])
zipper(1,274,-1.61,1.45)
gusset(2,[(288,-11),(293,-5),(304,-2),(324,0),(343,-2),(351,-6),(354,-9)])
zipper(2,322,-1.54,1.53)
cord(2,349,-4,2.58,trim)
# Close the back and the front. Rotate the print to read upright from behind.
for mode,y0,w,m in [(0,129,-26,tape),(1,317,-14,slate),(2,353,-8,net)]:
    rows=[];uv=[]
    for f in [1,.985,.94,.88,.79,.69,.59,.48,.37,.25,.13,.06,.008]:
        pts=loop(mode,y0,w,88)
        center=[1027,1022,1003][mode]
        layer=[]
        for x,y,z in pts:
            px=x*f;pz=center+(z-center)*f
            py=y0+(y-y0)*f+(1-f*f)**.52*(10 if mode==2 else 1)
            layer.append([px,py,pz]);uv.append([.5-px/315,.5+(pz-center)/415])
        rows.append(layer)
    grid('Bag | printed face',rows,m,flip=mode==0,uv=uv if mode==2 else None)
# Elastic bottle pouches tucked under the zipper sliders.
for s in (-1,1):
    def pocket(t,h,b):
        cz=823+193*h+8*sin(pi*h)*cos(t*pi)-19*sin(t*pi/2)*h
        x=145+min(1,h*4)*11+28*(cos(t*pi*.5)**.77)*sin((.12+.55*h)*pi)-4*h**8
        return [s*(x+b+1.7*cos(16*t)*h),208+68*t,cz]
    for h0,h1,b,m in [(0,1,0,tape),(.79,1.01,2,trim),(.589,.72,1.7,white)]:
        grid('Side | bottle sleeve',[[pocket(t,h,b)for t in np.linspace(-1,1,32)] for h in np.linspace(h0,h1,11)],m,loop=False,flip=s<0)
    tube('Side | elastic',[pocket(t,1.01,2.6) for t in np.linspace(-1,1,32)],2.3,tape,sides=6)
    # Prism-shaped reflective tabs.
    p=bagpt(2,s*1.41,349,-6)
    grid('Side | reflective tab',[[p+(s*dx,dy,dz) for dx,dy in ((-12,9),(0,4),(1,-4))]for dz in (-8,8)],white,loop=False,flip=s>0)
# Moulded mini football. Truncate an icosahedron at 1/3 and project the
# 12 pentagons and 20 hexagons onto an elliptical, convex half-shell.
def football():
    phi=(1+sqrt(5))/2
    pts=np.array([np.roll([0,k,l*phi],j)for k in [-1,1]for l in [-1,1]for j in range(3)])
    dist=np.linalg.norm(pts[:,None,:]-pts,axis=2)
    adj=[np.where(abs(q-2)<1e-6)[0]for q in dist]
    tri=[(i,j,k)for i,nn in enumerate(adj)for j in nn for k in nn if i<j<k and k in adj[j]]
    ny=unit(pts[list(tri[0])].mean(0))
    nz=unit(pts[tri[0][0]]-np.dot(pts[tri[0][0]],ny)*ny)
    nx=np.cross(ny,nz)
    T=np.array([nx,ny,nz])
    tilt=mathutils.Euler((.045,1.71,-.061)).to_matrix()
    pts=pts@T.T@np.asarray(tilt).T
    center=np.array([2,368,918])
    ball('Football | rim',center,(99,24.3,99),trim)
    tube('Football | binding',[center+[99*cos(a),5,99*sin(a)]for a in np.arange(72)*tau/72],3.7,trim,True)
    def circle(group,m):
        vs=[unit((2*pts[a]+pts[b])/3)for a,b in group]
        c=unit(np.mean(vs,axis=0))
        if c[1]<-.44:return
        x=unit(vs[0]-c*np.dot(vs[0],c))
        z=np.cross(c,x)
        vs.sort(key=lambda t:atan2(np.dot(t,z),np.dot(t,x)))
        loop=[]
        for a,b in zip(vs,vs[1:]+vs[:1]):
            for u in [.025,.25,.5,.75,.975]:
                loop.append(unit(a+(b-a)*u))
        rows=[]
        for f,d in [(1,-2),(.982,.48),(.933,1.9),(.82,2.3),(.55,2.46),(.31,2.58),(.06,2.66)]:
            row=[]
            for t in loop:
                p=unit(c*(1-f)+t*f)
                pos=p*[97.7+d*.38,28.5+d,97.7+d]
                pos[1]-=pos[2]*.019
                row.append(pos+center)
            rows.append(row)
        grid('Football | panel',rows,m,caps=False)
        mesh('Football | centre',rows[-1],[list(range(len(rows[-1])))],m)
    for i,nn in enumerate(adj):circle([(i,j)for j in nn],black)
    for i,j,k in tri:circle([(i,j),(i,k),(k,i),(k,j),(j,k),(j,i)],shellwhite)
football()
# Raised oval patch carrying the small initials on the upper front.
def label():
    def patch(x,z,h=0):
        return (-x,356.3-.08*z+h,1132+z)
    rim=[(61*sp(sin(a),.83),24*sp(cos(a),.83))for a in np.arange(60)*tau/60]
    grid('Bag | badge',[[patch(x*f,z*f,h)for x,z in rim]for f,h in [(1,-5),(1,3),(.961,5),(.86,5.7),(.2,5.7)]],trim,caps=True,flip=True)
    tube('Badge | edging',[patch(x*.94,z*.94,5.1)for x,z in rim],1.45,accent,True)
    glyph={
    'D':[[(0,0),(0,1),(.52,1),(.73,.88),(.84,.72),(.84,.27),(.67,.07),(.5,0),(0,0)]],
    '.':[[(.1,0),(.1,.14)]],
    'P':[[(0,0),(0,1),(.63,1),(.79,.87),(.79,.58),(.63,.47),(0,.47)]],
    'A':[[(0,0),(.41,1),(.51,1),(.91,0)],[(.16,.33),(.76,.33)]],
    'T':[[(0,1),(.77,1)],[(.385,1),(.385,0)]],
    'R':[[(0,0),(0,1),(.55,1),(.74,.87),(.74,.59),(.56,.48),(0,.48)],[(.42,.48),(.82,0)]],
    'I':[[(0,0),(0,1)]],
    'C':[[ (.79,.8),(.59,.99),(.23,.99),(.03,.81),(.03,.19),(.23,.01),(.59,.01),(.79,.2)]]}
    x=-49
    for char in 'D.PATRICI':
        for line in glyph[char]:
            tube('Badge | embossed lettering',[patch(x+11*s,14*t-7,5.74)for s,t in line],1.15,accent,sides=6)
        x+=11*max(s for group in glyph[char]for s,t in group)+4.2
label()
# Handle, load tapes, and continuous padded shoulder wings. The coordinates
# interpolate width, twist and padding as the strap turns down past the ribs.
def fit(keys,t):
    i=min(len(keys)-2,max(0,int(t)))
    u=t-i
    a,b,c,d=[np.asarray(keys[max(0,min(i+j,len(keys)-1))],float)for j in (-1,0,1,2)]
    return b+u*.5*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-3*c+d-a)))
def fabric(label,rows,m,flip=False,width=.47,length=.82):
    uv=[(.037+width*j/(len(row)-1),.101+length*i/(len(rows)-1)) for i,row in enumerate(rows)for j in range(len(row))]
    grid(label,rows,m,loop=False,flip=flip,uv=uv)
grip=[(-72,163,1222),(-68,162,1276),(-58,160,1304),(-32,160,1318),(1,162,1322),(34,161,1317),(59,162,1305),(68,163,1275),(73,164,1222)]
def hold(t,a):
    c=fit(grip,t)
    v=unit(fit(grip,t+.001)-fit(grip,t-.001))
    return c+np.cross(v,[0,1,0])*sp(cos(a),.58)*8+[0,sp(sin(a),.64)*16,0]
fabric('Bag | grip',[[hold(t,a) for a in np.linspace(0,tau,13)]for t in np.linspace(0,8,36)],cloth,True,.23,.49)
tube('Bag | handle piping',[hold(t,pi*.5) for t in np.linspace(0,8,36)],1.5,trim,sides=6)
for s in (-1,1):
    tube('Bag | core attachment',[(s*75,126,1260),(s*67,139,1304),(s*30,152,1320),(0,157,1321)],6.5,tape,sides=7)
keys=[
 (86,168,1226,68,-.10,.09,7),(82,149,1275,67,-.18,.05,8),
 (92,134,1321,65,-.27,-.03,8),(106,116,1366,63,-.31,-.18,7.5),
 (112,86,1398,62,-.32,-.24,7.5),(114,53,1420,62,-.29,-.23,7.5),
 (118,12,1428,61,-.03,-.20,7.5),(119,-40,1423,61,.19,-.24,7.5),
 (122,-76,1407,61,.28,-.19,7.5),(125,-99,1385,61,.42,-.18,8),
 (126,-118,1344,60,.49,-.13,8),(127,-124,1304,59,.55,-.08,8),
 (128,-126,1251,57,.56,-.03,7.5),(131,-121,1206,56,.56,-.04,7),
 (134,-120,1161,55,.59,0,7),(137,-116,1119,53,.62,0,6),
 (143,-111,1088,48,.67,0,5),(147,-104,1063,40,.72,0,4),
 (154,-96,1042,31,.74,0,4),(160,-83,1023,28,.99,0,2),
 (178,-58,990,28,2.1,0,2),(190,-8,948,28,6,0,2),
 (185,49,912,28,-5,0,2),(168,94,880,28,-1.34,0,2),
 (139,132,854,28,-.75,0,2),(123,170,838,28,-.77,0,2)]
def sling(t,u,v,side):
    x,y,z,w,dy,dz,h=fit(keys,t)
    T=unit(fit(keys,t+.01)[:3]-fit(keys,t-.01)[:3])
    if t<19:W=np.array([1.,dy,dz])
    else:
        a=np.interp(t,[19,20,21,22,23,24,25],[.78,1.14,1.49,1.89,2.32,2.53,2.74])
        W=np.array([cos(a),sin(a),0])
    N=unit(np.cross(T,W));W=unit(np.cross(N,T))
    return ([x,y,z]+W*(w*.5*u)+N*(h*v))*[side,1,1]
for s in (-1,1):
    def pt(t,u,v):return sling(t,u,v,s)
    section=[(-1,.03),(-.98,.49),(-.88,.8),(-.67,.95),(-.33,.986),(0,1),(.33,.986),(.67,.95),(.88,.8),(.98,.49),(1,.03)]
    ts=np.linspace(0,18,73)
    fabric('Harness | padded face',[[pt(t,u,v)for u,v in section] for t in ts],cloth,s>0,.243,.883)
    grid('Harness | mesh backing',[[pt(t,u,-v) for u,v in section]for t in ts],slate,loop=False,flip=s<0)
    grid('Harness | narrow lower strap',[[pt(t,u,v)for u,v in [(-1,0),(-.91,.83),(0,1),(.91,.83),(1,0),(.91,-.83),(0,-1),(-.91,-.83)]]for t in np.linspace(17,25,45)],tape,caps=True,flip=s>0)
    for u in (-.96,.96):
        tube('Harness | padded welt',[pt(t,u,.46)for t in ts],2.65,trim,sides=6)
    grid('Harness | adjuster webbing',[[pt(t,u,v)for u,v in [(-.565,.99),(-.5,1.27),(-.28,1.27),(.28,1.27),(.5,1.27),(.565,.99)]]for t in np.linspace(9.7,17,28)],tape,loop=False,flip=s>0)
    if s<0:
        for t0,t1,v,m in [(9.11,9.96,1.25,trim),(9.26,9.83,1.5,white)]:
            grid('Harness | reflective patch',[[pt(t,u,v)for u in np.linspace(-.98,.98,9)]for t in np.linspace(t0,t1,7)],m,loop=False,flip=s>0)
    # D-rings and stabilising hardware.
    for t0 in [11.77,14.23]:
        ring=[pt(t0+d,u,1.58)for d,u in [(-.32,-.47),(-.32,.48),(-.26,.65),(.28,.65),(.33,.46),(.33,-.46),(.26,-.65),(-.25,-.65)]]
        tube('Harness | loop',ring,3.8,coal,True,7)
        tube('Harness | guide bar',[pt(t0,u,v)for u,v in ((-.62,1.66),(0,1.87),(.62,1.66))],4.3,slate,sides=7)
    ring=[pt(11.25+.275*sin(a),.47*cos(a),1.87+.28*cos(a))for a in np.arange(30)*tau/30]
    tube('Harness | steel ring',ring,2.45,zipmat,True,7)
# Chest belt and a short free end.
def belt(x):
    return np.array([x,-169+.00156*x*x,1242+12*(x/133)**2])
grid('Harness | sternum strap',[[belt(x)+(0,d,h)for d,h in ((-2,-14),(-3,-8),(-3,7),(-2,14),(1,14),(1,-14))]for x in np.linspace(-134,134,44)],tape,caps=True)
for h in (-11,11):
    tube('Harness | bound edge',[belt(x)+(0,-2.62,h)for x in np.linspace(-134,134,26)],.59,slate,sides=4)
def buckle(x,w,h,depth,m):
    grid('Harness | side release',[[belt(x+d)+(0,-depth*.62-depth*sp(cos(t),.4),h*sp(sin(t),.38)) for t in np.arange(24)*tau/24]for d in (-w,-w+.9,w-.9,w)],m,caps=True,flip=True)
buckle(12,31,16,6.6,coal)
buckle(13,16,17.4,8.35,trim)
buckle(10,9,3.1,9.3,slate)
grid('Harness | belt end',[[[x+d,y,z]for d in (-13,13)]for x,y,z in [(76,-158,1251),(80,-169,1231),(77,-174,1199),(66,-179,1152)]],tape,loop=False,flip=True)
