"""Generate nail pigments as base colour, leaving the studio reflection to the shader."""
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np
from pathlib import Path
rng=np.random.default_rng(349)
h,x=np.mgrid[1:0:512j,-1:1:512j]
def stain(radius):
 a=gaussian_filter(rng.standard_normal(h.shape),radius)
 return a/a.std()
def fill(coat,c,m):
 f=np.clip(m,0,1)[...,None]
 coat[:]=coat*(1-f)+np.array(c)*f
def sm(t): return np.clip(.5+t,0,1)**2*(3-2*np.clip(.5+t,0,1))
natural=np.ones((*h.shape,3))*[219,151,145]
fill(natural,[238,184,167],(.45+.12*x)*np.exp(-((h-.69)/.39)**2))
fill(natural,[172,91,88],.54*x**6+.23*np.exp(-h/.11))
fill(natural,[189,95,96],.051*stain(12))
wobble=.004*stain(3)+.008*stain(11)
for marked in [False,True]:
 a=natural.copy()
 if marked:
  # Diffuse subungual chroma, with uneven outer edge and pale lunula.
  top=.456+.037*np.sin(x*3.4)-.161*(x+.071)**2+.017*x+wobble
  fill(a,[148,66,79],.46*sm((top+.029-h)/.212))
  fill(a,[103,63,94],.79*sm((top-h)/.129))
  fill(a,[73,53,79],.68*sm((top-.046-h)/.111)*(.81+.18*np.sin(x*4.31)))
  fill(a,[116,92,139],.39*sm((top-h)/.084))
  curve=.19-.219*(x-.069)**2+.003*stain(13)
  fill(a,[176,174,197],.72*sm((curve+.027-h)/.091))
  fill(a,[201,197,208],.81*sm((curve-h)/.048))
  fill(a,[183,98,112],.48*np.abs(x)**6)
 else:
  fill(a,[233,182,174],.58*sm((.184-.216*x*x-h)/.047))
 fill(a,[188,117,112],.38*sm((.022-h)/.049))
 fill(a,[235,210,191],.89*sm((h-.925-.05*x*x-wobble*.51)/.053))
 a+=(.72*stain(.7)+.96*stain(4)+.74*np.sin(92*x+h)+.56*np.sin(176*x-1.6*h))[...,None]
 out=Path(__file__).parent/('amber_mark.png' if marked else 'amber_nail.png')
 Image.fromarray(np.uint8(a.clip(0,255))).save(out,optimize=True)
