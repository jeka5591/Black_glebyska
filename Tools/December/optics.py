# Soft trapezoid, narrow lower wire, satin silver reveal on upper edge.
resin=mat('Frames / midnight graphite','323544',.282,.48)
metal=mat('Frames / silver flanks','aca8a2',.271,.85)
rubber=mat('Frames / earpieces','221f22',.43,.04)
glass=mat('Lenses / antireflective coating','b3d3de',.105,.01)
node=glass.node_tree.nodes.get('Principled BSDF')
node.inputs['Alpha'].default_value=.063
node.inputs['Transmission Weight'].default_value=.86
node.inputs['IOR'].default_value=1.293
glass.surface_render_method='BLENDED'
profile=[(7.5,6.6),(11,12.85),(23,16.9),(37,17.4),(50,16.38),(61,14.4),(63,12.5),(62.2,6.7),(59.8,-6.8),(56.4,-17.1),(50,-20.3),(38,-21.6),(22,-20.4),(14,-17.4),(10,-10.6),(8.2,-2.4)]
for s in (-1,1):
 def arc(t,r=1,dy=0):
  a,b=cubic(profile[-2:]+profile+profile[:3],2+(t%16))
  x=34+(a-34)*r
  z=-1.98+(b+1.98)*r
  return P((s*x,-115.54+.00176*x*x+.014*z+dy,1621+z))
 ts=np.arange(128)*.125
 rows=[]
 for t in ts:
  p=arc(t);d=(arc(t,1.1)-p).normalized()
  width=.923+1.12*exp(-((t-4)/3.17)**4)+2.21*exp(-((t-5.67)/.98)**2)+1.08*exp(-(min(t,16-t)/1.23)**2)
  rows.append([p+d*(width*copysign(abs(cos(a))**.645,cos(a)))+P((0,1.76*copysign(abs(sin(a))**.61,sin(a)),0)) for a in np.arange(12)*pi/6])
 grid('Rim / graphite',rows+[rows[0]],resin,0,True,False,s<0)
 tube('Rim / satin edge',[arc(t,1.028,-1.62) for t in np.linspace(.24,6.28,50)],.48,metal,False,8)
 tube('Rim / fine inlay',[arc(t,1.007,-1.62) for t in np.linspace(6.6,15.72,74)],.197,metal)
 rows=[[arc(t,r,y-1.6*(1-r*r)) for t in ts] for r,y in [(.001,-.39),(.25,-.39),(.5,-.39),(.74,-.39),(.99,-.39),(.99,.52),(.74,.52),(.5,.52),(.25,.52),(.001,.52)]]
 lens=grid('Lens / coated optical glass',rows,glass,0,True,True,s<0)
 lens.visible_shadow=False
 def hook(x,y,z):return P((s*x,y,1621+z))
 tube('Hinge',smooth([hook(61,-109,11),hook(66,-108,10),hook(69,-107,10),hook(71,-102,10)]),2.46,resin,False,10,1)
 tube('Temple / satin alloy',smooth([hook(70,-106,10),hook(72,-95,9),hook(74,-74,7),hook(76,-52,4),hook(77,-42,2)]),1.67,metal,False,10,1)
 tube('Temple / ear grip',smooth([hook(75,-67,6),hook(77,-49,3),hook(78,-31,1),hook(79,-19,-2),hook(79,-12,-16),hook(77,-10,-22)]),2.32,rubber,False,10,1)
 ball('Hinge screw',hook(72,-104,10),(.66,1.21,1.32),metal)
 ball('Nose rest',hook(10,-109,-2),(1.65,4.12,5.15),metal,(0,.32*s,.02))
 tube('Nose guard',[hook(8,-117,2),hook(10,-113,-1),hook(11,-111,-2)],.97,metal)
tube('Bridge / arch',smooth([(-10,-115.58,1632),(-5,-115.76,1630.3),(0,-116.23,1630.46),(5,-115.76,1630.3),(10,-115.58,1632)]),2.355,resin,False,12,1)
tube('Bridge / polished edge',smooth([(-10,-116.89,1633.94),(0,-117.51,1632.28),(10,-116.89,1633.94)]),.439,metal,False,8,1)
