"""One continuous quad skin per hand with a radial thumb branch and separate nail plates.
The coordinate w is measured in millimetres from the lower edge of the sleeve.
"""
import numpy as np
from math import sin, cos, atan2, exp, sqrt, pi
from collections import defaultdict

def _hand_set(mark):
    skin=mat('Hand • soft skin','d39a8b',.48,0,0,2070,.202)
    natural=mat('Nail • natural','dfac9c',.304,0,0,2450,.089,tex='amber_nail.png')
    if mark:
        thumb_mat=mat('Nail • right thumbnail','dcac9d',.264,0,0,2500,.073,tex='amber_mark.png')
    def edge_indices(nx,ny):
        return ([(i,0) for i in range(nx)]+[(nx,i) for i in range(ny)]+
                [(i,ny) for i in range(nx,0,-1)]+[(0,i) for i in range(ny,0,-1)])
    def norm(a):
        return a/max(np.linalg.norm(a),1.e-7)
    def fall(d):return exp(-d*d)
    def clamp(s):return min(1,max(0,s))
    def sample(knots,t):
        i=max(0,min(len(knots)-2,np.searchsorted(knots[:,0],t)-1))
        mi=max(i-1,0);mx=min(i+2,len(knots)-1)
        p0,p1=knots[i],knots[i+1];dt=p1[0]-p0[0]
        s=clamp((t-p0[0])/dt)
        d0=(p1-knots[mi])*dt/(p1[0]-knots[mi,0])
        d1=(knots[mx]-p0)*dt/(knots[mx,0]-p0[0])
        return ((1-s)**2*((1+2*s)*p0+s*d0)+s*s*((3-2*s)*p1-(1-s)*d1))[1:]
    def world(p,side):
        x,y,w=p
        a=.237+.037*side+.00131*w
        # The wrists turn a little toward the thigh.
        return np.array([side*(258+x*cos(a)-y*sin(a)-w*.025),-65+y*cos(a)+x*sin(a)-.116*w,798-w+.035*x])
    trapez=np.array([[-62,24,16,0],[-45,28,18,-1],[-29,26.8,16,.5],[-14,29.3,17,.6],
                [-3,33,16.9,.75],[11,35.8,16,.5],[28,37.9,14.2,-.25],[42,37.6,12.41,.2],
                [52,37,10.36,0]])
    for side in (-1,1):
        faces=[];vertices=[]
        def vertex(p):
            k=len(vertices);vertices.append(world(p,side));return k
        def bridge(a,b):
            for idx in range(len(a)):
                faces.append([a[idx-1],a[idx],b[idx],b[idx-1]])
        # Wrist and palm. Fingers share the transverse web at the distal edge.
        def base(i,j,w):
            halfspan,depth,drift=sample(trapez,w)
            a=i/16-1;b=j/3-1
            q=clamp((w-34)/18)
            y=drift+halfspan*a*sqrt(1-.136*b*b*(1-q))
            y+=q*(np.interp(i,[0,8,16,24,32],[-37.8,-18.45,.23,18.75,35.82])-halfspan*a)
            x=b*depth*sqrt(1-.607*a*a*(1-q))
            x+=fall((w-30)/36)*(2.2-4.1*a*a)
            if b<0:
                x+=b*(6.85*fall((a+.53)/.378)*fall((w-8)/28)+3.6*fall((a-.665)/.31)*fall((w-19)/27))
                x-=b*1.63*fall(a/.42)*fall((w-21)/18)
            if b>0:
                for k,spot in enumerate([-.763,-.24,.245,.744]):
                    x+=b*(1.22*fall((a-spot*(.76+.24*clamp((w+25)/57)))/.112)*fall((w-22)/29)+1.62*fall((a-spot)/.172)*fall((w-46)/7))
            x-=b*q*(1.12*abs(cos(i*pi/8))+.46*a)
            shift=q*(2.45*sin(pi*i/8)**2-7.9*max(a,0)**1.68-1.6*max(-a,0)**2 + (1.-b*b)*2.65 )
            return (x,y,w+shift)
        levels=[-61,-58,-51,-43,-35,-30,-28,-26,-20,-14,-7,-1,5,11,17,23,29,34,40,44,48,52]
        rim=edge_indices(32,6)
        radial=[(4-i,0)for i in range(5)]+[(0,i)for i in range(1,5)]
        nodes={}
        def node(i,j,w):
            key=(i,j,w)
            if key not in nodes:nodes[key]=vertex(base(i,j,w))
            return nodes[key]
        for lo,hi in zip(levels,levels[1:]):
            for k,ab in enumerate(rim):
                bc=rim[k-1]
                if -7<=lo and hi<=29 and ab in radial and bc in radial:continue
                faces.append([node(*ab,lo),node(*bc,lo),node(*bc,hi),node(*ab,hi)])
        # End closure inside the coat
        hub=vertex((0,0,-65))
        for k,r in enumerate(rim):
            faces.append([hub,node(*r,-61),node(*rim[k-1],-61)])
        digits=[]
        # (base, proximal, middle, distal, lateral motion, girth, bend at each stage)
        specs=[((-27.95,-.8,51),31,20.7,14.6,-2.14,9.42,(3,15,37)),
               ((-9.08,1.98,53),35.2,23.2,15.2,-.61,9.17,(6,21,43)),
               ((9.5,1.83,52),32,21.3,14.9,1.63,8.94,(9,25,48)),
               ((27.29,-1.03,47),25.9,16.9,12.5,2.1,7.88,(12,31,54))]
        outline=edge_indices(8,6)
        def band(old,fn,scale=1):
            ring=[]
            for i,j in outline:
                a=atan2((j-3)/3,(i-4)/4)
                p=fn(a)
                ring.append(vertex(p))
            bridge(old,ring)
            return ring
        def ellipsoid_end(old,center,normal,right,tangent,r):
            for theta in [.249,.539,.785,.99,1.233,1.42]:
                old=band(old,lambda t:center+tangent*(r*sin(theta))+(normal*cos(t)+right*sin(t))*r*cos(theta))
            k=vertex(center+tangent*r)
            faces.extend([[p,old[i-1],k]for i,p in enumerate(old)])
        for digit,((u,v,z),a,b,c,drift,r,ang) in enumerate(specs):
            p=np.array([v,u,z])
            bone=[p]
            for i,angle in enumerate(ang):
                rad=(angle+side*1.73)*pi/180
                bone.append(bone[-1]+[0,drift*(1-i*.355),0]+np.array([-sin(rad),0,cos(rad)])*(a,b,c)[i])
            knots=np.array([[0,*p,r],[a*.34,*(bone[0]*.66+bone[1]*.34),r*.977],
                [a*.71,*(bone[0]*.29+bone[1]*.71),r*.849],[a,*bone[1],r*.931],
                [a+b*.51,*(bone[1]*.49+bone[2]*.51),r*.786],[a+b,*bone[2],r*.83],
                [a+b+c*.56,*(bone[2]*.44+bone[3]*.56),r*.746],[a+b+c,*bone[3],r*.758]])
            old=[node(i+8*digit,j,52)for i,j in outline]
            for t in (6.2,8.1,a*.45,a*.66,a-4.33,a-2.8,a-2.03,a-1.2,a,a+.78,a+1.52,a+3.45,a+b*.47,a+b-3.1,a+b-1.7,a+b-.76,a+b,a+b+1.11,a+b+2.7,a+b+.43*c,a+b+.67*c,a+b+.82*c,a+b+c):
                rec=sample(knots,t);ctr=rec[:3];size=rec[3]
                tangent=norm((sample(knots,t+.51)-sample(knots,t-.51))[:3])
                n=norm(np.cross([0,1,0],tangent));right=np.cross(tangent,n)
                def ring(tau):
                    ny=cos(tau);nx=sin(tau)
                    k=(.54*fall((t-a+2.01)/.71)+.5*fall((t-a-.77)/.57)+.45*fall((t-a-b+.76)/.73))
                    inset=k*max(0,nx)**3
                    inset+=(.89*fall((t-a)/1.34)+.69*fall((t-a-b-.82)/1.11))*max(-nx,0)**2
                    return ctr+(right*ny+n*nx)*(size-inset)
                old=band(old,ring)
            ellipsoid_end(old,ctr,right,n,tangent,size)
            digits.append((ctr,n,right,tangent,size,c*.79,digit))
        # Radial branch. The nail rolls toward the camera as the thumb descends.
        old=[node(*radial[i],[-7,-1,5,11,17,23,29][j]) for i,j in outline]
        extra=side*1.02
        joints=np.array([[0,-13.4,-32.8,9,13.2],[10,-21.6,-40.2,15.2,12.5],[23,-27.1,-44.3,25.9,12.1],
                         [36,-31.1,-46,38.2,11.62],[45,-33,-47,47,10.52],
                         [53,-35,-47,55,11.06],[60,-36,-46.8,62,10.26],
                         [68,-37+extra,-46.8,70,9.53],[76,-37.4+extra,-46.4,78,9.21]])
        for t in (6.1,9.5,14,20,26,34,41,46,49,50.4,51.25,52.4,53.35,54.1,55.3,57,60,63,66,69,72,74,76):
            data=sample(joints,t);ctr=data[:3];size=data[3]
            tangent=norm((sample(joints,t+.87)-sample(joints,t-.87))[:3])
            rot=.833-.984*clamp((t-8)/54)
            n=np.array([sin(rot),-cos(rot),0]);n=norm(n-np.dot(tangent,n)*tangent)
            right=np.cross(tangent,n)
            def thumb(a):
                q=cos(a);h=sin(a)
                crease=.54*fall((t-51.2)/.77)+.31*fall((t-53.27)/.76)
                radius=size+1.39*h*fall((t-23)/16)-crease*max(0,q)**3
                return ctr+radius*(q*n+h*right)
            old=band(old,thumb)
        ellipsoid_end(old,ctr,n,right,tangent,size)
        digits.append((ctr,n,right,tangent,size,14.52,4))
        # Resolve all shared edge windings independently, including mirrored side.
        pool=defaultdict(list)
        for k,poly in enumerate(faces):
            for ia,ib in zip(poly,poly[1:]+poly[:1]):
                pool[min(ia,ib),max(ia,ib)].append((k,ia>ib))
        adjacency=defaultdict(list)
        for incidence in pool.values():
            assert len(incidence)==2
            (a,f),(b,g)=incidence
            adjacency[a].append((b,f==g));adjacency[b].append((a,f==g))
        flips={0:False};todo=[0]
        while todo:
            f=todo.pop()
            for adj,swap in adjacency[f]:
                if adj not in flips:
                    flips[adj]=flips[f]^swap;todo.append(adj)
        assert len(faces)==len(flips)
        vv=np.asarray(vertices)
        ff=[p[::-1] if flips[k] else p for k,p in enumerate(faces)]
        a,b,c=np.transpose(vv[np.array([p[:3]for p in ff])],(1,0,2))
        rev=np.sum(a*np.cross(b,c))<0
        tag='R' if side<0 else 'L'
        mesh('Relaxed hand '+tag,vv,ff,skin,1,flip=rev)
        for center,n,right,tang,radius,L,which in digits:
            plate=[];uv=[]
            for h in np.linspace(0,1,21):
                row=[]
                for x in np.linspace(-1,1,19):
                    width=(.719 if which==4 else .683)*radius
                    lateral=x*width*(1-.12*(2*h-1)**6)
                    along=(h-.72)*L+(1-2*h)*1.44*x*x
                    correction=(.062 if which==4 else -.002)
                    rad=radius-min(0,along)*correction
                    lift=sqrt(max(0,rad**2-lateral*lateral-max(0,along)**2))
                    lift+=.18+.16*(1-x*x)-.77*x**8-(1.14 if which==4 else .47)*(1-h)**8-.63*h**13
                    row.append(world(center+right*lateral+tang*along+n*lift,side));uv.append(((x+1)*.5,h))
                plate.append(row)
            plate=np.asarray(plate)
            is_right=(side<0 and which==4)
            grid('Thumbnail • R' if is_right else 'Nail '+tag+str(which),plate,thumb_mat if is_right and mark else natural,1,False,False,side>0,uv)
            if is_right:
                target=plate[10,9]
                outward=norm(np.cross(plate[10,12]-plate[10,6],plate[14,9]-plate[6,9]))
                if outward[1]>0:outward=-outward
    return target,outward
thumb_center_mm,thumb_normal=_hand_set(globals().get('include_mark',True))
