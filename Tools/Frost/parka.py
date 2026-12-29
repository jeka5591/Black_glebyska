"""Insulated winter parka. Surface dimensions are in millimetres."""
from math import *
import numpy as np
def profile(data,h):
    if h<=data[0][0]:return data[0][1:]
    if h>=data[-1][0]:return data[-1][1:]
    i=0
    while h>data[i+1][0]:i+=1
    a,b,c,d=[data[max(0,min(i+j,len(data)-1))] for j in (-1,0,1,2)]
    t=(h-b[0])/(c[0]-b[0])
    def slope(a,b,c,k):
        p=(b[k]-a[k])/max(.001,b[0]-a[0])
        q=(c[k]-b[k])/max(.001,c[0]-b[0])
        return (2*p*q)/(p+q) if p*q>0 else 0
    t1=t*(1-t)*(c[0]-b[0])
    f=t*t*(3-2*t)
    return [b[j]+f*(c[j]-b[j])+t1*((1-t)*slope(a,b,c,j)-t*slope(b,c,d,j))for j in range(1,len(a))]
def ga(u):return exp(-u*u) if -3<u<3 else 0
def clamp(u):return min(1,max(0,u))
def wrap(t):return (t+pi)%(2*pi)-pi
shell=[(544,174,128,3),(551,185,142,3),(582,190,147,4),(636,194,149,4),(731,198,150,4),
 (845,192,147,4),(971,185,143,3),(1041,184,145,3),(1124,190,146,1),
 (1234,195,146,0),(1306,199,139,0),(1350,196,129,0),(1380,183,116,0),
 (1400,169,96,0),(1411,144,82,0),(1417,119,78,0),(1434,86,67,0),(1441,46,46,-7)]
joins=[635,776,917,1052,1188,1303]
def trunk(z,t,offset=0):
    a,d,y=profile(shell,z)
    s,c=sin(t),cos(t)
    h=z
    x=s*a
    q=abs(wrap(t))
    taper=clamp((1420-z)/52)
    # compression bands on the lower baffles
    r=0.
    for i,k in enumerate(joins):
        dist=z-k
        r-=(6.3*ga(dist/9)+3.6*ga(dist/32))*(.8+.2*sin(t*4+.84*i))
    r+=taper*(sin(4*t+z*.01)+.9*sin(9*t-z*.017)+.72*sin(16*t-.006*z))
    # vertical wrinkles
    for theta,z0,span,w,amp,skew in [(-.39,1240,100,.07,5,.0012),(.46,1210,80,.063,5.3,-.001),
        (-.53,1014,118,.076,4.2,-.00068),(.73,968,72,.086,6.1,.0012),
        (-.64,762,105,.085,6.5,.001),(.87,752,109,.075,5,.00052),
        (-.33,661,69,.055,5,-.0011),(1.2,1100,150,.097,6,.00024),
        (-1.33,1091,131,.076,5.5,-.0006),(2.65,809,96,.058,4,.0011),
        (2.24,750,128,.071,7,.00033),(-2.51,687,120,.071,6.1,.00091)]:
        u=(z-z0)/span
        if abs(u)>2.7:continue
        v=(wrap(t-theta)-skew*(z-z0))/w
        r+=amp*ga(u)*(.58*ga(v-1.6)-ga(v))
    r-=6*ga((q-.77)/.19)*ga((z-1220)/165)
    r+=offset
    h+=taper*(2.45*sin(3*t-.011*z)+2.7*sin(6*t+.008*z)+1.4*cos(11*t+.014*z))
    h+=clamp((700-z)/143)*(11*s*s-5*c+6)
    return ((a+r)*s+2.35*sin(.015*z)*max(0,c)**3,y-(d*(1+.275*s*s)+r)*c,h)
# MATERIALS
face=mat('Parka / midnight nylon','21212B',.591,fuzz=.145,noise=1650)
trim=mat('Parka / facing','262632',.54,fuzz=.146,noise=1690)
sleeve=mat('Parka / soft shell','22222C',.568,fuzz=.143,noise=1520)
thread=mat('Parka / piping','14141D',.675,noise=1030)
thread2=mat('Parka / light thread','353540',.625)
inside=mat('Parka / lining','181A25',.477,fuzz=.093,noise=1210)
hood=mat('Parka / hood edge','2B2C38',.489,fuzz=.155,noise=1490)
silver=mat('Parka / nickel','A2A4AC',.265,metal=.81)
snap=mat('Parka / snap ring','C9CAD2',.322,metal=.65)
gun=mat('Parka / dark brass','5D5C65',.392,metal=.765)
reflect=mat('Parka / reflex tape','D9DCE5',.416,metal=.24,fuzz=.146,noise=1620)
label=mat('Parka / patch','70717E',.694,fuzz=.131,noise=750)
def ticks(n):return [tau*i/n for i in range(n)]
def stops(anchors,pitch):
    pts=sorted(set(anchors))
    return [a+(b-a)*k/m for a,b in zip(pts,pts[1:]) for m in [ceil((b-a)/pitch)] for k in range(m)]+pts[-1:]
def patch(tag,f,h,w,material,flip=False):
    return grid(tag,[[f(x,y) for x in w]for y in h],material,loop=False,flip=flip)
def button(pos,r,m,normal=(0,-1,0),socket=False):
    n=P(normal).normalized()
    v=n.orthogonal().normalized()
    a=n.cross(v)
    def ring(t,k):
        return [P(pos)+r*(n*t+k*(v*cos(q)+a*sin(q)))for q in ticks(20)]
    grid('Parka / snap', [ring(t,k)for t,k in ((-.36,.82),(.04,.998),(.21,.98),(.32,.865),(.33,.56),(.27,.44))],m,caps=True)
    if socket:grid('Parka / socket', [ring(t,k)for t,k in ((.215,.45),(.289,.39))],thread,caps=True)
def shell_build():
    angles=ticks(128)
    landmarks=[544,545,548,553,561,1400,1410,1417,1434,1441]
    for h in joins:landmarks+=[h-19,h-9,h-4,h,h+4,h+9,h+19]
    levels=stops(landmarks,9.3)
    def ring(h,d=0):return [trunk(h,t,d)for t in angles]
    rows=[ring(551,-30),ring(546,-23),ring(544,-11),ring(544,-4)]
    rows+=[ring(z) for z in levels]
    grid('Parka / quilted body',rows,face,caps=True)
    for h in joins+[554]:
        tube('Parka / quilt seam',ring(h,.12),.574,thread,True,5)
    for side in (-1,1):
        # Reinforced side openings and press studs above the hem
        def rail(u,h):return trunk(h,side*(1.558+u*.099),1.46+1.93*max(0.,1-u*u))
        patch('Parka / side vent',rail,np.linspace(545,740,35),[-1,-.93,-.62,0,.62,.93,1],trim,side<0)
        tube('Parka / vent crease',[rail(-1,z)for z in np.linspace(545,737,30)],1.2,thread,sides=5)
        tube('Parka / side seam',[trunk(z,side*1.558,.16) for z in levels if 729<z<1250],.83,thread,sides=6)
        for h in [567,629,690]:button(rail(.17,h),5.3,silver,(side,0,0))
        v=P(rail(-.89,551))
        tube('Parka / hem ring',[v+P((2*side,7.53*cos(t),-5+8.32*sin(t)))for t in ticks(20)],1.95,gun,True,6)
    # Concealed zip with a lightly rippled placket.
    def overlap(u,z,d=0):
        k=profile(shell,z)[0]
        offset=8.6+1.6*cos(z*.041+u)+.96*sin(.085*z+u*2)-u*.64
        p=P(trunk(z,asin((u*33-10+4.5*sin(z*.014))/k),offset+d))
        p.z+=.73*sin(11*u+z*.098)+1.4*u*sin(z*.053)
        return p
    tape=stops([z for z in levels if z<1376]+[1376],7)
    ws=[(-1,-12),(-1.03,-5),(-1.014,-2),(-.95,0),(-.84,.22),(-.55,0),(0,0),(.62,0),(.94,0),(1,-1.7),(1,-8)]
    grid('Parka / wind flap',[[overlap(u,h,d)for u,d in ws]for h in tape],trim,caps=True)
    for u in (-.87,.84):
        tube('Parka / machine stitch',[overlap(u,h,.04)for h in tape],.675,thread2,sides=5)
    for z in [594,753,935,1103,1236]:
        button(overlap(.611,z),4.8,thread)
    # Angled hip pocket flaps, retaining loops and piping
    for side in (-1,1):
        def welt(u,h,d=0):
            t=.235+.738*u+.0045*h
            z=895-43*u-11*u*u+46*h
            return P(trunk(z,side*t,6.35+d+3.42*sin(pi*u)+1.75*cos(pi*h)-3.31*h))
        uvals=np.linspace(0,1,29)
        section=[(.026,-16),(-.02,-4.1),(0,-1),(.06,.3),(.28,0),(.6,0),(.89,0),(.99,-2),(1,-8)]
        grid('Parka / pocket flap',[[welt(u,h,d)for h,d in section] for u in uvals],trim,caps=True,flip=side>0)
        for h in (.09,.95):
            tube('Parka / pocket stitch',[welt(u,h,.33) for u in uvals],.68,thread,sides=5)
        tube('Parka / pocket slot',[welt(u,0,-3.4)for u in uvals],3.7,thread,sides=7)
        p=welt(.94,0,-2.31)
        e=P((side*.623,.784,0));n=P((side*.784,-.623,0));up=P((0,0,1))
        tube('Parka / zip catch',[p,p-up*8+n*4,p-up*15+n*6],2.65,gun,sides=8)
        tube('Parka / pocket ring',[p+n*5+up*(-19+9.85*sin(t))+e*(8.27*cos(t)) for t in ticks(22)],1.67,silver,True,7)
        # Reflective bands are limited to the front of the thighs
        def band(u,z):
            k=.279+.999*u
            return trunk(598+z-6*cos(u*pi)+2*cos(3*u*pi),k*side,1.3+.44*(1-u))
        patch('Parka / hem reflector',band,[-10,-9,0,9,10],np.linspace(0,1,32),reflect,side<0)
        for h in (-8.6,8.6):
            tube('Parka / edge thread',[band(u,h)for u in np.linspace(0.,1.,35)],.32,snap,sides=4)
    center=P(trunk(697,.487,3.8))
    # Small winter emblem on the front right panel
    for t in ticks(6):
        horiz=P((.931,.365,0));vert=P((0,0,1))
        a=horiz*cos(t)+vert*sin(t)
        b=horiz*sin(t)-vert*cos(t)
        tube('Parka / emblem', [center,center+a*10.4],1.86,reflect,sides=6)
        for s in (-1,1):tube('Parka / barb',[center+a*4.8,center+a*7.84+b*s*3.1],1.23,reflect,sides=6)
shell_build()

# Wrinkles around the bent elbow and unconstrained folded cuffs
arm_sections=[(740,245,-70,51,49),(747,245,-68,58,57),(770,248,-64,68,67),
 (817,252,-58,73,71),(870,251,-46,70,72),(902,251,-37,68,69),
 (968,250,-24,67,70),(1024,247,-12,70,76),(1087,246,-5,71,77),(1166,237,0,70,80),
 (1247,223,1,73,85),(1296,210,1,75,85),(1339,196,2,70,80),
 (1372,176,3,58,66),(1392,157,6,46,49),(1403,144,6,29,30),(1405,139,7,10,10)]
def arm(side):
    seams=[823,925,1031,1132,1245]
    wrinkles=[
        (.26,776,16,.91,4.6,6),(.88,785,18,.74,6,7.8),(1.54,780,-8,.71,5,5),
        (-.54,814,-6,.62,5.6,6),(.36,840,-14,.92,6,6.1),(.14,861,-23,1.3,5,5),
        (1.45,882,11,1.02,6.5,5.4),(1.93,837,-2,1.2,5.7,7.8),
        (.13,906,-12,.95,6.72,7.75),(.28,944,8,.95,5.1,7.7),
        (.02,956,-8,.75,6.3,6.8),(.2,980,21,.775,4.9,5.8),
        (1.92,951,-27,.87,6.92,5.3),(-1.69,846,18,1.43,5.6,4.3),
        (1.21,1055,18,.99,5,5.1),(-.31,1082,-17,.94,5.3,5.2),(1.61,1093,-15,1.25,8,4.3),
        (1.78,1137,30,.881,9,3.8),(2.89,1163,10,.88,7,6),
        (.28,1263,-20,.83,7,4.6),(-1.05,1232,19,.75,9.43,6.14),
        (2.91,851,-14,1.13,8,4.1),(3.05,959,-4,1.11,4.7,5.7),
        (-.87,989,15,.55,6.7,5.2)]
    def at(h,t,d=0):
        x,y,a,b=profile(arm_sections,h)
        c,s=cos(t),sin(t)
        o=clamp((h-740)/19)*clamp((1407-h)/104)
        r=1.5*sin(6*t+h*.025)+.72*sin(11*t+h*.065)+.71*sin(13*t-h*.033)
        for k in seams:
            dz=h-k
            r-=5.9*ga(dz/5.6)+3.6*ga(dz/19)
        for k,z,sl,l,w,bump in wrinkles:
            if abs(h-z)>68:continue
            u=wrap(t-k)
            if abs(u)>l*2.7:continue
            g=(h-z-sl*u-6*u*u-5*side*sin(2*t+z*.043))/w
            r+=bump*ga(u/l)*(.51*ga((g-1.6)*.73)-ga(g))
        z=h+clamp((1400-h)/127)*(4.83*sin(2*t-h*.016)+2.53*cos(4*t+h*.014+side)+3.64*cos(t+.002*h))
        z+=11.6*(1-clamp((h-740)/41))*cos(t+side*.4)
        r=r*o+d
        return P((side*(x+(a+r)*s),y-(b+r)*c,z))
    fields=[740,742,746,752,1392,1402,1405]
    for h in seams:fields+=[h-7,h-3,h,h+3,h+7]
    heights=stops(fields,5.2)
    angles=ticks(70)
    def row(z,d):return [at(z,t,d)for t in angles]
    rows=[row(775,-38),row(750,-18),row(741,-10),row(740,-4)]
    rows+=[row(z,0)for z in heights]
    grid('Parka / articulated sleeve',rows,sleeve,caps=True,flip=side<0)
    for h in seams+[747]:
        tube('Parka / sleeve seam',row(h,.37),.597,thread,True,5)
    tube('Parka / sleeve side seam',[at(h,-1.23,.47)for h in heights if h<1304],.754,thread,sides=5)
    # Front to side reflective bands
    theta=np.linspace(.345,1.933,31)
    patch('Parka / sleeve reflector',lambda t,z:at(1005+z,t,1.68),[-11,-10,-6,0,5,10,11],theta,reflect,side<0)
    for z in [995,1015]:
        tube('Parka / tape hem',[at(z,t,1.882) for t in theta],.255,silver,sides=4)
    if side==1:
        # Framed fabric patch on upper left arm with a tonal chevron pattern
        def applique(t,z,d=1.51):return at(1172+z,t+1.399,d)
        for width,height,depth,m in ((.656,14,1.65,label),(.597,10.6,2.1,trim)):
            patch('Parka / badge',lambda t,z:applique(t,z,depth),[-height,-height*.88,0,height*.88,height],np.linspace(-width,width,21),m)
        for s in [-1,1]:
            tube('Parka / badge border',[applique(t,s*12.69,1.89)for t in np.linspace(-.644,.642,23)],.39,thread2,sides=4)
        for j in range(7):
            t=-.463+.139*j
            tube('Parka / relief', [applique(t,-4,2.42),applique(t+.038,4,2.42),applique(t+.083,-2.5,2.42)],1,thread2,sides=4)
for side in [-1,1]:arm(side)

def neck():
    # A raised collar is fastened at the front by a double metal tab.
    ts=ticks(88)
    forms=[(1292,105,109,-10),(1310,119,124,-9),(1343,125,133,-9),
        (1379,124,134,-10),(1404,117,131,-10),(1408,113,128,-10),
        (1407,106,119,-10),(1384,100,111,-11),(1320,97,103,-9)]
    def collar(q):
        z,a,b,y=q
        return [((a+1.5*sin(t*9+.05*z))*sin(t),y-b*cos(t),z+18*(1-cos(t))+2.6*cos(3*t-.043*z))for t in ts]
    grid('Parka / collar',[collar(q)for q in forms],face,1,caps=True)
    tube('Parka / collar roll',collar(forms[4]),1.83,thread,True,7)
    def tab(t,u,d=0):
        x=-48+142*t
        z=1309+57*u+11*t+3.6*sin(3*t)
        y=-154+.00208*x*x-1.6*sin(pi*u)+4.2*cos(4.5*t)*cos(pi*u)
        return P((x,y-d,z))
    xs=[0,.011,.035,.075,.22,.38,.53,.69,.78,.85,.96,.99,1]
    section=[(0,-25),(-.012,-7),(0,-2),(.031,-.47),(.11,0),(.39,0),(.71,0),(.939,0),(.989,-1),(1,-4),(1,-19)]
    grid('Parka / double storm latch',[[tab(u,v,d)for v,d in section] for u in xs],trim,1,caps=True,flip=True)
    for h in (.081,.912):
        tube('Parka / top stitch',[tab(t,h,.241) for t in np.linspace(.016,.984,29)],.622,thread2,sides=5)
    for t in (.53,.835):
        button(tab(t,.51,1.08),8.28,snap,((t-.35)*.39,-1,.008),True)
neck()

def hood_build():
    # The field widens toward the rolled opening. On the front sides the
    # loops fold back into the collar, leaving the space around the ears open.
    def point(a,v,d=0):
        c,s=cos(a),sin(a)
        q=abs(a)/2.433
        factor=1-clamp((q-.775)/.225)
        ripple=sin(pi*v)
        x0=98+7*sin(a*4-.67)
        rx=x0+v*41+ripple*23
        ry=104+v*31+ripple*23
        z0=1366+31*sin(a)**2+15*ga(a/.65)-17*q**4
        top=1614-231*q**2.11+7.82*sin(a*2.35)-4.21*cos(a*3.1)
        z=z0+v*(top-z0)
        # a few gathered diagonal folds where the hood has slumped
        slack=5.8*sin(a*3.1-v*4.68)+2.22*sin(8*a+v*4.6)+1.85*cos(6*a-14*v)
        for t,h,k in ((1.38,.29,-.23),(1.01,.81,.27),(-1.72,.44,.27),(-1.35,.67,-.29),(.19,.62,.27),(-.21,.17,-.41)):
            u=(a-t)/.55
            r=(v-h-k*(a-t))/.102
            slack+=9.6*ga(u)*(.51*ga((r-1.52)*.87)-ga(r))
        r=slack*(.3+.64*ripple)+d*(.43+.57*factor)
        z+=2.54*sin(6*a+v*.99)+r*.14
        x=(rx+r)*s+2.42*cos(2*a+v)
        y=(ry+r)*c+(21+48*v)*factor-49*(s*s)*v
        return P((x,y,z))
    aa=np.linspace(-2.433,2.433,105)
    def strip(t,k):return [point(a,t,k) for a in aa]
    body=[strip(v,k)for v,k in [(.04,-19),(.018,-10),(0,-6),(0,-2)]]
    body+=[strip(v,0)for v in np.linspace(.015,.97,35)]
    body+=[strip(.99,-2),strip(1,-6),strip(.99,-12),strip(.942,-22)]
    grid('Parka / broad padded hood',body,face,loop=False,flip=True)
    lining=[strip(v,-23)for v in np.linspace(.94,.035,17)]
    grid('Parka / hood interior',lining,inside,loop=False,flip=True)
    # Back crown seam and binding along the exposed ends
    for s in (-1,1):
        a=s*.617
        tube('Parka / crown lockstitch',[point(a*(.77+.29*t),t,.43)for t in np.linspace(.085,.963,36)],.895,thread,sides=5)
        edge=0 if s<0 else -1
        tube('Parka / collar binding',[row[edge]for row in body+lining],3.71,trim,True,6)
    # Satin turnover on the narrow rim
    grid('Parka / hood facing',[strip(t,d)for t,d in ((.706,-.6),(.717,1.42),(.74,2.29),(.808,2.12),(.91,2.13),(.96,1.68),(.989,.09),(1,-4),(1,-10),(.972,-18),(.947,-23))],hood,loop=False,flip=True)
    tube('Parka / hood binding',strip(.971,-.3),2.31,trim,False,7)
hood_build()
