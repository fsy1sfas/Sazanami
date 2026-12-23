"""P1 cockpit study. Shared coordinate system and pillar build tools with cabin.py."""
from pathlib import Path
cockpit=(Path(__file__).parent/'cabin.py').read_text('utf8')
src=cockpit[:cockpit.index('# Instrument surround')]
src=src.replace('a8241e','ff700a').replace('171922','191d21').replace('db2012','db360a')
exec(compile(src,__file__,'exec'))
orange=material('PapayaTrim','ff7507',.28,.42,.46)
tin=material('Shotpeen','8e9397',.32,.79)
piano=material('ScreenFrame','101319',.164,.32,.79)
# A rounded central binnacle with two inclined secondary readouts.
def ga(x,z,d=-.676):return (cx+x,d,.75+z)
for k in [-1,1]:
 plate=[ga(k*x,z,-.652+.22*abs(x)) for x,z in [(.069,-.069),(.095,.074),(.213,.056),(.230,.033),(.208,-.061)]]
 prism('Side cluster',plate,(0,.022,0),blackout,.009)
 wall0=[(x,t+.022,z) for x,t,z in plate]
 prism('Side glass',wall0,(0,.013,0),optic,.006)
 tube(wall0,.0046,carbon,7,closed=True)
 tube(curve([ga(k*x,z,-.605+.074*x) for x,z in [(.003,.121),(.051,.109),(.116,.08),(.205,.069),(.236,.051),(.241,.019),(.23,-.059)]],34),.015,kevlar,12)
box((cx,-.654,.741),(.344,.102,.145),cabin,.038,'Cluster back')
cyl(ga(0,0,-.619),.118,.142,1,suede,72,.009)
cyl(ga(0,0,-.546),.110,.022,1,steel,72,.005)
cyl(ga(0,0,-.533),.104,.01,1,blackout,72,.003)
cyl(ga(0,0,-.523),.09,.011,1,optic,72,.004)
for j in range(49):
 a=.1*pi+j*.8*pi/48
 r=.099
 span(ga(r*cos(a),r*sin(a),-.528),ga((r-.006-.006*(j%6==0))*cos(a),(r-.006-.006*(j%6==0))*sin(a),-.523),.0012,orange if j<9 else silver,6)
for k in [-1,1]:
 box((cx+k*.162,-.551,.753),(.112,.022,.098),piano,.009)
 tube([ga(k*u,.061-.035*(u-.11),-.546) for u in spaced(.11,.21,15)],.0027,orange,6)
 tube([ga(k*u,-.051+.035*(u-.11),-.542) for u in spaced(.112,.21,15)],.0024,steel,6)
# Common tub and windscreen surround, re-trimmed in amber.
other=cockpit[cockpit.index('for side in [-1,1]:'):cockpit.index('# Centre console')]
other=other.replace('thread,6','orange,6').replace('cabin,14','suede,14')
exec(compile(other,__file__,'exec'))
# Narrow floating centre spine incorporating a glass control surface and alloy switches.
box((.069,-.601,.507),(.162,.151,.31),kevlar,.023)
box((.069,-.514,.54),(.139,.038,.205),piano,.013)
box((.069,-.492,.542),(.126,.011,.186),optic,.010)
for i in [-1,1]:
 span((.069+.078*i,-.514,.623),(.069+.075*i,-.446,.316),.006,tin)
for x in [.024,.069,.114]:
 cyl((x,-.469,.403),.019,.037,1,tin,24)
 cyl((x,-.445,.403),.014,.018,1,switch if x==.069 else blackout,21)
for j in range(7):
 span((.018,-.484,.601-.019*j),(.094+.021*cos(j*.77),-.484,.601-.019*j),.0013,steel if j else orange,5)
span((cx,-.648,.628),(cx,-.383,.712),.044,cabin,20)
# Wide polished shift paddles, mounted to the column.
for k in [-1,1]:
 paddle=curve([(.122,.84),(.136,.816),(.145,.76),(.138,.709),(.116,.673)],25)
 strip('Rocker paddle',[[(cx+k*(x+b),-.454+(z-.75)*-.22+y,z) for b,y in [(-.014,0),(.005,.012),(.012,.012),(.016,-.006),(-.011,-.013)]] for x,z in paddle],kevlar,loop=True)
 for j in [-1,1] if k>0 else [1]:
  span((cx+k*.129-.006*(j>0),-.442,.803-.006*(j<0)),(cx+k*.129+.006*(j>0),-.442,.803+.006*(j<0)),.00125,silver,5)
group='Rim'
def pos(x,z,d=0):return (cx+x,ct+d-z*.31,cz+z)
def w(a,r=1,d=0):
 x=.17*cos(a)*r
 z=max(-.151,.176*sin(a))*r
 if sin(a)>.0:z*=.975
 return pos(x,z,d)
aa=ang(136)
tube([w(a) for a in aa],[.017+.0066*abs(cos(a))**7+.002*max(0,cos(4*a+.55)) for a in aa],suede,16,closed=True)
for a,b in [(.51,2.63),(3.94,5.48)]:
 tube([w(a1) for a1 in spaced(a,b,48)],.0185,kevlar,13)
 tube([w(a1,.917,.01) for a1 in spaced(a,b,48)],.00127,orange,6)
tube([w(a1) for a1 in spaced(pi/2-.032,pi/2+.032,9)],.0196,orange,16)
def trim(poly,d,m,h=.01,b=.003):
 return prism('Steering trim',[pos(x,z,d) for x,z in poly],(0,h,0),m,b)
for k in [-1,1]:
 for i in range(17):
  a=(-.54+.059*i) if k==1 else pi+(-.54+.059*i)
  tube([w(a,.885,.012),w(a+.024,.92,.014)],.00093,thread,5)
 trim([(x*k,z) for x,z in [(.009,.023),(.119,.034),(.149,.063),(.153,.034),(.161,-.006),(.121,-.029),(.052,-.053),(.03,-.038)]],-.006,kevlar,.020,.006)
 trim([(x*k,z) for x,z in [(.037,.015),(.143,.027),(.148,.004),(.083,-.018),(.042,-.03)]],.012,tin,.008,.003)
 trim([(x*k,z) for x,z in [(.045,.016),(.071,.012),(.107,.021),(.112,.006),(.064,-.009),(.045,-.013)]],.019,piano,.006)
 trim([(x*k,z) for x,z in [(.009,-.051),(.065,-.028),(.068,-.056),(.027,-.141),(.011,-.149)]],-.012,kevlar,.02)
 trim([(x*k,z) for x,z in [(.039,-.064),(.048,-.067),(.019,-.144),(.014,-.141)]],.012,tin,.008,.002)
 x=k*.112
 cyl(pos(x,.035,.018),.022,.023,1,piano,28)
 cyl(pos(x,.035,.034),.016,.012,1,switch if k>0 else blue,32)
 tube([pos(x+.012*cos(a),.035+.012*sin(a),.045) for a in ang(30)],.0011,bright,5,closed=True)
 tube([pos(x+u,.035,.046) for u in [-.007,.007]],.0013,paper if 'paper' in globals() else silver,6)
 if k>0:span(pos(x,.028,.047),pos(x,.042,.047),.0014,silver,6)
hub=[(-.079,.051),(-.043,.071),(.043,.071),(.079,.051),(.069,-.019),(.021,-.078),(0,-.084),(-.023,-.078),(-.069,-.019)]
trim(hub,.008,tin,.024,.009)
trim([(x*.942,z*.942) for x,z in hub],.018,blackout,.026,.011)
tube([pos(x,z,.052) for x,z in [(-.036,-.011),(-.032,.023),(-.009,.023),(-.01,.004),(-.031,.004)]],.003,alloy,8)
tube([pos(x,z,.052) for x,z in [(.007,.012),(.019,.023),(.014,-.011)]],.004,orange,8)
export=s[s.index('# Evaluate bevels once.'):]
export=export.replace('Studio/FXXK.blend','Studio/P1Interior.blend').replace('Game/Art/FXXK.glb','Game/Art/P1Cabin.glb')
exec(compile(export,__file__,'exec'))
