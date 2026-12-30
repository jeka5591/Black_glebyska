"""Both portals are sealed at the sill, centre joint, head and side pockets."""
group('02 · Лифты')
def landing_button(name,dx):
 part(name+'_Call',(dx,-.035,1.14))
 with local(dx,-.037,1.14):
  rounded(0,0,0,.105,.201,.004,.009,wear)
  rounded(0,-.002,0,.103,.199,.005,.0085,milk,7,.00081)
  for s in (-1,1):
   lathe(0,s*.062,[(-.0043,.0049),(-.0049,.0049),(-.0052,.0042)],old,16)
   screw(0,-.0052,s*.062,.0037)
  lathe(0,0,[(-.0045,.02035),(-.00495,.0207),(-.0057,.02061),(-.00695,.0197),(-.0073,.018),(-.0074,.0174)],alloy,56)
  disc(0,-.00745,0,.0175,.00067,gap,48)
  lathe(0,0,[(-.008,.0167),(-.00881,.0163),(-.009,.0155)],satin,48)
  disc(0,-.009,0,.01539,.00028,black,44)
  # Down triangle with a shallow groove, bright rim and a slightly inset face.
  for r,y,m in [(.00143,-.00947,seal),(.00087,-.0103,alloy)]:
   tube([(-.0067,y,.00476),(.00688,y,.00476),(.00002,y,-.00719),(-.00669,y,.00474),(-.005,y,.00476)],r,m,8,False)
  for i in range(13):
   spot(R(-.045,.046),-.00476-i*.00001,R(-.09,-.077),R(.0004,.00173),R(.00017,.00039),wear,6,R(-.26,.46))
def portal(label,axis,width):
 with local(-W,axis,0,pi/2):
  r=width*.5
  part(label+'_Portal')
  # A U-section behind the moving leaves cuts off even glancing sight lines.
  block(-r-.16,r+.16,.192,.248,-.047,2.25,gap)
  block(-r-.149,r+.149,.068,.207,-.047,.015,satin)
  block(-r-.149,r+.149,.081,.207,2.005,2.228,iron)
  box((0,.166,1.012),(.055,.014,2.04),seal,.001)
  for s in [-1,1]:
   box((s*(r+.099),.14,1.11),(.133,.151,2.242),iron)
   box((s*(r+.0739),.032,1.004),(.149,.125,2.038),milk,.0029,3)
   box((s*(r+.142),.004,1.003),(.019,.065,2.028),milk,.002)
   box((s*(r+.003),.028,1.004),(.013,.113,2.019),milk,.0014)
   box((s*(r+.019),.088,1.011),(.047,.018,2.041),satin,.0015)
   box((s*(r+.001),.097,1.013),(.006,.007,2.024),seal,.00078)
   for i in range(12):
    spot(s*R(r+.013,r+.127),-.0313-R(0,.00027),R(.01,.146),R(.001,.005),R(.00065,.0025),random.choice([heel,wear]),8)
   part(label+('_Left' if s<0 else '_Right'),(s*width*.25,.129,1.011))
   box((s*(width*.25+.015),.128,1.011),(r+.026,.052,1.981),liftgrey,.00257,3)
   box((s*.0054,.1019,1.012),(.0065,.0029,1.976),liftgrey,.00105)
   for i in range(19):
    spot(s*R(.025,r-.01),-.0007+.102-R(0,.00022),R(.03,.231),R(.002,.021),R(.0005,.00131),random.choice([wear,old,heel,milk]),8,R(-.42,.19))
   for j in range(4):
    spot(s*R(.031,.063),.1013,1.014+R(-.26,.23),R(.00051,.00121),R(.005,.025),wear)
  part(label+'_Portal')
  box((0,.028,2.116),(width+.303,.131,.207),milk,.0032)
  box((0,.021,2.008),(width+.013,.121,.016),milk,.002)
  box((0,.073,1.999),(width,.047,.013),satin,.0014)
  box((0,.046,.008),(width+.004,.189,.016),satin,.0011)
  for y in [-.034,-.024,-.017,.002,.009,.031,.048,.077,.09,.115]:
   box((0,y,.0163),(width-.002,.00286,.00113),steel_track,.00035)
  box((0,.052,.01658),(width-.007,.008,.00138),seal,.00038)
  box((0,-.0481,.008),(width+.009,.005,.014),old,.0011)
  landing_button(label,r+.073)
  part(label+'_Doormat',(0,-.382,0))
  matlying(.006,-.373,0,.855,.484,'Rush',-.021 if label.endswith('A') else .031,.0082)
steel_track=mat('Пазы порога','454542',.57,.57)
for data in LIFTS:portal(*data)
