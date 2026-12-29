"""Loose school trousers and low, layered trainers. Units are millimetres."""
from math import *
import numpy as np
serge=mat('Trousers • deep ink twill','1C1C29',.776,fuzz=.257,noise=1900)
thread=mat('Trousers • lockstitch','29293A',.74,fuzz=.16)
piping=mat('Trousers • inseam','14141E',.8,fuzz=.17)
foam=mat('Trainers • moulded EVA','E4E2DB',.57,noise=1930)
tread=mat('Trainers • gum','B8B8B3',.78,noise=1200)
shell=mat('Trainers • white nappa','E5E5E4',.481,fuzz=.048,noise=1680)
meshcloth=mat('Trainers • spacer mesh','C6CBD3',.69,fuzz=.28,noise=880)
suede=mat('Trainers • powder navy nubuck','415673',.618,fuzz=.245,noise=1630)
soleblue=mat('Trainers • heel and trim','273951',.482,noise=1040)
stitch=mat('Trainers • double sewing','94A0AF',.695)
tape=mat('Trainers • knotted tape','F5F2ED',.712,fuzz=.298,noise=1950)
mint=mat('Trainers • mint webbing','B6CBBA',.549,fuzz=.195,noise=1090)
silver=mat('Trainers • glass beads','D6DEE5',.29,metal=.372)
def gauss(n): return exp(-n*n) if abs(n)<3.15 else 0
def fade(n): return max(0.,min(1.,n))
def smoothprofile(p,x):
    if x<=p[0][0]:return np.asarray(p[0][1:],float)
    if x>=p[-1][0]:return np.asarray(p[-1][1:],float)
    i=1
    while x>p[i][0]:i+=1
    a,b,c,d=[np.asarray(p[q],float) for q in (max(0,i-2),i-1,i,min(i+1,len(p)-1))]
    h=c[0]-b[0];u=(x-b[0])/h
    prev=(c-a)*h/(c[0]-a[0]);nex=(d-b)*h/(d[0]-b[0])
    return ((1-u)**2*((1+2*u)*b+u*prev)+u*u*((3-2*u)*c+(u-1)*nex))[1:]
def bound(a):return (a+pi)%tau-pi
def stages(keys,gap):
    return [x for a,b in zip(keys,keys[1:])for x in np.linspace(a,b,ceil((b-a)/gap),endpoint=False)]+[keys[-1]]

def build(side):
    twist=.395-.077*side
    ox=117-1.6*side
    oy=-3.-11.*side
    def xyz(x,y,z):
        return (side*(ox+x*cos(twist)-y*sin(twist)),oy+x*sin(twist)+y*cos(twist),z)
    # Fall of the cloth in the local leg frame. The front hem rides over the laces.
    profile=[
        (0,ox,oy-5,79,91),(27,ox+.2,oy-7,79,92),(48,ox+.6,oy-10,81,91),
        (77,ox+2.6,oy-9,79,88),(123,ox+.7,oy-3,73,84),(207,113,1,73,81),
        (305,105,-2,72,78),(385,101,-9,73,85),(442,99,-12,74,89),
        (508,95,-7,77,93),(600,91,-1,82,99),(685,86,3,87,105),(766,84,7,90,109)]
    # radius seam pinching / drag folds. tuple: direction, altitude, slope, span, thickness, depth.
    folds=[
        (-.31,24+side*2,22*side,1.24,8.4,8.5),(.9,47-side*8,-29*side,.97,9.3,6.2),
        (-.71,69+side*12,-34,.82,8.3,7.8),(1.05,98-side*15,51*side,.87,12.7,5.1),
        (2.35,37+8*side,29,.92,9.6,5.4),(-2.3,21,-12,1.08,7.4,7.1),
        (3.1,98+23*side,-34,.74,12,6.2),(-1.09,137+side*14,-31*side,.8,17,5.2),
        (.29,328+19*side,-43*side,1.07,15.2,3.8),(2.86,336+7*side,-37,.94,16,6.2),
        (-2.96,393+22*side,41,.82,20,7.6),(1.57,381+9*side,71,.7,27,3.7)]
    def seam(t,h,k,offset=0):
        center,cy,w,d=k
        n=fade(1-h/332)
        t1=t+.041*sin(h*.015+side)
        s,c=sin(t1),cos(t1)
        delta=bound(t)
        lift=27*gauss(delta/1.49)+4.25*sin(3*t+side*.7)+1.2*sin(5*t-.49)
        z=82+h+lift*n+side*2.7*n
        # These long, soft flutes widen toward the standing crease.
        r=1.96*sin(4*t+.009*h+side*.96)+1.88*sin(3*t-.005*h)
        r+=2.6*sin(6*t+.012*h+side*.5)*(.36+.67*n)+1.1*sin(9*t-.011*h)
        r+=3.8*gauss(bound(t+.091*sin(.031*h)+side*.115)/.165)
        r-=4.3*gauss(bound(t-.44-.0011*h)/.177)*gauss((h-208)/224)
        r-=2.2*gauss(bound(t+1.6)/.131)+1.9*gauss(bound(t-1.568)/.092)
        for t0,hh,skew,span,breadth,depth in folds:
            if abs(h-hh)>150:continue
            u=bound(t-t0)
            v=(h-hh-skew*u+9*u*u)/breadth
            if abs(v)>4:continue
            r+=depth*gauss(u/span)*(.79*gauss((v-1.55)*.834)-gauss(v))
        r+=offset+.72*gauss((h-12)/3)
        xx=(w+r)*s; yy=-(d+r)*c
        a=twist*(.35+.6*n)
        return (side*(center+xx*cos(a)-yy*sin(a)),cy+yy*cos(a)+xx*sin(a),z)
    def row(h,o):
        k=smoothprofile(profile,h)
        return [seam(t,h,k,o) for t in np.arange(60)*tau/60]
    levels=stages([0,2,6,11,13,16,23,36,53,76,108,130],5.3)+stages([138,256,309,357,388,412,532,621,766],10.7)
    cuffs=[row(h,o) for h,o in [(30,-8),(7,-6),(1,-4),(.18,-2)]]
    grid('Serge / softly broken leg',cuffs+[row(h,0) for h in levels],serge,flip=side<0,caps=True)
    tube('Serge / turned hem',row(11,.26),.64,thread,True,5)
    for t,col,radius in [(pi/2,piping,.91),(pi/2+.033,thread,.54),(-pi/2,piping,.65)]:
        tube('Serge / lapped seam',[seam(t,h,smoothprofile(profile,h),.24) for h in levels],radius,col,sides=5)
    # Mesh and leather upper built on a continuous shaped last.
    # (length, width, offset, welt, crown, toe spring)
    last=[
        (-193,1,-11,36.74,43.2,18),(-191,14,-11,37.7,48,16),(-185,26,-11,36,55,12),
        (-173,40,-9,32,63,7),(-151,51,-6,30,69,2),(-126,55.6,-4,28,72.7,.3),
        (-107,56.5,-1,28,76.4,.15),(-85,55,1.8,29,81.9,.15),(-61,52,3.1,30,96,1.2),
        (-36,48.4,3.7,34,118,3),(-17,46.6,3,35,131,5),(11,45.1,.1,37,138,3),
        (32,47.5,-2,38,132,.3),(60,48,-2.5,38,123,.1),(77,43,-3.3,39,114,.22),
        (89,33,-3.6,40,104,1),(96,21,-3.7,41,91,2),(99,12,-4,42,77,2.7),(100,1,-4,43,44,3)]
    def lastfit(y):return smoothprofile(last,y)
    def upper(y,t,lift=0,k=None):
        w,b,z,h,_=lastfit(y) if k is None else k
        x=(w+lift)*sin(t*pi/2)+b
        z+=(h-z)*max(0,cos(t*pi/2))**.798+lift*cos(t*pi/2)
        return xyz(x,y,z)
    rows=stages([p[0]for p in last],7.2)
    def ringupper(y):
        k=lastfit(y)
        return [upper(y,t,-1.34*gauss((y+175)/30),k) for t in np.linspace(-1,1,29)]
    grid('Runner / last',[ringupper(y) for y in rows],meshcloth,loop=False,flip=side<0)
    # The sole has a bevel, a pressed foxing, and a narrow darker contact strip.
    def band(z,pad):
        paths=[]
        for s in [1,-1]:
            for y in rows[::s]:
                w,b,hi,_,lo=lastfit(y)
                ly=(y+46)*(.999+pad*.0068)-46+2.35*gauss((y+193)/7.8)
                paths.append(xyz(b+s*w*(1+pad*.018),ly,max(.034,lo)+(hi-lo)*z))
        return paths
    grid('Runner / sculpted midsole',[band(z,pad)for z,pad in [(0,.45),(.12,1.95),(.24,3.1),(.4,3.91),(.63,3.67),(.73,3.43),(.79,2.59),(.825,3.23),(.94,2.38),(1,1.86),(1.018,-.41),(1.02,-1.34),(.947,-5.7)]],foam,caps=True,flip=side<0)
    grid('Runner / contact rubber',[band(z,pad) for z,pad in [(0,-.8),(.041,1.8),(.1,2.74),(.18,2.98)]],tread,caps=True,flip=side<0)
    tube('Runner / seam at welt',band(.91,2.74),.56,stitch,True,5)
    # A U-shaped blue suede panel surrounds the white toe mesh.
    def toe(t,u,h=1.46):
        edge=-163.+75.*abs(t)**3.65
        y=-192.95+(edge+192.95)*u
        k=lastfit(y)
        w,b,z,_h,_=k
        # The outer suede wraps over the nose and tucks into the foxing.
        push=gauss((y+190)/14)
        k[0]+=push*2.7
        k[2]-=push*3.1
        k[3]+=push*.48
        y-=push*3.48
        return upper(y,t,h,k)
    us=np.linspace(-1,1,41)
    grid('Runner / blue toe guard',[[toe(t,u,h)for t in us]for u,h in [(0,1.2),(.024,1.4),(.05,1.49),(.08,1.51),(.12,1.68),(.18,1.69),(.27,1.73),(.36,1.84),(.49,1.93),(.56,1.87),(.68,1.8),(.77,1.63),(.85,1.55),(.943,1.5),(1,1.37),(1.01,-.4)]],suede,loop=False,flip=side<0)
    # Turn the suede underneath the welt at the very front of the last.
    base=np.array([toe(t,0,1.2) for t in us])
    bottom=base.copy()
    bottom[:,2]=base[0,2]-.5
    def nose(h):
        curve=bottom*(1-h)+h*base
        curve[:,0]+=side*sin(twist)*.4*sin(h*pi)
        curve[:,1]-=cos(twist)*.4*sin(h*pi)
        return curve
    grid('Runner / closed toe return',[nose(h) for h in (0,.23,.7,1)],suede,loop=False,flip=side<0)
    for q,r in [(.927,.53),(.982,.45)]:
        tube('Runner / suede stitch',[toe(t,q,1.65) for t in us],r,stitch,sides=4)
    for s in [-1,1]:
        def patch(name,col,nodes,rangeU,depth):
            def row(p):
                y1,x1,y2,x2=p
                return [upper(y1+(y2-y1)*u,s*(x1+(x2-x1)*u),depth) for u in rangeU]
            grid(name,[row(p) for p in nodes],col,loop=False,flip=side*s<0)
        # Sidewall uppers, ankle plate and two broken diagonal inlays.
        patch('Runner / shoe quarter',shell,
          [(-131,.54,-126,.98),(-117,.475,-115,.98),(-97,.41,-96,.99),(-83,.371,-81,.998),(-60,.339,-57,.998),(-39,.311,-33,.995),(-11,.31,-7,.99),(13,.28,13,.992),(37,.23,34,.996),(65,.24,64,.99),(79,.21,77,.99),(89,.17,88,.986),(95,.14,93,.986),(99,.075,99,.99)],
          np.linspace(0,1,9),1.25)
        patch('Runner / angled inset',soleblue,
          [(-37,.39,-43,.78),(-30,.375,-37,.81),(-18,.344,-22,.81),(-12,.325,-20,.8)],np.linspace(0,1,7),2.42)
        patch('Runner / diagonal piping',silver,
          [(-32,.377,-38,.79),(-27,.366,-33,.802)],np.linspace(0,1,8),2.98)
        patch('Runner / angled heel webbing',soleblue,[(27,.22,46,.99),(36,.22,59,.99),(43,.22,64,.99)],np.linspace(0,1,8),2.13)
        patch('Runner / heel counter',shell,[(35,.26,58,.99),(55,.35,65,.99),(71,.34,70,.99),(82,.32,80,.99),(90,.31,89,.99),(95,.29,95,.99),(99,.11,99,.99)],np.linspace(0,1,8),2.92)
        patch('Runner / collar accent',mint,[(-80,.43,-84,.66),(-68,.44,-74,.77),(-57,.37,-65,.62)],np.linspace(0,1,6),2.)
        for t in [.635,.688]:
            tube('Runner / ankle piping',[upper(y,s*t,3.35)for y in (57,69,76,82,86,90,94,97,99)],2.55,soleblue,sides=6)
        for shift in [.035,.37]:
            tube('Runner / stitched facing',[upper(y,s*(t+shift),1.47)for y,t in [(-129,.54),(-118,.485),(-104,.429),(-96,.41),(-83,.371),(-60,.339),(-39,.311),(-18,.31)]],.54,stitch,sides=5)
    # Thin padded tongue lying beneath the eye stays.
    def tongue(y,t):
        return upper(y,t*(.29+.09*fade((-y-52)/65)),3.26-2.8*t*t)
    grid('Runner / padded tongue',[[tongue(y,t)for t in np.linspace(-1,1,14)] for y in np.linspace(-125,-23,18)],shell,loop=False,flip=side<0)
    # Crossed lacing over the instep. Every eyelet has a dark recess and bright rim.
    def eye(y):return .352+.104*fade((-y-63)/52)
    for s in (-1,1):
        for j in range(6):
            y=-116+14*j
            tube('Runner / punched eyelet',[upper(y+3.45*cos(a),s*(eye(y)+.049*sin(a)),2.35) for a in np.arange(10)*tau/10],1.01,stitch,True,5)
    def lace(a,b,s,lift):
        ctl=[]
        for f in np.linspace(0,1,17):
            y=a+(b-a)*f
            t=s*(1-2*f)*eye(y)
            ctl.append(upper(y,t,2.46+(lift-2.46)*sin(pi*f)**.57))
        tube('Runner / woven lace',ctl,2.82,tape,sides=8)
    lace(-116,-116,-1,6.56)
    for j in range(5):
        h=-116+14*j
        lace(h,h+14,1,7.5)
        lace(h,h+14,-1,11.38)
    # Toe box vents.
    dots=[];polys=[]
    for j,y in enumerate((-155,-147,-139,-131)):
        for t in range(-2-j//2,3+j//2):
            c=.071*(t+.5*(j%2))
            ix=len(dots)
            for a in np.arange(7)*tau/7:
                dots.append(upper(y+1.12*cos(a),c+.0136*sin(a),.31))
            polys.append(list(range(ix,ix+7))[::-side])
    mesh('Runner / perforations',dots,polys,stitch)
for side in (-1,1):build(side)
