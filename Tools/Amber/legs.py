# Indigo school trousers and dark lace-up walking shoes.
# Units are millimetres. Home position is a relaxed, slightly staggered stance.
import math as m
import numpy as np

cloth=mat('Midnight • brushed twill','20283a',.754,0,.098,2140)
fold_mat=mat('Midnight • welts','192132',.71,0,.087,1880)
topstitch=mat('Midnight • blue thread','30384b',.72,0,.073)
insole=mat('Shoe • textile lining','11111a',.81,0,.14)
outsole=mat('Shoe • ground rubber','19191d',.606,0,0,1470)
pu=mat('Shoe • molded sole','2d2c31',.57,0,0,1180)
shell=mat('Shoe • charcoal upper','353438',.665,0,.09,2350)
armour=mat('Shoe • graphite panels','28282e',.534,0,.037,1570)
tape=mat('Shoe • scarlet loops','c42136',.58,0,.062,2210)
lace=mat('Shoe • black lace','191920',.643,0,.112,2090)
flecks=mat('Shoe • yarn glint','515159',.61,0,.057)
foil=mat('Shoe • silver woven tag','b8bcc1',.396,.23)

def bells(x): return m.exp(-x*x)
def ease(x):
    v=max(0,min(1,x))
    return v*v*(3-2*v)
def sp(x,n): return m.copysign(abs(x)**n,x)
def span(a,b,k):return [a+i*(b-a)/(k-1) for i in range(k)]
def turn(k):return span(0,m.tau,k+1)[:-1]

def trouser(side):
    # Short diagonal buckles run in opposite directions below each knee.
    fit=[
        (75,116,0,79,79),(111,114,1,77,80),(152,114,3,75,78),
        (254,111,8,73,81),(350,105,-1,74,82),(429,101,-14,76,83),
        (514,101,-10,79,87),(615,99,1,83,91),(730,95,5,92,98),
        (796,91,5,97,103),(862,90,4,94,105),(907,88,4,90,99)]
    column=np.array(fit).T
    hem=86+side*2.7
    # Warp the pattern before wrapping around the leg.
    def fabric(phi,h,allowance=0):
        inward=m.sin(phi)
        front=m.cos(phi)
        cx,cy,r,d=(float(np.interp(h,column[0],x)) for x in column[1:])
        b=h+15*side*inward+5*m.sin(phi*2.0+1.3*side)
        knee=h+24*side*inward+20*m.sin(phi*1.0-.5*side)
        phase=h*.012+side*.67
        ripple=.89*m.sin(7*phi+phase)+.63*m.sin(11*phi+.51*phase)
        ripple+=1.02*m.cos(5*phi-.008*h+.42*m.cos(3*phi+h*.025))
        # Long seams and a soft crease, interrupted where the cloth bunches.
        crease=3.0*bells((inward-.06*m.sin(h*.023))/.173)*front**2
        crease*=.37+.63*bells((h-270)/115)
        ripple+=crease+.75*m.cos(2*phi+phase)
        panel=b+13.5*m.sin(phi*2.0-1.6*side)
        ripple+=(5.8*bells((panel-121)/13)-4.5*bells((panel-140)/10)+3.6*bells((panel-163)/16))*(.67+.33*front)
        ripple+=(6.3*bells((b-105)/10)-4.8*bells((b-116)/8)+2.4*bells((b-129)/10))*(.5+.45*m.cos(3*phi))
        ripple-=5.4*bells((knee-411)/13)*(.53-.44*front)
        ripple+=4.74*bells((knee-429)/16)*(.59-.36*front)
        ripple-=3.9*bells((knee-454)/12)*(.76-.2*front)
        ripple+=2.9*bells((h-29*inward-485)/17)*(.5+.5*front)
        ripple+=3.82*m.cos(inward*4+side*.95)*bells((b-405)/78)
        ripple+=1.76*m.sin(3*phi-h*.034)*bells((h-585)/86)
        ripple+=allowance
        hx=side*cx+(r+ripple)*sp(inward,.907)+3.8*side*bells((h-390)/103)
        hy=cy-(d+ripple)*sp(front,.895)+side*(17*ease((738-h)/582)+1.2)
        hz=h+(-4.4*m.sin(3*phi)+4*side*inward+2*m.cos(6*phi))*bells((h-98)/42)
        hz+=22.8*max(0,front)**3*bells((h-86)/58)-7*max(0,-front)**2*bells((h-100)/45)
        return hx,hy,hz
    heights=[hem,hem+1.8,hem+6]+span(hem+11,186,22)+span(195,330,11)+span(341,542,26)+span(557,907,23)
    def row(h,w):return [fabric(a,h,w) for a in turn(48)]
    contour=[row(hem+13,-6),row(hem,-4.8),row(hem-1.5,-2.5)]+[row(h,0) for h in heights]
    grid('Indigo • trouser panel',contour,cloth)
    grid('Turned hem',[row(hem+13,-6),row(hem+26,-13),row(hem+30,-24)],fold_mat,flip=True)
    for k in (-1,1):
        for da in (-.021,.021):
            pts=[fabric(k*1.572+.054*m.sin(h*.013+side)+da,h,.34) for h in heights]
            tube('Inseam' if k!=side else 'Outseam',pts,.72 if da<0 else .54,fold_mat if da<0 else topstitch,False,5)
    tube('Blind hem',[fabric(a,hem+9,.55) for a in turn(58)],.45,topstitch,True,5)

# A stack of shaped horizontal sections follows the contours from toe to ankle.
# Each row sets foremost and rearmost Y, half widths at forefoot and heel,
# front and rear height. The forward arc rolls quickly over the toe box.
stations=np.array([
    [-215,75,56.5,50,37,29],[-213,75.4,56.4,50.4,48,38],
    [-209,75.5,55.8,50.4,55.6,45],[-199,75.4,55,50.4,61.6,51],
    [-183,75.2,54.3,50.2,65.1,56],[-166,74.9,53,50.3,68.1,61],
    [-150,74,51.2,50.1,72,65],[-135,73,49.5,49.7,77,68],
    [-119,72,48.2,49.4,84,72],[-104,70,46.6,48.7,93,76],
    [-90,68,46.3,48.5,103,81],[-77,67,46.2,48.2,114,87],
    [-67,65,46,48,125,94],[-61,63,45.4,47.3,134,103],
    [-57,59,43,45.4,138,111],[-54,55,40,42,138,115],
    [-53,53,38,39,133,110],[-52,51,36,37,111,95]],float)
def section(k):
    j=max(0,min(len(stations)-2,int(k)))
    t=k-j
    a,b=stations[j:j+2]
    c=stations[max(0,j-1)]
    d=stations[min(len(stations)-1,j+2)]
    return a+(b-a)*t*t*(3-2*t)+.5*t*(1-t)*((b-c)*(1-t)+(a-d)*t)

def walker(s):
    # Exterior edging and tread follow the same last as the uppers.
    yaw=.125*s+.026
    base=np.array([115*s,17*s+1,0])
    xaxis=np.array([m.cos(yaw),m.sin(yaw),0])
    yaxis=np.array([-m.sin(yaw),m.cos(yaw),0])
    up=np.array([0,0,1.0])
    def local(x,y,z):return base+x*xaxis+y*yaxis+z*up
    def shape(theta,station):
        y0,y1,w0,w1,z0,z1=section(station)
        sn=m.sin(theta)
        cs=m.cos(theta)
        t=(1-sp(cs,.706))*.5
        arch=4.2*bells((t-.615)/.148)*(1-ease(station/9))
        r=w1+(w0-w1)*ease((cs+.7)*.69)-arch*(1.13-.74*s*sn)
        px=r*sp(sn,.738)+s*(t-.5)*3.76
        py=y0+(y1-y0)*t
        pz=z1+(z0-z1)*ease((cs+.73)*.63)
        pz-=8.3*bells((t-.5)/.298)*ease((station-5.3)/8)
        return local(px,py,pz)
    def skin(a,k,depth=0):
        p=shape(a,k)
        if not depth:return p
        # The top of the instep and tongue must lift vertically, not just forward.
        v=shape(a+.004,k)-shape(a-.004,k)
        h=shape(a,k+.01)-shape(a,k-.01)
        n=np.cross(v,h)
        return p+n*(depth/max(.0001,np.linalg.norm(n)))
    def sole(a,z,protrusion):
        c=m.cos(a)
        sn=m.sin(a)
        t=(1-sp(c,.706))*.5

        shift=12.8*bells(t/.14)+4.2*bells((t-1)/.113)+4.2*bells((t-.628)/.122)
        p=shape(a,0)
        return p+(z+shift-p[2])*up+protrusion*(xaxis*sn-c*yaxis)
    for material,title,levels in [
        (outsole,'Gripping rubber',[(2,-1),(2.6,.41),(4.1,2.4),(8.2,3.8),(10,3.71),(10.6,2.4)]),
        (pu,'Sculpted midsole',[(9,2.45),(10,3.54),(12.3,4.14),(16,4.52),(19.8,4.4),(22.4,3.76),(24,3.38),(27,2.89),(30.7,1.74),(31.6,.4),(30,-2.4)])]:
        grid(title,[[sole(a,h,d) for a in turn(68)] for h,d in levels],material,caps=True)
    for elevation,offset in [(12,4.02),(22.7,3.53)]:
        tube('Mold edge',[sole(a,elevation,offset) for a in turn(79)],.56,outsole,True,5)
    # Segmented sole blocks, splayed at the toe and heel.
    for j in range(32):
        theta=m.tau*(j+.5)/32
        ang=.071+.008*m.cos(2*theta)
        rows=[]
        for z,grow in [(.05,.4),(.85,1.38),(5.4,2.9),(8.4,2.91)]:
            row=[]
            for offset,inward in [(-1,1),(.41,1),(1,.58),(1,-.38),(.64,-1),(-1,-1)]:
                p=sole(theta+ang*offset,z,grow)
                p+=((inward-1)*.5*21)*(xaxis*m.sin(theta)-yaxis*m.cos(theta))
                row.append(p)
            rows.append(row)
        grid('Staggered lug',rows,outsole,caps=True)
    grid('Charcoal • vamp',[[shape(a,0)-up*9 for a in turn(66)]]+[[shape(a,k) for a in turn(66)] for k in span(0,17,42)],shell)
    def surface(title,material,fn,columns,lines,reverse=False):
        grid(title,[[fn(x,y) for x in span(-1,1,columns)] for y in span(0,1,lines)],material,loop=False,flip=reverse)
    def guard(u,v):
        a=u*1.42
        k=(2.84+.42*m.cos(4*a)+.46*m.sin(3*a)*s)*(1-.91*abs(u)**3)
        return skin(a,v*k,1.41)
    surface('Rounded scuff guard',armour,guard,34,10)
    tube('Toe • stitch',[guard(u,.926) for u in span(-1,1,45)],.46,flecks,False,5)
    def tongue(u,v):return skin(u*(.422+.133*v),5.43+v*8.15-.33*u*u,2.24+.36*m.cos(12*v))
    surface('Tongue • foam core',insole,tongue,17,22)
    tube('Instep piping',[tongue(u,.012) for u in span(-1,1,17)],.93,armour,False,7)
    for k in [-1,1]:
        def quarter(u,v):
            angle=(.48+u*.16+.156*v)+.78*(1-v)**3+.16*(1-v)
            return skin(k*angle,.07+v*(12.42-u*.68),1.44)
        surface('Oblique lace reinforcement',armour,quarter,8,24,k<0)
        tube('Quarter • edge',[quarter(.89,v) for v in span(0,1,27)],.69,lace,False,5)
        def stay(u,v):
            angle=1.35+.44*u+.96*(1-v)
            return skin(k*angle,.27+v*(12.8+1.3*u),1.21)
        surface('Heel • stabilization wing',armour,stay,12,23,k<0)
        tube('Heel • topstitch',[stay(.87,v) for v in span(.045,1,32)],.54,flecks,False,5)
        for t in (6.22,7.65,9.12,10.48,11.92):
            # Folded textile guides with a contrasting visible tip.
            a0=.309+.011*(t-5)
            def loop_point(u,v):
                return skin(k*(a0+.295*v),t+.267*u-.284*v,1.58+3.33*bells(v/.39))
            surface('Scarlet webbing',tape,loop_point,4,7,k>0)
            tube('Folded loop',[loop_point(u,.03) for u in span(-1,1,6)],1.26,tape,False,6)
            tube('Box stitch',[loop_point(u,.864) for u in span(-1,1,5)],.53,armour,False,5)
    pairs=(6.22,7.65,9.12,10.48,11.92)
    for p,q in zip(pairs,pairs[1:]):
        for k in (-1,1):
            points=[]
            for x in span(0,1,16):
                t=p+(q-p)*x
                a=k*(1-2*x)*(.328+.011*(t-5))
                d=4.75+(1.77+(k+1)*1.8)*m.sin(m.pi*x)
                points.append(skin(a,t,d))
            tube('Round woven cord',points,2.03,lace,False,8)
            tube('Cord fleck',[pnt+1.66*up-.78*yaxis for pnt in points],.43,flecks,False,4)
    tube('Lower keeper',[skin(a,6.12,5.25) for a in span(-.344,.344,14)],1.96,lace,False,7)
    surface('Reflective detail',foil,lambda u,v:skin(u*.172,5.93+v*.204,7.5),9,3)
    # The rear strip joins the padded collar under the wide cuff.
    surface('Back tab',armour,lambda u,v:skin(m.pi+.132*u,.29+14.2*v,1.31),6,14)
    grid('Sock',[[local(r*m.sin(a),r*-1.11*m.cos(a)+1,h) for a in turn(26)] for r,h in [(39,64),(42,122),(39,203)]],insole,caps=True)
for sign in [-1,1]:
    trouser(sign)
    walker(sign)
