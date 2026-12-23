from pathlib import Path
s=(Path(__file__).parent/'fxxk.py').read_text(encoding='utf8')
exec(compile(s[:s.index('# Body sections')],__file__,'exec'))
# FXX K competition cockpit. Origin at centre of axles, camera x -306 mm.
M['Thread']=bpy.data.materials.new('Thread_legacy')
thread=material('Stitch','a8241e',.52)
suede=material('Suede','171922',.88)
cabin=material('Twill','1c1f25',.36,.41,.26)
kevlar=material('CarbonTrim','353a41',.31,.64,.38)
blackout=material('Matte','0e1014',.92)
optic=material('LCD','090f13',.32,.116)
switch=material('Switch','db2012',.23,.55,.45)
blue=material('Blue','1274cc',.29,.37,.47)
group='Cockpit'
cx=-.305;ct=-.377;cz=.728
origins={'Cockpit':(0,0,0),'Rim':(cx,ct,cz)}
def span(p0,p1,r,m,n=10):tube([p0,p1],r,m,n)
# Carbon tub, scuttle and double-stitched suede crash pad
def scuttle(x):
 f=abs(x)
 return -.773-.058*(1-f), .773-.061*f**2+.016*cos(x*3.4)
rows=[]
for x in spaced(-.84,.84,52):
 t,h=scuttle(x)
 rows.append([(x,-1.294,h-.055),(x,-1.079,h-.038),(x,t-.148,h-.006),(x,t-.061,h),(x,t-.018,h-.007),(x,t+.013,h-.032),(x,t+.052,h-.111),(x,t+.069,h-.162),(x,t+.075,h-.20),(x,t+.075,.336),(x,-1.26,.32)])
strip('Instrument cowl',rows,suede)
for y in [.002,.009]:
 tube([(x,t-.108+y,h-.003) for x in spaced(-.83,.83,52) for t,h in [scuttle(x)]],.00138,thread,5)
for z in [.605,.648,.658]:
 tube([(x,t+.075,z+.033*cos(x*4)) for x in spaced(-.83,.83,52) for t,h in [scuttle(x)]],.006 if z<.65 else .002,kevlar if z<.65 else steel)
# Instrument surround, race display hood
box((cx,-.685,.749),(.464,.159,.174),blackout,.051)
box((cx,-.600,.753),(.398,.042,.138),cabin,.022)
box((cx,-.576,.755),(.365,.012,.117),optic,.008)
for i in [-1,1]:
 tube(curve([(cx+.212*i,-.619,.684),(cx+.218*i,-.615,.795),(cx+.205*i,-.611,.834),(cx+.122*i,-.619,.846),(cx,-.622,.851)],18),.014,suede,10)
 box((cx+.19*i,-.571,.75),(.007,.008,.094),steel,.002)
for i in range(15):
 x=cx+(i-7)*.017
 cyl((x,-.573,.822),.006,.012,1,steel,14)
 # light guides
 cyl((x,-.566,.822),.004,.008,1,glass,14)
for side in [-1,1]:
 # Front pillar curves towards the roof, extending behind driver's shoulder.
 line=[(side*.784,-1.128,.673),(side*.739,-.932,.811),(side*.699,-.659,.979),(side*.627,-.256,1.132),(side*.59,.096,1.181)]
 tube(curve(line,33),[.060+.022*sin(i*pi/32) for i in range(33)],cabin,14)
 tube([(x*.956,y+.035,z-.037) for x,y,z in curve(line,33)],.011,blackout,8)
 tube([(x*.92,y+.031,z-.038) for x,y,z in curve(line,33)],.003,thread,6)
 pts=[(side*.773,t,.724+.058*(t+.77)) for t in spaced(-1.05,.69,24)]
 tube(pts,.073,carbon,12);tube([(x*.93,y,z+.017) for x,y,z in pts],.008,steel,8)
 box((side*.8,-.086,.425),(.119,1.575,.479),suede,.047)
 tube([(side*.735,y,.52+.057*y) for y in spaced(-.75,.66,20)],.023,cabin,10)
 # satin door release and fluorescent webbing
 box((side*.714,-.43,.6),(.014,.154,.033),switch,.005)
 tube([(side*.723,-.506,.61),(side*.672,-.44,.577),(side*.718,-.357,.61)],.008,thread,8)
 for x in [side*.18,side*.197]:
  span((x,-.61,.611),(x,-.38,.248),.016,cabin)
# Roof liner and head rail
rows=[]
for x in spaced(-.759,.759,34):
 z=1.199-.079*(x/.765)**2
 rows.append([(x,-.22+(x*.295)**2,z-.019),(x,-.159,z-.046),(x,.14,z-.052),(x,.428,z-.033)])
strip('Roof',rows,blackout)
tube([(x,-.224+(x*.295)**2,1.18-.079*(x/.765)**2) for x in spaced(-.64,.64,37)],.018,carbon,12)
# Black single wiper, driver's side rest, slim secondary linkage
tube([(-.492,-1.074,.758),(-.22,-1.171,.746),(.268,-1.173,.745),(.494,-1.116,.763)],.009,blackout,7)
tube([(-.114,-1.205,.759),(.205,-1.215,.749),(.571,-1.092,.757)],.005,steel,6)
# Circular vents
for x in [-.61,.054,.628]:
 h=.662
 spin((x,-.665,h),[(-.067,.060),(.012,.061),(.036,.057),(.039,.053),(.038,.049),(.025,.048)],1,kevlar,48)
 spin((x,-.665,h),[(.033,.057),(.04,.055),(.042,.05),(.042,.048)],1,alloy,48)
 cyl((x,-.638,h),.049,.01,1,blackout,36)
 for i in range(5):
  a=i*2*pi/5;span((x,-.622,h),(x+cos(a)*.046,-.624,h+sin(a)*.046),.0028,steel,6)
 cyl((x,-.619,h),.012,.008,1,alloy,12)
# Centre console
box((.048,-.547,.455),(.214,.211,.32),cabin,.031)
for x in [-.015,.041,.098]:
 for j in range(4):
  h=.566-.048*j
  cyl((x,-.433,h),.016,.027,1,steel,22)
  cyl((x,-.415,h),.012,.018,1,[amber,switch,blue,alloy][(j+round(x*40))%4],16)
span((cx,-.639,.633),(cx,-.386,.699),.055,cabin,20)
for k in [-1,1]:
 pad=[(cx+k*x,-.436,z) for x,z in [(.117,.669),(.139,.693),(.148,.781),(.132,.815),(.116,.83),(.113,.812),(.132,.768),(.106,.722)]]
 prism('Shifter',pad,(0,.008,0),kevlar,.003)
 for j in [-1,1] if k>0 else [1]:
  span((cx+k*.13-.006*(j>0),-.423,.795-.006*(j<0)),(cx+k*.13+.006*(j>0),-.423,.795+.006*(j<0)),.00125,silver,5)
group='Rim'
# flattened competition hoop and recessed metal spokes
def wheel_xy(a,r=1.,depth=0):
 x=.164*copysign(abs(cos(a))**.7,cos(a))*r
 z=.176*copysign(abs(sin(a))**.73,sin(a))*r
 return (cx+x,ct+depth-z*.31,cz+z)
tube([wheel_xy(a) for a in ang(104)], [.0175+.006*abs(cos(a))**4+.004*(1-abs(sin(a))) for a in ang(104)],suede,14,closed=True)
for k in [-1,1]:
 tube([wheel_xy(a,.916,.011) for a in spaced(k*.069,k*1.41,34)],.00145,thread,5)
 tube([wheel_xy(a,.912,.009) for a in spaced(pi+k*.069,pi+k*1.41,34)],.00145,thread,5)
for ang1 in [pi*.5,pi*1.5]:
 tube([wheel_xy(a,1.,.0) for a in spaced(ang1-.345,ang1+.345,18)],.0183,cabin,12)
tube([wheel_xy(a,.993,.0) for a in spaced(pi/2-.013,pi/2+.013,6)],.0195,amber,12)
def plate(coords,t,m,w=.012,b=.003):
 return prism('Control',[(cx+x,ct+t-z*.31,cz+z) for x,z in coords],(0,w,0),m,b)
for k in [-1,1]:
 plate([(k*x,z) for x,z in [(.016,.044),(.135,.028),(.161,.043),(.164,-.026),(.111,-.039),(.096,-.085),(.066,-.094),(.005,-.072)]],-.004,cabin,.023,.007)
 plate([(k*x,z) for x,z in [(.084,.022),(.131,.016),(.147,.036),(.151,.011),(.121,-.012),(.092,-.005)]],.019,kevlar)
 for j,(x,h,r,m) in enumerate([(.115,.012,.013,alloy),(.102,-.026,.010,steel),(.083,-.052,.015,switch if k<0 else amber),(.059,-.068,.009,blue)]):
  x=cx+k*x;h+=cz;t=ct+.03-(h-cz)*.31
  cyl((x,t,h),r+.003,.019,1,blackout,22)
  cyl((x,t+.011,h),r,.013,1,m,21)
  if j==2:box((x,t+.02,h),(.018,.005,.004),silver,.001)
 plate([(x*k,z) for x,z in [(.026,-.065),(.042,-.072),(.082,-.136),(.015,-.143)]],-.014,kevlar,.017)
plate([(-.073,.045),(-.049,.067),(.051,.067),(.076,.044),(.07,-.019),(.045,-.064),(.0,-.076),(-.044,-.063),(-.068,-.025)],.012,kevlar,.029,.011)
cyl((cx,ct+.047,cz+.006),.044,.018,1,blackout,44)
cyl((cx,ct+.058,cz+.006),.034,.008,1,amber,44)
pts=[(-.039,.637),(-.01,.679),(-.028,.679),(.000,.719),(.036,.719),(.009,.686),(.027,.686),(-.020,.637)]
prism('Badge',[(cx+x*.49,ct+.064,cz+.007+(z-.677)*.51) for x,z in pts],(0,.002,0),blackout,.0005)
for a in range(4):
 t=a*pi/2+.63;cyl((cx+cos(t)*.065,ct+.043-.018*sin(t),cz+sin(t)*.06),.0048,.012,1,alloy,8)
code=s[s.index('# Evaluate bevels once.'):]
code=code.replace('Studio/FXXK.blend','Studio/Cockpit.blend').replace("Game/Art/FXXK.glb","Game/Art/Cabin.glb")
exec(compile(code,__file__,'exec'))

