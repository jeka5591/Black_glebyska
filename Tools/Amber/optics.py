"""Light champagne wire rims and earpiece hooks, mm."""
gold=mat('Frames / brushed pale gold','ceac84',.254,.79)
shine=mat('Frames / polished edge','efd8b7',.18,.83)
rubber=mat('Frames / ear sleeve','544135',.394)
glass=mat('Lenses / clear','edf5fa',.094)
pad=mat('Frames / soft pads','e1c4a4',.39)
for m,t,a in ((glass,.79,.146),(pad,.3,.48)):
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Transmission Weight'].default_value=t
 bs.inputs['Alpha'].default_value=a
 bs.inputs['IOR'].default_value=1.36
 m.surface_render_method='BLENDED'
def lens(s,a,r=1.):
 x=34.9+r*28.5*cos(a)*(1+.036*sin(a))
 dz=r*26.75*sin(a)+.045*(x-34)
 return P((s*x,-121.4+.00223*x*x+.063*dz-.69*(1-r*r),1616.75+dz))
for s in [-1,1]:
 q=np.arange(80)*tau/80
 ring=[lens(s,a) for a in q]
 tube('Eyewire',ring,.729,gold,True,10)
 tube('Front bevel',[v-P((0,.587,0)) for v in ring],.183,shine,True,6)
 grid('Lens',[[lens(s,a,k) for a in q] for k in [.002,.19,.42,.67,.85,.987]],glass,0,True,False,s>0)
 ball('Lug',(s*64.2,-111,1623.8),(2.7,1.8,1.83),gold)
 tube('Temple',smooth([(s*x,y,z) for x,y,z in [(64,-111.5,1623.8),(67,-108,1624),(71,-79,1625.5),(75.2,-38,1627),(77,-19,1625)]]),1.16,gold,False,10)
 tube('Acetate tip',smooth([(s*x,y,z) for x,y,z in [(76,-31,1626),(77,-15,1625),(78,1,1609),(77,8,1594)]]),1.86,rubber,False,9)
 tube('Arm / pad',smooth([(s*x,y,z) for x,y,z in [(6.6,-121,1617),(8.2,-119.3,1614),(10,-114,1611),(10,-111,1609)]]),.533,shine)
 ball('Clear silicone',(s*10.4,-111.6,1609),(1.6,3.8,6.52),pad,(.14,-s*.293,.26*s))
tube('Bridge',smooth([(k,-121.4-1.6*(1-k*k/64),1624+2.6*(1-k*k/64))for k in range(-8,9,2)]),.935,shine,False,12)
