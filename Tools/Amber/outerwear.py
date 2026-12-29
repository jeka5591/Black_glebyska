"""Street outfit. Parametric shell, ribbing, binding, detachable school pack.
Dimensions in mm, front at -Y. Load into the shared mesh-builder namespace.
"""
from math import *
import numpy as np

_aw_shell=mat('A / graphite nylon','25252D',.545,fuzz=.14,noise=1270)
_aw_bind=mat('A / folded nylon','202028',.51,fuzz=.07,noise=1170)
_aw_rib=mat('A / knitted rib','1A1A22',.75,fuzz=.42,noise=900)
_aw_edge=mat('A / topstitch','34343C',.63,fuzz=.12)
_aw_black=mat('A / seam shade','0C0D13',.77)
_aw_zip=mat('A / graphite tooth','32323A',.425,metal=.32)
_aw_nickel=mat('A / black nickel','64636A',.36,metal=.69)
_aw_shirt=mat('A / off-white Oxford','ECE8DE',.7,fuzz=.3,noise=1250)

def _aw_fit(profile,z):
    # Uneven knot spacing, monotone cubic tangents at each station.
    if z<=profile[0][0]:return np.array(profile[0][1:],float)
    if z>=profile[-1][0]:return np.array(profile[-1][1:],float)
    j=1
    while profile[j][0]<z:j+=1
    a,b,c,d=[np.asarray(profile[k],float) for k in (max(0,j-2),j-1,j,min(j+1,len(profile)-1))]
    h=c[0]-b[0];u=(z-b[0])/h
    p,q,r=(b-a)/max(1e-6,b[0]-a[0]),(c-b)/h,(d-c)/max(1e-6,d[0]-c[0])
    def tangent(l,r):
        return np.divide(2*l*r,l+r,where=(l*r)>0,out=np.zeros_like(l))
    return (b+(c-b)*(3-2*u)*u*u+h*u*(1-u)*((1-u)*tangent(p,q)-u*tangent(q,r)))[1:]

def _aw_ramp(t):
    x=min(1.,max(0.,t))
    return x*x*(3-2*x)

def _aw_g(x):
    return exp(-x*x) if abs(x)<4 else 0.

def _aw_dart(x,h,path):
    # Irregular creases with a compressed valley and a raised lip.
    value=0.
    for a,z,slope,span,w,d,bow in path:
        t=(h-z)/span
        if abs(t)>2.35:continue
        u=(x-a-(h-z)*slope-bow*t*t)/w
        if abs(u)<5:
            value+=d*_aw_g(t)*(.58*_aw_g((u-1.42)*.84)-_aw_g(u))
    return value

def _aw_angle(x):return (x+pi)%tau-pi
def _aw_samp(n):return [tau*i/n for i in range(n)]
def _aw_knots(seq,pitch):
    return [float(z) for a,b in zip(seq,seq[1:]) for z in np.linspace(a,b,ceil((b-a)/pitch),endpoint=False)]+[seq[-1]]

def _aw_warp(z):return 2.85*sin(z*.014+.5)+1.4*cos(z*.024)-2.5*_aw_g((z-956)/97)
_aw_body=[
 (747,161,117,1),(765,173,128,2),(785,182,132,3),(803,202,143,3),(844,207,149,3),
 (944,198,146,2),(1060,193,142,4),(1184,196,143,3),(1265,205,141,1),
 (1323,214,129,-1),(1361,209,120,-2),(1396,185,112,-6),(1410,150,106,-9),
 (1427,112,97,-13),(1437,103,94,-13),(1474,102,93,-14),(1506,97,90,-15)]
_aw_front=[
 (-38,1176,-.33,91,9,4.6,-7),(-75,1149,-.35,152,11,6.1,-4),(-55,1078,-.52,64,7,3.8,5),
 (-89,928,-.33,75,8,7.2,-4),(-58,904,-.39,75,10,5.4,-5),(-31,867,-.25,74,7,4.9,3),
 (-123,868,-.02,85,11,6,-7),(-136,1093,-.17,121,13,6.1,-8),(-97,1287,.03,104,10,4.8,5),
 (33,1274,-.4,78,10,5.2,8),(74,1206,-.43,91,14,4.9,-6),(34,1178,-.18,89,8,4.6,1),
 (90,1040,-.12,117,14,3,-7),(32,1039,-.27,51,7,5.2,-5),(50,954,-.23,66,8,4.7,5),
 (53,875,-.53,79,10,5.3,-4),(90,863,.26,63,12,4,8),(126,833,-.18,65,8,5.3,1),
 (110,1337,.15,95,11,4.4,5),(-154,1312,-.01,123,15,4.6,1)]
_aw_joins=(927,1098,1272)
def _aw_trunk(t,h,k,offset=0):
    a,b,cy=k
    f=cos(t);s=sin(t);theta=_aw_angle(t)
    span=theta*184
    top=_aw_ramp((h-1420)/86)
    bulk=_aw_ramp((h-752)/47)*(1-_aw_ramp((h-1360)/58))
    side=abs(s)
    sign=1 if s>0 else -1
    # Quilting stays nearly flat over the chest. Long creases converge on the fastener.
    dart=_aw_dart(span,h,_aw_front) if f>0 else 0
    dart*= _aw_ramp((abs(span)-9)/26)
    dart+=1.55*sin(t*16+h*.011)*sin(t*3+h*.006)+.94*sin(21*t+.021*h)
    dart+=(2.3*sin(32*t+h*.023)+1.4*cos(44*t-.012*h))*_aw_g((h-804)/40)
    dart-=4*_aw_g((abs(theta)-1.65)/.04)
    dart-=3.9*_aw_g((abs(span)-137-.125*(h-912))/11)*_aw_g((h-928)/103)
    for z in _aw_joins:
        dz=h-z
        if abs(dz)<90:dart-=3.2*_aw_g(dz/5)+2.5*_aw_g(dz/31)
    dart-=8*_aw_g((abs(span)-134)/38)*_aw_g((h-1253)/170)
    dart=bulk*dart-4*_aw_g((h-1436)/6)-.9*_aw_g((h-785)/2)
    if h>1428:dart+=1.1*sin(8*t+.082*h)+1.8*cos(.15*h-5*t)
    z=h+bulk*(3.25*sin(2*t+.007*h)+2.6*sin(6*t-.004*h)+1.45*cos(10*t+.021*h))
    z+=(1-_aw_ramp((h-775)/140))*(16*sin(theta*.5)**2+15*side**2+1.7*sin(6*t))
    z-=top*(85*exp(-abs(theta)/.337)+2.2*sin(3*t))
    x=(a+dart+offset)*s+_aw_warp(h)*max(f,0)**3
    y=cy-f*(b*(1+.274*s*s)+dart+offset)
    return (x,y,z)

def _aw_garment():
    angles=_aw_samp(168)
    stations=[747,750,756,773,782,785,788,796]
    for h in _aw_joins:stations.extend([h-12,h-5,h-2,h,h+2,h+5,h+12])
    stations.extend([1361,1396,1410,1427,1433,1436,1439,1444,1484,1499,1503,1506])
    heights=_aw_knots(stations,9.3)
    def ring(h,extra=0):
        k=_aw_fit(_aw_body,h)
        return [_aw_trunk(t,h,k,extra) for t in angles]
    rows=[ring(747,-17),ring(747,-6)]+[ring(h) for h in heights]
    rows+=[ring(1506,-4),ring(1506,-11),ring(1503,-14),ring(1497,-16),ring(1450,-18),ring(1410,-21)]
    grid('A | baffled shell + stand collar',rows,_aw_shell,caps=True)
    for h in (*_aw_joins,785,1436,1502):
        pts=ring(h,.16)
        tube('A | recessed seam',pts,.56,_aw_black,loop=True,sides=4)
    for side in (-1,1):
        tube('A | shell side panel',[_aw_trunk(side*1.65,h,_aw_fit(_aw_body,h),.2)
            for h in np.linspace(780,1264,43)],.78,_aw_bind,sides=5)
    # Oxford turned collar, visible between the chin and the black stand.
    def oxrow(a,b,y,z,drop):
        return [(a*sin(t)+1,y-b*cos(t),z-drop*exp(-abs(_aw_angle(t+.022))/.33)+2*sin(t*3)) for t in _aw_samp(86)]
    ox=[oxrow(*entry) for entry in ((78,76,-16,1420,12),(86,83,-19,1467,46),
        (85,83,-20,1507,69),(83,81,-21,1511,70),(80,78,-22,1510,70),(77,74,-22,1505,68),(68,64,-25,1412,9))]
    grid('A | white shirt neckband',ox,_aw_shirt)
    # Central closure, separate tapes, chain and stop.
    zpath=[h for h in heights if h<1410]+[1410,1416,1421]
    def zippt(h,dx=0,d=0):
        x,y,z=_aw_trunk(0,h,_aw_fit(_aw_body,h))
        return (x+dx,y-d,z)
    grid('A | front tape',[[zippt(h,x,d) for x,d in ((-15,-2),(-14,1),(-11,2.4),(-4,2.6),(0,2.5),(4,2.6),(11,2.4),(14,1),(15,-2))] for h in zpath],_aw_rib,loop=False)
    grid('A | zip chain',[[zippt(h,x,d) for x,d in ((-4,2.5),(-3,4.5),(0,5),(3,4.5),(4,2.5))] for h in zpath],_aw_zip,loop=False)
    for side in (-1,1):
        tube('A | front binding',[zippt(h,side*12,2.1) for h in zpath],1.3,_aw_bind,sides=6)
        tube('A | plain stitch',[zippt(h,side*9,2.6) for h in zpath],.35,_aw_edge,sides=4)
    tube('A | lock stitch',[zippt(h,0,5.15) for h in zpath],.64,_aw_black,sides=4)
    teeth=[];faces=[]
    for i,h in enumerate(np.arange(752,1410,2.9)):
        x,y,z=zippt(h,d=5)
        for side in (-1,1):
            start=len(teeth);z+=1.35
            teeth+=[(x+side*u,y+v,z+w) for u,v,w in ((.1,-.38,-.6),(3.1,-.12,-.64),(3.1,-.12,.64),(.1,-.38,.6))]
            faces.append(tuple(range(start,start+4))[::side])
    mesh('A | zip teeth',teeth,faces,_aw_zip)
    x,y,z=zippt(1416,d=7)
    ball('A | slider',(x,y,z-4),(6.1,4,9),_aw_nickel)
    tube('A | bail',[(x,y-1,z),(x,y-8,z-3),(x,y-8,z-9),(x,y-1,z-12)],1.9,_aw_nickel,sub=1)
    _aw_tab('A | pull',(x,y-7,z-7),35,11,_aw_nickel)
    # Slanted hand welts, set into the fluff rather than laid flat.
    for s in (-1,1):
        hlist=np.linspace(820,1025,38)
        def welt(h,a,d):
            t=(137+.125*(h-912)+a)/184
            return _aw_trunk(s*t,h,_aw_fit(_aw_body,h),d)
        grid('A | pocket facing',[[welt(h,a,d) for a,d in ((-16,-3),(-14,1),(-9,6),(-2,8),(1,7),(2,2),(7,1),(9,2),(13,1),(14,-3))]
            for h in hlist],_aw_bind,loop=False,flip=s<0)
        tube('A | pocket opening',[welt(h,4,2.8) for h in hlist],2.65,_aw_black,sides=7)
        tube('A | welt edge',[welt(h,-6,7.5) for h in hlist],.48,_aw_edge,sides=4)

def _aw_tab(name,pos,height,w,material,across=(1,0,0),out=(0,-1,0)):
    rows=[]
    for f,r in ((0,.58),(.045,.89),(.18,.9),(.82,1),(.98,.95),(1,.76)):
        c=np.array(pos)+np.array([.086*f*height,0,-height*f])+np.array(out)*(f*height*.08)
        rows.append([c+np.array(across)*u*w*r+np.array(out)*v*r for u,v in
            ((-.5,0),(-.46,1),(.46,1),(.5,0),(.46,-1),(-.46,-1))])
    grid(name,rows,material,caps=True,flip=True)

_aw_arm=[
 (798,258,-65,44,43),(850,259,-57,46,46),(856,260,-56,49,49),(866,262,-54,65,66),
 (880,263,-51,70,71),(916,264,-44,69,72),(976,263,-28,69,74),(1022,261,-16,72,77),
 (1093,259,-2,77,83),(1164,252,4,75,82),(1250,238,4,76,85),(1306,223,2,75,83),
 (1336,212,1,73,78),(1360,201,1,64,69),(1380,193,-1,50,53),
 (1395,182,-3,27,34),(1400,175,-4,9,13)]

def _aw_armpt(s,t,h,k,offset=0):
    a,b,c,d=k
    f=cos(t);l=sin(t)
    ph=.9*s
    # Narrow folds gather inside the elbow. Eased shoulders and wrists.
    bend=_aw_ramp((h-854)/40)*(1-_aw_ramp((h-1295)/82))
    def pleat(mid,width,depth,ang,spread):
        gate=_aw_angle(t-ang)
        u=(h-mid)/width
        return _aw_g(gate/spread)*depth*(.59*_aw_g((u-1.6)*.8)-_aw_g(u))
    cut=pleat(1048+36*l+11*sin(2*t+ph)+6*s,9,12,.06,1.58)
    cut+=pleat(1096-33*l-9*f+8*s,11,11,.58,1.12)
    cut+=pleat(1129+8*l+16*cos(t+.45)+3*s,9,9,-.6,1.48)
    cut+=pleat(1016-26*l+4*cos(2*t)-8*s,13,9,1.8,1.09)
    cut+=pleat(972+34*l+9*f+11*s,8,7,.35,1.45)
    cut+=pleat(925-25*l+13*f+4*s,12,6,-.18,1.27)
    cut+=pleat(1182+23*cos(t)-17*l-7*s,11,6.5,2.38,1.33)
    cut+=pleat(1268-43*l+10*f+5*s,15,7,.06,1.39)
    cut+=pleat(1226+17*l+6*s,8,4.1,.19,1.25)
    cut+=pleat(1072+7*l+7*s,13,7.8,2.94,1.21)
    cut+=(1.2*sin(7*t+.012*h+ph)+1.4*cos(11*t+.029*h-ph))*sin(2*t-.009*h)
    cut+=(2.3*sin(13*t+h*.027)+1.1*cos(17*t-h*.048))*_aw_g((h-875)/37)
    cut*=bend
    cut-=2.2*_aw_g(_aw_angle(t+1.79)/.074)
    z=h+bend*(3.52*sin(2*t+.013*h)+1.93*cos(3*t-.008*h+ph)-4.5*sin(t-.007*h))
    for join in (1000,1170):
        cut-=4.2*_aw_g((h-join)/5)+2.4*_aw_g((h-join)/21)
    return (s*(a+(c+cut+offset)*l),b-(d+cut+offset)*f,z)

def _aw_sleeve(s):
    cuff=[]
    for h in (798,799,802,806,829,843,852,860,873):
        a,b,c,d=_aw_fit(_aw_arm,h)
        row=[]
        for j,t in enumerate(_aw_samp(138)):
            k=.79*cos(j*pi)+1.5*sin(5*t+.023*h)-2.5*_aw_g((h-798)/3)
            row.append((s*(a+(c+k)*sin(t)),b-(d+k)*cos(t),h+.75*sin(t*4)))
        cuff.append(row)
    grid('A | ribbed cuff',cuff,_aw_rib,flip=s<0,caps=True)
    heights=_aw_knots((855,857,861,866,879,990,995,998,1000,1002,1005,1012,1158,1165,1168,
        1170,1172,1176,1181,1317,1366,1380,1393,1398,1400),7)
    def row(h,d=0):
        k=_aw_fit(_aw_arm,h)
        return [_aw_armpt(s,t,h,k,d) for t in _aw_samp(73)]
    grid('A | shaped sleeve',[row(h) for h in heights],_aw_shell,flip=s<0,caps=True)
    for h in (859,1000,1170):
        tube('A | sleeve stitching',row(h,.05),.66,_aw_black,loop=True,sides=5)
    tube('A | inset seam',[_aw_armpt(s,-1.79,h,_aw_fit(_aw_arm,h),.25) for h in heights[:-8]],.71,_aw_bind,sides=5)

_aw_garment()
_aw_sleeve(-1)
_aw_sleeve(1)

def schoolbag():
    nylon=mat('A / pack twill','1C1E28',.675,fuzz=.26,noise=1030)
    lining=mat('A / reinforced pack trim','15161F',.735,fuzz=.17,noise=1150)
    web=mat('A / safety webbing','24262F',.775,fuzz=.37,noise=946)
    buckle=mat('A / acetal','191B21',.46)
    stitch=mat('A / red bar tack','972634',.63,fuzz=.28)
    red=mat('A / enamel','C21734',.32,metal=.12)
    ivory=mat('A / badge mark','F5EFE7',.36)
    nickel=mat('A / press trim','C3BEB6',.32,metal=.8)

    def backheight(x,z):return .093*(1050-z)-.00042*x*x
    def sp(x,p):return copysign(abs(x)**p,x)
    def section(t,w,h,y,center,irregular=1):
        cap=cos(t)
        x=w*sp(sin(t),.67 if cap<0 else .44)*(1+.09*cap)
        z=center-h*sp(cap,.76 if cap<0 else .47)
        # Main compartment bends forward at the top.
        y+=backheight(x,z)+irregular*(1.9*sin(9*t+z*.01)+1.2*sin(17*t+y*.021))
        return np.array([x,y,z])
    body=[(111,83,175,1040),(122,134,226,1041),(150,157,256,1041),
        (180,166,260,1041),(194,167,259,1041),(200,165,256,1041),(209,165,256,1041),
        (213,166,258,1041),(235,167,253,1037),(259,159,244,1030),(281,139,220,1028),(289,92,155,1020),(292,53,96,1020)]
    panel=[(245,125,179,1017),(268,142,201,1011),(282,144,210,1011),(293,139,208,1011),
        (302,138,206,1011),(314,137,202,1011),(331,129,196,1010),(343,114,186,1005),
        (350,88,150,1006),(354,54,104,1010),(355,24,52,1010)]
    def shape(spec,t):
        y,w,h,c=spec
        return section(t,w,h,y,c)
    for name,specs in (('A | school pack',body),('A | outer compartment',panel)):
        rows=[[shape(spec,t) for t in _aw_samp(66)] for spec in specs]
        grid(name,rows,nylon,sub=1,caps=True,flip=True)
        for j in (3,5):
            track=[shape(specs[j],t) for t in np.linspace(.92,tau-.92,90)]
            tube('A | arc trim',track,1.9 if j==3 else 2.4,lining,sides=6)
        chain=[shape(specs[4],t) for t in np.linspace(.94,tau-.94,90)]
        tube('A | coil',chain,2.1,_aw_zip,sides=7)
        for i,t in enumerate((1.52,4.99)):
            side=1-2*i
            p=shape(specs[4],t)+np.array([side*1,0,0])
            ball('A | bag slider',p,(4,6,9),_aw_nickel)
            _aw_tab('A | metal pull',p+np.array((side*6,0,1)),28,9,nickel,across=(0,side,0),out=(side,0,0))
            _aw_tab('A | rubber grip',p+np.array((side*7,0,-13)),23,10,buckle,across=(0,side,0),out=(side,0,0))

    # Deep front stash sleeve. Centre box pleat folds under a narrow bound rim.
    def pocket(u,v):
        x=u*(126-7*v)+8*(v-.5)
        z=833+v*235+(32*v+6)*u*u+.9*sin(u*9)
        y=365+backheight(x,z)-14*u*u-17*u**8-32*(1-v)**8+2*sin(8*u-2.5*v)
        y-=15*_aw_g((u-.17*v+.1)/.068)+5*_aw_g((u-.83)/.075)+5*_aw_g((u+.84)/.09)
        y+=6*_aw_g((u-.17*v+.19)/.09)
        return x,y,z
    us=np.linspace(-1,1,44)
    grid('A | expandable pocket',[[pocket(u,v) for u in us] for v in np.linspace(0,1,20)],nylon,loop=False,flip=True)
    for u in (-1,1):
        border=np.array([pocket(u,v) for v in np.linspace(0,1,24)])
        grid('A | side gusset',[[p,p+(u*4,-9,0),p+(-u*2,-36,0),p+(-u*4,-58,0)] for p in border],lining,loop=False,flip=u>0)
    rim=[]
    for v,dy in ((.81,-2),(.82,2),(.86,6),(.98,7),(1,4),(1,-2),(.97,-18),(.92,-25)):
        rim.append([np.array(pocket(u,v))+(0,dy,0) for u in us])
    grid('A | folded rim',rim,web,loop=False,flip=True)
    tube('A | pocket binding',rim[4],1.3,lining,sides=6)
    # Enamel shield and embossed cross.
    center=np.array([0,340.5,1140])
    def emblem(scale,depth):
        return [center+(scale*17*sp(sin(t),.78),depth+scale*4*cos(t),-scale*19*sp(cos(t),.84)) for t in _aw_samp(30)]
    grid('A | badge seat',[emblem(.95,-14),emblem(1.1,2),emblem(1,8),emblem(.9,9)],nickel,caps=True,flip=True)
    grid('A | crimson badge',[emblem(.9,8),emblem(.88,10),emblem(.69,11.2)],red,caps=True,flip=True)
    for w,h in ((10,3),(3,10)):
        grid('A | Swiss cross',[[center+(x,11.8-.21*z,z) for x in (-w,w)] for z in (-h,h)],ivory,loop=False,flip=True)

    def unit(v):return v/max(.0001,np.linalg.norm(v))
    # Centerline, strap width, tangent across the shoulder, and local padding.
    rail=[
        (81,157,1262,63,-.23,-.17,6),(86,139,1310,64,-.25,-.2,7),
        (95,123,1362,64,-.36,-.21,8),(107,102,1394,63,-.36,-.29,8),
        (116,65,1415,63,-.28,-.35,8),(120,16,1427,63,-.07,-.29,8),
        (123,-35,1425,62,.13,-.25,8),(125,-75,1413,61,.27,-.23,8),
        (128,-103,1392,60,.39,-.2,8),(132,-117,1352,59,.37,-.1,8),
        (135,-122,1301,58,.38,-.07,8),(139,-125,1243,57,.44,-.06,8),
        (144,-121,1206,55,.52,0,7),(148,-116,1168,50,.59,0,6),
        (152,-112,1143,43,.66,0,5),(157,-108,1135,29,.7,0,3),
        (163,-101,1102,26,.76,0,2),(178,-84,1050,26,1.1,0,2),
        (191,-61,1005,26,2,0,2),(198,-33,976,26,6,0,2),
        (201,24,941,26,7,0,2),(191,72,920,26,-2,0,2),
        (164,115,902,26,-.98,0,2),(126,156,887,26,-.5,0,2)]
    def path(t):
        j=min(len(rail)-2,max(0,int(t)))
        u=t-j
        a,b,c,d=[np.array(rail[k],float) for k in (max(0,j-1),j,j+1,min(j+2,len(rail)-1))]
        return b+u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))*.5
    def f(t,u,v):
        x,y,z,w,dy,dz,h=path(t)
        T=unit((path(t+.002)-path(t-.002))[:3])
        W=np.array([1.,dy,dz])
        if t>=19:
            # Turn continuously across the side seam.
            angle=np.interp(t,[19,20,21,22,23],[1.405,1.77,2.03,2.36,2.72])
            W=np.array([cos(angle),sin(angle),0])
        N=unit(np.cross(T,W))
        W=unit(np.cross(N,T))
        # Follow the compression of the jacket under the load of the bag.
        # Gentle inward bias along the normal at chest and waist level.
        press=np.interp(t,[0.,1.4,2.,3.2,4.2,7.5,8.,9.,10.,11.,12.,13.,14.,15.,16.2,17.,18.5,19.5,20.8,22.,23.],
                           [0.,5.,4.,0.,0.,0.,.8,5.2,6.1,7.3,9.,8.7,8.,9.,10.4,8.,6.9,3.,3.1,4.,0.])
        return np.array([x,y,z])+u*w*.5*W+(v*h-press)*N
    for side in (-1,1):
        def pt(t,u,v):return f(t,u,v)*[side,1,1]
        ts=np.linspace(0,len(rail)-1,97)
        section2=[(-1,0),(-.98,.5),(-.87,.82),(-.62,.94),(0,1),(.62,.94),(.87,.82),(.98,.5),(1,0),
            (.95,-.8),(.65,-1),(-.65,-1),(-.95,-.8)]
        grid('A | padded shoulder sling',[[pt(t,u,v) for u,v in section2] for t in ts],nylon,caps=True,flip=side>0)
        for u in (-.936,.936):
            tube('A | shoulder welt',[pt(t,u,.655) for t in ts[:64]],1.3,lining,sides=5)
        grid('A | webbing',[[pt(t,u,1.08) for u in (-.44,-.4,0,.4,.44)] for t in np.linspace(10.65,15.2,22)],web,loop=False,flip=side>0)
        for t in (1.33,10.96,11.33):
            tube('A | crimson bar tack',[pt(t,u,1.17) for u in (-.4,0,.4)],1.86,stitch,sides=6)
        # Compact curved ladder lock.
        border=[pt(t,u,1.5) for t,u in ((11.65,-.5),(11.65,.5),(11.71,.62),(12.47,.62),
            (12.52,.47),(12.52,-.47),(12.47,-.62),(11.72,-.62))]
        tube('A | ladder lock',border,3.8,buckle,loop=True,sides=8)
        tube('A | strap adjuster',[pt(12.04,u,v) for u,v in ((-.62,1.5),(0,1.83),(.62,1.5))],5,buckle,sides=8)
    arch=[(-80,154,1286),(-73,165,1317),(-53,176,1344),(-20,187,1355),(20,187,1355),(53,176,1344),(73,165,1317),(80,154,1286)]
    tube('A | haul grip',arch,[8,10,12,13,13,12,10,8],web,sub=1,sides=10)
    tube('A | hanging loop',[(-34,140,1280),(-29,134,1350),(0,121,1374),(29,134,1350),(34,140,1280)],5,lining,sub=1)
    for s in (-1,1):
        tube('A | grip seam',[(s*75,y,z) for y,z in ((155,1327),(166,1322),(176,1314))],2.2,stitch,sides=6)
