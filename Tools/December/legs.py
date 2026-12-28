# The legs are drafted from cuffs upward. Dimensions in millimetres.
def make_lower():
    import math
    from math import sin, cos, tanh, pi, exp, sqrt, copysign
    from mathutils import Vector
    def series(a,b,n):
        return [a+(b-a)*k/n for k in range(n+1)]
    def interp(tt,t):
        i=0
        while i<len(tt)-2 and tt[i+1][0]<t:
            i+=1
        l,r=tt[i:i+2]
        prev=tt[max(0,i-1)]
        post=tt[min(len(tt)-1,i+2)]
        h=r[0]-l[0]
        u=max(0,min(1,(t-l[0])/h))
        return [(l[j]+(r[j]-l[j])*u*u*(3-2*u)+u*(1-u)*h*((1-u)*(r[j]-prev[j])/(r[0]-prev[0])-u*(post[j]-l[j])/(post[0]-l[0]))) for j in range(1,len(l))]
    def soft(x):return exp(-x*x)
    def power(x,n):return copysign(abs(x)**n,x)
    def ring(n):return series(0,2*pi,n)[:-1]
    wool=mat('Denim • carbon','191a23',.78,0,.115,1520)
    thread=mat('Denim • binding','23242f',.73,0,.07,1810)
    inner=mat('Denim • inner lip','13131c',.86)
    nubuck=mat('Nubuck • sand','c3a484',.685,0,.1,2110)
    quarter=mat('Nubuck • wheat','b68f70',.63,0,.064,1860)
    suede=mat('Tongue • sienna','a77854',.7,0,.08,1820)
    trim=mat('Mudguard • carbon','4e4b50',.59,0,0,1350)
    outsole=mat('Tread • graphite','373439',.642,0,0,1480)
    collar=mat('Ankle support • inky blue','2b303c',.595,0,.067,1300)
    gum=mat('Midsole • ivory','b8a790',.61,0,0,1280)
    cord=mat('Boot lace • cocoa','53352a',.654,0,.084,2070)
    gloss=mat('Waxed cord • cinnamon','926045',.58,0,.064,1880)
    eye=mat('Eyelet • dark brass','70513e',.27,.68)
    stitch=mat('Waxed tan thread','d4bb9c',.64)
    for s in (-1,1):
        angle=.213*s-.034
        label='R' if s<0 else 'L'
        def foot(x,y,z):
            return Vector((s*104+x*cos(angle)-y*sin(angle),s*10.4-3+y*cos(angle)+x*sin(angle),z))
        # Left and right have distinct creases and asymmetric knee bends.
        # n, half width, depth radius, centre lateral, knee forward
        size=[(92,62,69,105,-4),(135,66.5,73,104,-4),(183,63,69,103,-3),(259,62,72,102,2),(351,65,75,97,-2),(420,66,73,96,-11),(491,69,78,94,-8),(551,79,85,91,2),(625,86,94,89,6),(732,91,100,86,6),(831,93,105,82,6)]
        def cloth(a,z,over=0):
            x0,y0=sin(a),-cos(a)
            wr,dp,cx,cy=interp(size,z)
            wr+=4.5*soft((z-325)/289)
            h=z+8*s*sin(2*a+.4)+5*sin(3*a+1.6*s+.022*z)
            h2=z+17*sin(2*a+1.3*s+.4)+11*s*sin(3*a-.009*z)
            w=1.48*sin(6*a+.016*z+s)+1.16*sin(10*a+.007*z+2.7*sin(.018*z+s))+.6*sin(14*a+.038*z)
            # Settled top folds over ankle and behind knee
            l=h+(.18*x0*s-.3*y0)*24
            w+=(-5.3*soft((l-136)/7)+5.2*soft((l-147)/10)-4.5*soft((l-168)/9)+4*soft((l-182)/12)-3.4*soft((l-199)/8)+1.9*soft((l-215)/15))*(.8+.2*sin(a+.5*s))
            w+=3.8*soft((h2-130)/7.6)*x0*x0+3.1*soft((h2-195)/15)*(.5+.5*sin(3*a+s))
            w+=(-4.3*soft((h2-411)/9.6)+4.8*soft((h2-424)/16)-3.8*soft((h2-449)/11.6)+2.5*soft((h2-471)/14))*max(.08,y0)
            w+=1.84*soft((h2-457)/24)-1.96*soft((h2-488)/15)-3*soft((h2-548)/18)*x0*x0
            w+=1.55*sin(a*8+z*.02)*soft((z-132)/46)+1.34*soft((x0+.067*sin(z*.014))/.106)
            w+=over
            za=z+(2.6*sin(a*3+2*s)+1.55*sin(6*a+.78*s)-8.6*y0+2.7*s)*soft((z-109)/34)
            return Vector((s*cx+(wr+w)*power(x0,.927),cy+s*(11.2-.01*z)+(dp+w*1.13)*power(y0,.923),za))
        levels=series(111,223,27)+series(237,360,7)+series(369,535,22)+series(552,827,14)
        aa=ring(46)
        rows=[[cloth(a,z) for a in aa] for z in levels]
        rows[:0]=[[cloth(a,z,d) for a in aa] for z,d in [(126,-6.7),(109,-5.7),(107,-3.6),(107,-.76),(109,0)]]
        grid('Straight jeans '+label,rows,wool,1)
        grid('Inside cuff '+label,[[cloth(a,126,-6.6) for a in aa],[cloth(a,144,-11) for a in aa]],inner,flip=True)
        for k in [-1,1]:
            for delta in [-.034,.034]:
                tube('Flat-fell '+label,[cloth(k*pi*.5-.031*s+delta+.071*sin(z*.008),z,.23) for z in levels],.625,thread,False,5)
        for z in [111.7,116.1]:
            tube('Trouser hem '+label,[cloth(a,z,.22) for a in aa],.54,thread,True,5)
        # Platform defined by an asymmetric last and an anatomical rolled toe.
        last=[(0,38,-2),(12,47,-2),(41,53.4,-1),(88,55,1),(129,53.1,1.5),(173,48.4,1),(218,49,0),(248,48,0),(266,44,0),(278,36,0),(283,27,0)]
        def last_xyz(u,t,offset=0):
            width,side=interp(last,t)
            x=(width+offset)*u+s*side
            y=t-211+13.2*u*u*soft(t/29)-10*u*u*soft((t-283)/23)-offset*cos(t*pi/283)
            return x,y
        def roll(t):
            return 9.2*soft(t/31)+3.3*soft((t-283)/21)+4.4*soft((t-169)/38)
        def tread(u,t,z,d=0):
            x,y=last_xyz(u,t,d)
            return foot(x,y,z+roll(t))
        ts=[0,5,12,22,34,46,57,71,86,99,113,128,144,157,172,186,202,217,232,245,256,266,274,279,283]
        across=series(-1,1,16)
        outline=[(u,0) for u in across]+[(1,t) for t in ts[1:]]+[(u,283) for u in across[-2::-1]]+[(-1,t) for t in ts[-2:0:-1]]
        for name,m,profile in [
            ('Graphite tread',outsole,[(3,.6),(4,2.1),(8,3.8),(10.2,3.68),(11,3.4)]),
            ('Cushion',gum,[(9,3.3),(10,4.27),(14,4.18),(15,3.6),(17.2,3.89),(26,3.35),(29.8,2.21),(31,1.35),(31,-1.9)]),
            ('Rubber rand',trim,[(29,-1.8),(29.4,1.54),(31,1.7),(36,1.27),(38.6,.6),(39,-1.45)])]:
            grid(name+' '+label,[[tread(u,t,z,d) for u,t in outline] for z,d in profile],m,caps=True)
        for k in [-1,1]:
            for t in [10,30,51,72,93,114,135,156,182,204,226,248,268]:
                rows=[]
                for z,ofs in [(.15,2),(1,3.2),(7.5,3.96),(9,3.5)]:
                    rows.append([tread(u*k,t+v,z,ofs) for u,v in [(0,-5),(.79,-8.4),(1,-7),(1,7.3),(.79,6),(0,9)]])
                grid('Tread lug '+label,rows,outsole,caps=True,flip=k<0)
        for z in [16.4,26.8]:
            tube('Sole bead '+label,[tread(u,t,z,3.93 if z<20 else 3.2) for u,t in outline],.81,gum,True,5)
        # A rounded upper drafted on sections across the instep.
        heights=[(0,37),(2,49),(7,58.4),(21,66),(49,70.7),(69,73.6),(84,77.4),(103,85),(127,99),(145,115),(168,136),(188,150),(215,152),(252,144),(272,131),(279,99),(282,66),(283,37)]
        def shell(a,t,p=0):
            hw=interp(heights,t)[0]
            sn,cs=sin(a),cos(a)
            u=power(sn,.8)
            x,y=last_xyz(u,t)
            x-=u*max(0,cs)*(.79+5.9*soft((t-155)/61))
            z=34.3+roll(t)+(hw-34.3-roll(t))*power(cs,.57)
            return foot(x+p*sn,y+p*(soft((t-283)/10)-soft(t/10)),z+p*cs)
        tt=[0,1,2.5,4,8,15,21,29,39,49,57,67,76,87,98,112,123,136,149,164,177,192,209,221,233,247,261,270,275,279,281,282,283]
        meridian=series(-pi/2,pi/2,28)
        grid('Hiker upper '+label,[[shell(a,t) for a in meridian] for t in tt],nubuck,1,False)
        def overlay(name,fn,m,nu=12,nv=11,flip=False):
            grid(name+' '+label,[[fn(u,v) for u in series(-1,1,nu)] for v in series(0,1,nv)],m,0,False,False,flip)
        def toe(u,v):
            angle=u*pi/2
            end=16+23*abs(u)**1.39+61*abs(u)**5
            return shell(angle,v*end,1.52)
        overlay('Suede toe cap',toe,trim,28,12)
        tube('Cap seam',[toe(u,1) for u in series(-1,1,36)],.72,trim,False,6)
        for k in [-1,1]:
            def knuckle(u,v):return shell(k*(.43+.139*v+(u+1)*.52),60+v*113+8*cos(2*u),.86)
            overlay('Quarter',knuckle,quarter,8,14,k<0)
            tube('Quarter seam',[knuckle(u,.02)for u in series(-1,1,14)],.52,stitch,False,5)
            def ankle(u,v):return shell(k*(.41+.55*(u+1)),165+v*85+5*u+6*sin(3*v),1.25)
            overlay('Ankle insert',ankle,collar,12,10,k<0)
            tube('Binding',[ankle(u,.06)for u in series(-1,1,13)],.7,trim,False,6)
            def heel(u,v):return shell(k*(.73+.417*(u+1)),215+v*67-9*u*(1-v),1.68)
            overlay('Heel cup',heel,quarter,10,12,k<0)
            tube('Heel piping',[heel(-1,v)for v in series(0,1,15)],.82,stitch,False,5)
        def tongue(u,v):
            return shell(u*(.516+.17*v),60+v*135-4*u*u,2.66+1.8*v+.38*sin(v*26))
        overlay('Padded tongue',tongue,suede,14,24)
        tube('Vamp seam',[tongue(u,0) for u in series(-1,1,19)],.86,quarter,False,6)
        for k in [-1,1]:
            def facing(u,v):return shell(k*(.252+.131*v+.183*(u+1)),61+v*120-1.6*u,5.3)
            overlay('Eye stay',facing,quarter,7,20,k<0)
            tube('Double welt',[facing(-1,v) for v in series(0,1,24)],1.26,nubuck,False,6)
            tube('Stay seam',[facing(.79,v) for v in series(0,1,24)],.50,stitch,False,5)
        # Cord follows the curve of the instep; alternating crossings with raised eyelets.
        def lace(q,t,h):return shell(q*(.371+.128*(t-61)/120),t,h)
        pairs=[70,85,100,115,130,145,160,176]
        for j,t in enumerate(pairs):
            for k in (-1,1):
                tube('Brass grommet',[lace(k+.132*sin(a),t+3.65*cos(a),6.1) for a in ring(13)],1.07,eye,True,6)
                if j>=len(pairs)-1:continue
                laces=[]
                for v in series(0,1,12):
                    q=k*(1-2*v)
                    yp=t+v*(pairs[j+1]-t)
                    height=5.28+(3.45+(k==1)*3.58)*max(0,sin(pi*v))**.35
                    laces.append(lace(q,yp,height))
                tube('Cross lace',laces,1.86,cord,False,7)
                tube('Lace highlight',[v+Vector((0,-.8,1.37)) for v in laces],.36,gloss,False,4)
        tube('Base lace',[lace(q,69,6.6+1.6*(1-q*q)) for q in series(-1,1,11)],1.95,cord,False,8)
        tube('Tongue binding',[tongue(u,.972) for u in series(-1,1,16)],1.6,quarter,False,7)
make_lower()
