"""Road-going P1 study for Sazanami. All dimensions in metres, midpoint of axles at 0.
The cross sections, openings, materials and assemblies are authored here. No reference
image is sampled, traced or included in the meshes. Run with Blender in background mode.
"""
from pathlib import Path
import functools
lib=(Path(__file__).parent/'fxxk.py').read_text('utf8')
exec(compile(lib[:lib.index('# Body sections')],__file__,'exec'))
random.seed(2710)
def coat(name,hex,r,m,clear):
 return material(name,hex,r,m,clear)
paint=coat('Papaya','ff7809',.182,.49,.97)
air=coat('Plenum','07090c',.38,.08,.25)
satin=coat('Graphite','34363a',.32,.69,.42)
weave=coat('DryCarbon','191b20',.32,.41,.44)
lip=coat('CarbonEdge','282d35',.20,.58,.74)
piano=coat('Piano','0a0d11',.175,.45,.93)
lightcase=coat('LensDish','17212e',.17,.75,.88)
lens=coat('Projector','86a5b8',.154,.72,.79)
brightwhite=material('Signature','d7efff',.17,.24,.72,1.45)
redcover=coat('Ruby','5b0709',.21,.34,.69)
redpixel=material('LEDcell','ff301d',.2,.19,.41,1.6)
bullet=coat('Titanium','414248',.236,.84,.43)
cal=coat('BrakeYellow','f5a610',.26,.34,.56)
ins=coat('Waffle','14161a',.56,.12,.11)
paper=coat('Pearl','f7f5eb',.32,.33,.22)
orange=coat('Accent','ff7a03',.24,.36,.54)
origins={'Body':(0,0,0)}
A=-2.282
Z=2.162
sgn=lambda x:1 if x>=0 else -1
def sat(v):return max(0.,min(1.,v))
def smooth(x,a,b):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
def lead(x):
 v=abs(x)/.926
 return .051*v*v+.238*v**4.28
def trail(x):
 v=abs(x)/.941
 return .046*v*v+.217*v**4.55
def sy(t,x):
 if t<-1.58:return t+lead(x)*sat((-1.58-t)/(-1.58-A))**1.45
 if t>1.49:return t-trail(x)*sat((t-1.49)/(Z-1.49))**1.52
 return t
# station, beam, centre height, inner hollow, fender crown, shoulder, waist depth
profile=hermite([
 (A,.926,.432,.446,.515,.470,.00),(-2.255,.932,.457,.467,.545,.485,.01),
 (-2.19,.936,.486,.498,.579,.521,.017),(-2.044,.942,.526,.549,.628,.583,.026),
 (-1.89,.949,.571,.592,.684,.628,.020),(-1.71,.954,.621,.634,.735,.675,.013),
 (-1.50,.960,.674,.670,.772,.710,.005),(-1.335,.961,.713,.688,.782,.721,.0),
 (-1.10,.956,.755,.724,.766,.675,.008),(-.985,.946,.762,.730,.747,.624,.015),
 (-.87,.933,.769,.733,.730,.601,.064),(-.698,.924,.778,.734,.726,.618,.120),
 (-.44,.919,.791,.739,.741,.663,.143),(-.12,.916,.817,.747,.767,.706,.153),
 (.192,.922,.843,.760,.789,.74,.183),(.47,.936,.862,.772,.807,.749,.166),
 (.696,.95,.87,.787,.822,.734,.036),(.883,.961,.875,.794,.829,.728,.015),
 (1.04,.968,.879,.795,.838,.758,.015),(1.335,.973,.862,.789,.854,.781,.0),
 (1.53,.969,.833,.788,.844,.772,.006),(1.74,.961,.79,.783,.828,.751,.008),
 (1.90,.956,.756,.779,.818,.726,.008),(2.027,.949,.732,.775,.810,.699,.008),
 (2.115,.944,.731,.771,.806,.676,.005),(Z,.941,.715,.742,.782,.651,.00)])
@functools.lru_cache(None)
def prof(t):return profile(t)
@functools.lru_cache(None)
def sect(t):
 w,c,h,f,e,d=prof(t)
 sn=smooth(t,-2.1,-1.55)*smooth(t,-.78,-1.26)
 # Scalloped hood and discrete rear humps over a mesh-covered cooling shelf.
 b=smooth(t,.78,1.38)*smooth(t,2.148,1.883)
 p=smooth(t,1.81,2.162)
 return hermite([(0,c),(.112,c-.0015),(.225,c-.004+.003*sn),(.379,h*.65+c*.35-.010*sn-.012*b),(.482,h-.018*b-.008*sn),(.574,h+(f-h)*.10-.020*b),(.65,h+(f-h)*.38-.006*b),(.738,h+(f-h)*.84+.009*p),(.807,f),(.865,f+(e-f)*.054),(.918,f+(e-f)*.205),(.964,f+(e-f)*.482),(.991,f+(e-f)*.729),(1.,e)])
def top(t,x):
 val=float(sect(t)(abs(x)/prof(t)[0])[0])
 if -1.942<t<-1.22:
  q=(t+1.942)/.722
  width=.012+.126*sin(pi*q)**.61
  xc=.207+.096*q
  hollow=sat(1-((abs(x)-xc)/width)**2)
  val-=.042*hollow**1.27*smooth(q,0,.65)*smooth(q,.89,.716)
 return val
def deck(t,x,dz=0):
 return (x,sy(t,x),top(t,x)+dz)
def edge(t):
 w,c,h,f,e,d=prof(t)
 return sy(t,w)
def arch(t):
 r=.375 if t>0 else .355
 cent=.352 if t>0 else .331
 d=abs(abs(t)-1.335)
 if d<=r:return cent+sqrt(max(0,r*r-d*d))
 a=.110+.040*smooth(t,1.78,1.96)
 return a+(cent-a)*(1-smooth(d,r,r+.034))
# Coordinates of the lower lip and the blade at the top of the double-skin door.
inlet=hermite([(-.969,.444,.445),(-.913,.421,.457),(-.845,.411,.49),(-.77,.356,.509),(-.706,.271,.529),(-.628,.216,.548),(-.495,.204,.579),(-.244,.211,.623),(.018,.236,.661),(.194,.282,.687),(.367,.364,.707),(.535,.515,.714),(.654,.681,.691),(.675,.691,.692)])
def door(t):return -.969<=t<=.675
@functools.lru_cache(None)
def sideprofile(t):
 w,c,h,f,e,d=prof(t)
 y=edge(t)
 low=arch(y)
 z=max(e,low+.013)
 if not door(t):
  # Wheel crowns and haunches turn inward through the flared arch lip.
  u=max(.0001,z-low)
  cut=.018*smooth(y,1.68,1.92)+.016*smooth(y,-1.7,-1.95)
  d*=.38+.62*smooth(t,.674,.845) if t>0 else 1.
  # Clamp the wheel openings precisely at the quarter panels.
  return [(w,z),(w+.001,z-.10*u),(w-.004-.1*d,z-.24*u),(w-.012-.44*d,z-.47*u),(w-.018-.91*d,z-.66*u),(w-.019-d,z-.76*u),(w-.014-.71*d-cut*.26,z-.845*u),(w-.011-.44*d-cut*.54,z-.92*u),(w-.013-cut*.87,z-.973*u),(w-.020-cut,low),(w-.051-cut,low+.004)]
 lo,hi=inlet(t)
 e0=max(z,hi+.022)
 a=smooth(t,-.969,-.736)*smooth(t,.675,.473)
 g=hi-lo;lo0=max(low+.024,lo)
 lip0=.016+.013*a
 dz=max(.02,e0-hi)
 k=.032*a
 return [(w,e0),(w+.001,hi+.75*dz),(w+.005,hi+.41*dz),(w+.004,hi+.13*dz),(w,hi),(w-.017*a-.003,hi-.026*g),(w-.061*a-.011,hi-.079*g),(w-.097*a-.017,hi-.18*g),(w-d-.019,hi-.36*g),(w-d*.805-.012,hi-.55*g),(w-d*.574-.011,hi-.795*g),(w-d*.234-.012,lo+.068*g),(w-.02-.012*a,lo),(w-.018,lo-.009),(w-.017-.019*a,low+(lo0-low)*.62),(w-.018-.015*a,low+(lo0-low)*.38),(w-.014,low+.018),(w-.018,low),(w-.069,low+.003)]
def sx(t,z):
 p=sideprofile(t)[:-1][::-1]
 return float(np.interp(z,[a[1] for a in p],[a[0] for a in p]))
def side(t,z,k,off=0):
 x=sx(t,z)+off
 return (k*x,edge(t),z)
def inv_edge(s):
 a=A;b=Z
 for _ in range(26):
  m=(a+b)/2
  if edge(m)>s:b=m
  else:a=m
 return (a+b)/2
# Half shells meet on a horizontal tangent along the spine.
stations=sorted(set(round(float(v),7) for v in list(spaced(A,Z,169))+[A,Z,-.969,.675,-.962,.673,-.964,.668,-.966,.64,-.935]+[inv_edge(k*1.335+r*math.sin(a)) for k,r in [(-1,.355),(1,.375)] for a in spaced(-pi*.5,pi*.5,51)]+[inv_edge(k*1.335+l*(r+u)) for k,r in [(-1,.355),(1,.375)] for l in [-1,1] for u in [.001,.004,.009,.018,.027,.035]]))
us=sorted(set(list(spaced(0,1,35))+list(spaced(.126,.457,20))+[.05,.187,.332,.550,.64,.734,.824,.861,.903,.938,.963,.982,.991,.996,.999]))
for k in [-1,1]:
 def Q(x,t,z):return (k*x,t,z)
 roofrows=[]
 for t in stations:
  w=prof(t)[0]
  row=[deck(t,k*w*u) for u in us]
  row[-1]=Q(w,edge(t),sideprofile(t)[0][1])
  roofrows.append(row)
 strip('Double wave upper fender',roofrows,paint,k>0)
 roots=[t for t in stations if door(t)]
 for side_ts in [[t for t in stations if t<-.969]+[roots[0]], [roots[-1]]+[t for t in stations if t>.675]]:
  rows=[]
  for t in side_ts:
   p=sideprofile(t)
   if door(t):
    p=[p[i] for i in (0,1,2,3,4,6,11,14,16,17,18)]
   rows.append([Q(x,edge(t),z) for x,z in p])
  strip('Rounded lower quarter',rows,paint,k>0)
 drows=[[Q(x,edge(t),z) for x,z in sideprofile(t)] for t in roots]
 for i,j,m in [(0,5,paint),(5,7,air),(7,9,piano),(9,12,lip),(12,18,paint)]:
  strip('Molded side intake',[r[i:j+1] for r in drows],m,k>0)
 tube([r[4] for r in drows],.0044,paint,7)
 tube([r[12] for r in drows],.0051,paint,7)
 tube([r[7] for r in drows],.0033,piano,6)
 strip('Dark inner shell',[[Q(sideprofile(t)[-1][0],edge(t),sideprofile(t)[-1][1]),Q(.514,edge(t),.111)] for t in stations],black,k>0)
 for c,r in [(-1.335,.355),(1.335,.375)]:
  sl=[t for t in stations if abs(edge(t)-c)<r+.034]
  strip('Wheel liner',[[Q(sideprofile(t)[-1][0],edge(t),arch(edge(t))),Q(.556,edge(t),arch(edge(t))+.001)] for t in sl],black,k>0)
  strip('Rolled arch lip',[[Q(sideprofile(t)[-2][0]+.001,edge(t),arch(edge(t))+.003),Q(sideprofile(t)[-2][0]-.009,edge(t),arch(edge(t))-.009)] for t in sl],piano,k>0)
  tube([Q(sideprofile(t)[-2][0]+.001,edge(t),arch(edge(t))+.002) for t in sl],.004,paint,7)
 strip('Ground effect sill',[[Q(prof(t)[0]+x,t,z) for x,z in [(-.072,.133),(.002,.131),(.031,.122),(.043,.099),(.039,.074),(-.068,.074)]] for t in spaced(-.948,.918,57)],weave,k>0)
 tube([Q(prof(t)[0]+.037,t,.108) for t in spaced(-.94,.908,47)],.0031,lip,6)
 # Shaped inner door blade sweeps into a hollow in front of the rear axle.
 strip('Air guide',[[side(t,z,k,h) for z,h in [(inlet(t)[0]+(inlet(t)[1]-inlet(t)[0])*a,b) for a,b in [(.31,.006),(.397,.022),(.41,.027),(.434,.016),(.451,.005)]]] for t in spaced(-.754,.441,43)],satin,k<0)
 for pts in [[(-.977,.638),(-.951,.535),(-.943,.448)],[(.425,.739),(.428,.687),(.405,.57),(.306,.387),(.156,.242),(.122,.128)]]:
  tube([side(t,z,k,.002) for t,z in curve(pts,94)],.0025,air,6)
 tube([side(t,z,k,.001) for t,z in curve([(.674,.693),(.764,.69),(.923,.67),(1.052,.626)],32)],.0016,air,6)
 # Mirror stalk, painted neck, black carbon pod and a curved reflective lens.
 tube(curve([Q(.86,-.699,.692),Q(.888,-.692,.704),Q(.918,-.655,.746),Q(.945,-.612,.79)],18),[.027-.011*sin(i*pi/17) for i in range(18)],weave,12)
 pod=[]
 for u,x,z,l,h in [(-.101,.959,.822,.004,.004),(-.084,.96,.823,.052,.018),(-.044,.967,.829,.086,.036),(0,.974,.833,.101,.047),(.032,.973,.831,.105,.048),(.052,.971,.827,.098,.041),(.059,.97,.825,.088,.035)]:
  pod.append([Q(x+l*cos(a),-.591+u+.013*cos(a),z+h*sin(a)+.007*cos(a)) for a in ang(36)])
 strip('Carbon mirror',pod,piano,k<0,True)
 strip('Mirror glass',[pod[-1],[Q(.97,-.526,.828) for a in ang(36)]],alloy,k<0,True)
 tube(pod[-1],.0052,weave,7,closed=True)
box((0,-.022,.106),(1.29,4.02,.075),black,.026,'Floor')

# Teardrop glasshouse. Parameter v runs from the centre of the roof to the window sill.
greenhouse=hermite([
 (-1.266,.45,.703,.647,.78),(-1.181,.594,.746,.687,.851),(-1.041,.702,.815,.707,.908),
 (-.84,.745,.907,.719,.852),(-.612,.754,1.013,.729,.773),(-.368,.748,1.104,.738,.737),
 (-.147,.73,1.156,.747,.679),(.029,.721,1.172,.754,.675),(.219,.714,1.174,.767,.661),
 (.424,.703,1.158,.779,.674),(.605,.69,1.126,.788,.646),(.785,.665,1.078,.795,.616),
 (1.039,.618,1.004,.79,.582),(1.295,.544,.937,.779,.572),(1.55,.444,.866,.762,.602),
 (1.73,.366,.812,.757,.68),(1.86,.296,.778,.746,.82),(1.915,.236,.748,.721,.84)])
@functools.lru_cache(None)
def greenhouse_at(t):return greenhouse(t)
def cap(t,v,off=0):
 w,h,base,k=greenhouse_at(t)
 u=min(1.,abs(v))
 # Convex glass dome and a near-vertical belt rail
 z=base+(h-base)*(max(0.,1-u**3.75)**.636)
 return np.array([v*w+v*off*.89,t,z+off*(1-.49*u**2)])
def glass_at(t,h,k,off=.007):
 w,peak,sill,d=greenhouse_at(t)
 v=max(0.,1.-sat((h-sill)/(peak-sill))**(1./.636))**(1./3.75)
 return cap(t,k*v,off)
# Actual width of the screen, roof panel and engine cover.
def seam(t):return greenhouse_at(t)[3]
samp=sorted(set([float(t) for t in spaced(-1.26,1.914,132)]+[-1.18,-.159,.161,.488,1.289,1.808]))
glasspoints=[0,.065,.13,.20,.27,.34,.4,.46,.52,.57,.64,.71,.77,.81,.86,.904,.945,.96,.974,.983,.99,.995,.998,.9995,1.]
for k in [-1,1]:
 strip('Painted canopy surround',[[cap(t,k*(seam(t)+(1.-seam(t))*v)) for v in glasspoints] for t in samp],paint,k>0)
 strip('Glass edge return',[[cap(t,k),[greenhouse_at(t)[0]*k,t,greenhouse_at(t)[2]-.065]] for t in samp],paint,k>0)
 # One continuous black centre and inset glazing eliminate gaps in the curved windscreen.
 strip('Black glass roof',[[cap(t,k*seam(t)*v) for v in spaced(0,1.,20)] for t in samp],roof,k>0)
 strip('Windscreen',[[cap(-1.203+.203*v**2+q*(1.078-.169*v**2),k*v*(seam(-1.203+.203*v**2+q*(1.078-.169*v**2))-.02),.006) for v in spaced(0,1,28)] for q in spaced(0,1,41)],glass,k>0)
 strip('Rear glass engine cover',[[cap(t,k*seam(t)*v,.0055) for v in spaced(0,.96,23)] for t in spaced(.542,1.839,53)],bay,k>0)
 tube([cap(t,k*seam(t),.0015) for t in spaced(-1.075,1.808,100)],.0048,piano,7)
 tube([cap(t,k*(seam(t)+.012),.0025) for t in spaced(-.871,1.45,96)],.0049,paint,7)
 # Side glass is a continuous bowed triangle with fine rubber seals and division bars.
 win=hermite([(-.864,.756,.759),(-.828,.748,.788),(-.654,.756,.919),(-.424,.769,1.022),(-.182,.787,1.061),(.086,.809,1.086),(.298,.829,1.075),(.451,.845,1.045),(.597,.86,1.008),(.751,.884,.958),(.815,.909,.923),(.822,.916,.917)])
 def window(t,f,off):
  lo,hi=win(t)
  return glass_at(t,lo+(hi-lo)*f,k,off)
 win_ts=spaced(-.864,.822,97)
 strip('Side window',[[window(t,v,.007) for v in spaced(0,1.,19)] for t in win_ts],glass,k<0)
 for j in [0,1]:
  tube([window(t,j,.008) for t in win_ts],.0063,piano,8)
  tube([window(t,j,.012) for t in win_ts],.0033,lip,6)
 for u,shifts in [(-.617,.067),(.317,.047)]:
  strip('Window divider',[[window(u+shifts*q+j,q,.012) for j in [-.014,-.012,.011,.014]] for q in spaced(0,1,18)],piano)
 tube([cap(.352+.074*q,k*(seam(.352+.074*q)+q*(1.-seam(.352+.074*q))),.012) for q in spaced(0,1,32)],.0026,piano,6)
 # Rear vent on either side of the V8 cover and fine mesh slats.
 strip('Cooling channel',[[cap(t,k*v,.0095) for v in spaced(.302,.587,12)] for t in spaced(1.182,1.666,26)],air,k>0)
 for t in spaced(1.205,1.647,13):
  strip('Cooling slat',[[cap(t+dt,k*v,.012+lift) for dt,lift in [(-.014,0),(.006,.006),(.011,.004)]] for v in spaced(.314,.576,7)],satin,k<0)
 # Thin bronze firewall ribs under the central dark cover.
 for n in range(6):
  tube([cap(.80+.056*n+k1*.065,k*(.09+k1*.38),.009) for k1 in spaced(0,1,9)],.0034,satin,5)
 tube([cap(t,k*.236,.011) for t in spaced(1.203,1.678,20)],.0032,steel,6)
# Snorkel. Raised central roof channel with a dark ram-air mouth.
def scoopedge(t):
 w,h=hermite([(-.246,.114,.007),(-.157,.138,.034),(-.058,.142,.036),(.05,.143,.035),(.253,.138,.031),(.602,.125,.018),(.84,.069,.006),(.91,.027,.0)])(t)
 return w,h
def snorkel(t,f):
 w,h=scoopedge(t)
 a=cap(t,f*w/greenhouse_at(t)[0],.006)
 a[2]+=h*(1.-abs(f)**3.1)**.47
 return a
strip('Raised airbox',[[snorkel(t,f) for f in spaced(-1,1,29)] for t in spaced(-.094,.91,39)],weave,True)
strip('Airbox intake',[[snorkel(-.094,f),cap(-.157,.175*f,.006)] for f in spaced(-1,1,30)],black,True)
tube([snorkel(-.094,f) for f in spaced(-1,1,30)],.0046,lip,7)
for x in spaced(-.102,.102,13): tube([(x,-.114,1.164),(x,-.117,1.184)],.0013,carbon,4)
# Windshield wiper, top-level sill and door seam.
tube([cap(-1.07+.185*v*v,v,.011) for v in spaced(-.727,.72,48)],.0088,weave,7)
tube([cap(-1.072+.185*v*v,v,.016) for v in spaced(-.23,.593,27)],.0036,lip,5)
for k in [-1,1]:
 tube([deck(t,k*(.316+.258*smooth(t,-2.282,-1.51)),.0014) for t in spaced(A,-.957,51)],.0022,air,6)
 tube([deck(t,k*prof(t)[0]*v,.0025) for t,v in curve([(-1.017,.736),(-1.003,.838),(-.977,.973),(-.971,.999)],23)],.0023,air,6)
 tube([deck(t,k*prof(t)[0]*v,.0023) for t,v in curve([(.434,.741),(.422,.848),(.421,.95),(.425,1.)],30)],.0023,air,6)
 # Pair of NACA-style air exits: a tapered painted channel wraps a small recessed lip.
 rr=[]
 for i,t in enumerate(spaced(-1.926,-1.342,34)):
  h=(t+1.942)/.722
  x=.207+.096*h
  w=.012+.126*(sin(h*pi)**.61)
  rr.append([deck(t,k*(x+w*f),.0023) for f in spaced(-1,1,20)])
 for sidev in [0,-1]:
  tube([row[sidev] for row in rr],.0023,paint,5)
 strip('Recessed nostril',[[deck(t,k*(.277+.103*f),.004+.001*sin(pi*f)) for f in spaced(-1,1.,25)] for t in spaced(-1.469,-1.412,7)],piano,k>0)
 for v in [.0,.023]:
  tube([deck(-1.445+v,k*x,.006) for x in spaced(.186,.377,26)],.0025,lip,6)
 # Valve detail on the flank, satin flush handle.
 tube([deck(t,k*(.744- .025*sin(i*pi/28)),.005) for i,t in enumerate(spaced(-.11,.285,29))],[.0025+.009*sin(i*pi/28) for i in range(29)],piano,8)

nosecarbon=coat('NoseSpar','494d53',.346,.48,.55)
# Front bumper, carbon bridge and twin swept headlight ducts.
def nose(x,z,off=0.):
 a=abs(x)
 crown=top(A,a)
 f=sat((crown-z)/max(.01,crown-.103))
 y=A+lead(a)+(.063+.055*smooth(a,.48,.88))*f*f+.016*sin(f*pi)
 return (x,y-off,z)
def chin(x):return .215-.012*(x/.65)**2-.076*smooth(abs(x),.339,.498)+.009*smooth(abs(x),.5,.565)
def noseedge(k,x,dy=0.,z=-.021):return nose(k*x,top(A,x)+z,dy)
for k in [-1,1]:
 def N(x,z,off=0):return nose(k*x,z,off)
 xn=spaced(0,.926,83)
 strip('Nose return',[[N(x,top(A,x)-q,.003*(q>0)) for q in [0,.005,.014,.019,.023,.026]] for x in xn],paint,k>0)
 strip('Air dam',[[N(x,.102+(top(A,x)-.025-.102)*v,-.024*sin(v*pi)) for v in spaced(0,1,19)] for x in xn],air,k>0)
 # main carbon spar, including subtly bevelled edge of centre tunnel
 strip('Front carbon bridge',[[N(x,chin(x)+(top(A,x)-.023-chin(x))*v,.006+.012*sin(v*pi)) for v in [0,.038,.118,.34,.56,.89,.96,1.]] for x in spaced(0,.745,63)],nosecarbon,k<0)
 tube([noseedge(k,x,.005,-.022) for x in spaced(0,.749,40)],.0059,piano,7)
 strip('Lower radiator',[[N(x,z,-.001) for z in [.107,.117,chin(x)-.008,chin(x)]] for x in spaced(0,.49,33)],black)
 for j,x in enumerate(spaced(.009,.472,38)):
  tube([N(x,.115,.0015),N(x,chin(x)-.007,.0015)],.00165,ins,4)
 tube([N(x,chin(x),.010) for x in spaced(0,.50,32)],.0046,lip,6)
 # Curved painted corner rises into the outer point of the optical pod.
 cheek=hermite([(.113,.634),(.135,.605),(.17,.601),(.235,.631),(.326,.710),(.389,.758),(.431,.785),(.47,.806),(.511,.816)])
 cove=hermite([(.112,.481),(.157,.478),(.222,.496),(.277,.524),(.338,.565),(.388,.65),(.454,.731),(.489,.777)])
 rows=[];mix=[]
 for h in spaced(0,1,41):
  z=.114+.39*h
  x=cheek(z)[0]
  b=cove(z)[0]
  tip=.917-.024*(1-h)**1.7
  rows.append([N(x+(tip-x)*u,z+(top(A,tip)-.028-.504)*u**2*h**1.55,.020+.028*sin(u*pi)*sin(h*pi)) for u in [0,.016,.048,.12,.235,.38,.55,.72,.875,.948,1.]])
  mix.append([N(b+(x-b)*u,z,.032+.004*(sin(pi*u)**.59)) for u in [0,.034,.135,.34,.67,.85,.949,1.]])
 strip('Front intakes',mix,piano,k>0)
 strip('Body blade',rows,paint,k>0)
 # Outer return seals the rounded corner back into the wheelarch.
 p=sideprofile(A)
 strip('Face return',[[row[-1],N(.926,.113+.35*h,.004),(k*sx(A,.114+.354*h),edge(A),.114+.354*h)] for h,row in zip(spaced(0,1,len(rows)),rows)],paint,k>0)
 tube([N(cheek(z)[0],z,.024) for z in spaced(.132,.504,39)],.0067,paint,7)
 strip('Blade to light',[[N(x,z,.019),N(x+.031,z+.014,.02),N(x+.045,z+.021,.019)] for x,z in curve([(.726,.345),(.778,.403),(.812,.469),(.803,.501)],24)],piano,k>0)
 tube([N(x,z,.035) for x,z in curve([(.394,.433),(.569,.454),(.697,.478),(.765,.486),(.787,.485),(.788,.47),(.759,.434),(.691,.406),(.577,.357),(.526,.265)],57)],.0053,lip,6)
 # Black outermost vertical turning vane, immediately ahead of the front wheel.
 sidecuts=[]
 for s,z,y in [(-2.19,.139,.142),(-2.12,.131,.195),(-2.06,.117,.235),(-1.963,.112,.314),(-1.877,.117,.389),(-1.814,.128,.471),(-1.781,.145,.468),(-1.761,.161,.296)]:
  sidecuts.append([side(s,v,k,.005) for v in spaced(z,y,9)])
 strip('Outboard front duct',sidecuts,weave,k>0)
 tube([r[-1] for r in sidecuts],.005,lip,6)
 tube([side(t,z,k,.015) for t,z in curve([(-2.109,.162),(-1.954,.192),(-1.809,.20)],19)],.006,carbon,5)
 # The open end of the signature lamp blends into the intake and carbon nose.
 lampup=hermite([(.452,-2.209,-2.202),(.497,-2.213,-2.159),(.623,-2.217,-2.041),(.725,-2.23,-1.948),(.776,-2.261,-1.903),(.815,-2.281,-1.884),(.85,-2.221,-1.901),(.881,-2.122,-1.981),(.886,-2.054,-2.046)])
 def optic(x,a,h):
  l,b=lampup(float(x));return deck(l+(b-l)*a,k*x,h)
 # deep piano-black surround, lenticular head lamp, two ringed projector modules
 xset=spaced(.452,.886,65)
 strip('Lamp pod',[[optic(x,u,.007+.012*sin(u*pi)) for u in spaced(0,1,17)] for x in xset],piano,k<0)
 tube([optic(x,1,.009) for x in xset],.0066,air,8)
 tube([optic(x,0,.007) for x in xset],.0052,air,7)
 strip('Headlight lens',[[optic(x,q,.012+.015*sin(pi*q)) for q in spaced(.195,.931,9)] for x in spaced(.524,.868,38)],lightcase,k<0)
 for j,x in enumerate([.66,.719,.788]):
  t=float(lampup(x)[0]*.492+lampup(x)[1]*.508)
  h=top(t,x)+.0265
  a=np.array([k*x,sy(t,x)-.004,h])
  rad=[.013,.017,.022][j]
  tangent=np.array([k*.896,.418,.148]);tangent/=np.linalg.norm(tangent)
  up=np.array([-.115*k,.587,.803]);up-=tangent*np.dot(up,tangent);up/=np.linalg.norm(up)
  forward=np.array([.20*k,-.76,.64])
  def circ(r,at):return [a+forward*at+(tangent*cos(b)+up*sin(b))*r for b in ang(22)]
  strip('LED projector bezel',[circ(rad,-.013),circ(rad,.004),circ(rad*.84,.009),circ(rad*.72,.004)],steel,k<0,loop=True)
  strip('Cut glass projector',[circ(rad*.8,.003),circ(rad*.6,.007),circ(.001,.008)],lightcase,k<0,loop=True)
  tube(circ(rad*.76,.007),.00145,brightwhite if j==2 else steel,5,closed=True)
 for x in spaced(.57,.61,4):
  tube([optic(x,a,.029) for a in spaced(.35,.85,6)],.0024,alloy,5)
 # Two strokes of the running light form a long curved tick.
 light=[optic(x,.96,.014) for x in spaced(.463,.844,46)]
 light.extend([optic(x,q,.015) for x,q in curve([(.844,.96),(.866,.91),(.878,.64),(.868,.309),(.842,.067),(.815,.02)],39)][1:])
 tube(light,[.0019+.0042*sin(1.76*i/(len(light)-1)) for i in range(len(light))],brightwhite,9)
 tube([optic(x,.014,.016) for x in spaced(.456,.767,35)],.0026,steel,6)
 tube([N(x,z,.024) for x,z in curve([(.814,.504),(.802,.478),(.758,.425),(.706,.379)],25)],.0099,piano,7)
 # Outer winglet and knife edge of the carbon splitter.
 split=[N(x,.104,.057+.02*x) for x in spaced(0,.901,50)]+[Q for Q in curve([(k*.901,N(.901,.104,.075)[1],.104),(k*.919,-2.057,.11),(k*.954,-1.964,.112),(k*.963,-1.784,.114),(k*.953,-1.731,.131)],32)][1:]
 strip('Splitter',[[p,(p[0]*.949,p[1]+.105,p[2]+.004),(p[0]*.83,p[1]+.21,p[2]-.016)] for p in split],weave,k>0)
 tube(split,.0134,lip,9)
 tube([(p[0],p[1]+.008,p[2]-.018) for p in split],.007,air,7)
 # Flush tow cover and proximity sensors.
 for x in [.343,.513]:
  cx,cy,cz=N(x,.353 if x<.4 else .381,.026)
  cyl((cx,cy,cz),.012,.009,1,satin,19)
  cyl((cx,cy-.006,cz),.007,.004,1,black,17)
# Central model plate and registration mount
box((0,-2.301,.331),(.347,.022,.082),piano,.008,'Nose plate')
for i,bars in enumerate([[[(-.042,.313),(-.042,.351),(-.01,.351),(-.01,.335),(-.042,.335)]], [[(.011,.341),(.024,.351),(.024,.313)]]]):
 for line in bars:
  tube([(-x-.22*(z-.33),-2.314,z) for x,z in line],.0037,silver if i==0 else orange,6)
# Neutral heritage plate on the bonnet, with no OEM artwork.
strip('Enamel',[[deck(t,x,.004) for x in spaced(-.064,.064,9)] for t in [-2.167,-2.132]],piano,True)
for i in range(3):
 strip('Nose stripes',[[deck(t,(i-1)*.019+u+.26*(t+2.15),.006) for u in [-.005,.005]] for t in [-2.162,-2.138]],orange if i!=2 else silver,True)

# Rear clamshell. A single scalloped aperture wraps the exhaust and two radiators.
def rear(x,z,d=0):
 v=abs(x)
 u=sat((top(Z,x)-z)/.60)
 t=Z-trail(x)+.018*sin(pi*u*1.8)-.053*u*u-.09*u**3+d
 return (x,t,z)
def bez(x):return top(Z,x)-.025-.002*cos(x*9)
def shelf(x):
 x=abs(x)
 return .446-.012*(x/.7)**2+.016*smooth(x,.245,.517)
def pocket(x):
 return float(hermite([(0,.246),(.181,.256),(.244,.298),(.278,.343),(.337,.37),(.557,.373),(.646,.356),(.72,.281),(.784,.213),(.83,.18)])(abs(x))[0])
def lampcurve(u):
 return float(hermite([(.141,.861),(.189,.820),(.25,.778),(.348,.735),(.419,.713),(.462,.716),(.508,.755),(.565,.837),(.595,.873),(.621,.893),(.645,.893),(.67,.876),(.695,.845),(.710,.828),(.73,.807)])(u)[0])
for k in [-1,1]:
 def R(x,z,off=0):return rear(k*x,z,off)
 # Radiator surface and stepped painted rear corners.
 strip('Plenum black',[[R(x,.152+(top(Z,x)-.154)*v,-.046*sin(v*pi)-.014) for v in spaced(0,1,18)] for x in spaced(0,.936,58)],air,k<0)
 strip('Apron',[[R(x,top(Z,x)-v,dy) for v,dy in [(0,0),(.008,.004),(.017,.003),(.023,.001),(.031,-.012)]] for x in spaced(0,.939,82)],paint,k<0)
 # Gloss shoulder wraps the cut-out, turns over at the widest cross-section.
 pr=[]
 for z in spaced(.151,.685,62):
  x=lampcurve(z)
  xo=sx(Z,z)
  line=[]
  for frac in [0,.031,.12,.31,.53,.72,.85,.93,1.]:
   yy=z+min(0.,.649-z)*frac**3
   xx=x+(xo-x)*frac
   line.append(R(xx,yy,.009+.013*sin(pi*frac)))
  line[-1]=(k*xo,edge(Z),line[-1][2])
  pr.append(line)
 strip('Rear cheeks',pr,paint,k<0)
 strip('Fender seal',[[r[-1],(k*(abs(r[-1][0])-.016),edge(Z)-.011,r[-1][2])] for r in pr],paint,k<0)
 strip('Tail return',[[R(x,bez(x)-drop,-.004+.005*rise) for drop,rise in [(0,0),(.013,0),(.02,1)]] for x in spaced(.703,.936,45)],paint,k<0)
 # Y-shaped outer top, matched to the running light's widest point.
 cap1=[]
 for z in spaced(.642,.723,24):
  x=lampcurve(z);a=1.-smooth(z,.642,.72)
  cap1.append([R(x+(max(.942-x,.002))*p,z+(top(Z,x+(max(.942-x,.002))*p)-z)*p**1.7,.007+.006*sin(pi*p)) for p in spaced(0,1,12)])
 strip('Shoulder return',cap1,paint,k<0)
 # The mesh is built as actual narrow dark slats. Outer rows follow the lamp bore.
 def radiator_line(x):
  if x<.709:return shelf(x)
  return float(hermite([(.709,.448),(.724,.472),(.816,.551),(.881,.606),(.888,.632)])(x)[0])
 def ceiling(x):
  if x<=.79:return bez(x)-.014
  return float(hermite([(.79,bez(.79)-.014),(.823,.71),(.856,.678),(.888,.644)])(x)[0])
 def meshpoint(x,f,off=0):
  return R(x,radiator_line(x)+f*(ceiling(x)-radiator_line(x)),-.021-.042*sin(pi*f)**.72+off)
 strip('Heat screen',[[meshpoint(x,v) for v in spaced(0,1,20)] for x in spaced(.00,.885,76)],black,k<0)
 for j in range(16):
  f=.033+.0613*j
  strip('Grille lamina',[[meshpoint(x,v,.018) for v in [f-.008,f+.008]] for x in spaced(.158,.875,54)],satin,k<0)
 for x in spaced(.18,.878,49):
  strip('Grille web',[[meshpoint(xx,v,.017) for xx in [x-.00088,x+.00088]] for v in spaced(.03,.98,10)],satin,k<0)
 outline=[(x,bez(x)) for x in spaced(.008,.731,60)]+curve([(.731,bez(.731)),(.775,.744),(.825,.712),(.871,.679),(.894,.646),(.887,.616),(.851,.578),(.756,.51),(.72,.472),(.714,.445)],56)[1:]
 path=[R(x,z,.010) for x,z in outline]
 tube(path,.015,redcover,9)
 tube([R(x,z,.019) for x,z in outline],[.001+.0087*smooth(x,.032,.363) for x,z in outline],tail,9)
 # Fine, separately modelled LED chips run the length of the painted eyebrow.
 for x,z in outline[18::2]:
  if z>.505:
   a=R(x,z,.0225)
   ell(a,(.0049,.0034,.0058),redpixel,7)
 tube([R(lampcurve(h),h,.009) for h in spaced(.151,.449,24)],.009,lip,7)
 # Curved bumper, inset reflectors, undercut diffuser pocket and trim edge.
 strip('Satin bumper bridge',[[R(x,pocket(x)+(shelf(x)-pocket(x))*v,.016+.036*sin(pi*v*.85)) for v in [0,.055,.17,.4,.76,.923,.966,1]] for x in spaced(0,.734,79)],satin,k<0)
 strip('Air return below lamps',[[R(x,shelf(x)+dz,y) for dz,y in [(-.018,.033),(-.004,.036),(.0,.02),(.015,-.032),(.038,-.044)]] for x in spaced(.0,.716,61)],lip,k<0)
 tube([R(x,pocket(x)-.004,.014) for x in spaced(0,.807,65)],.0071,piano,7)
 tube([R(x,.404+.004*cos(x*11),.053) for x in spaced(.407,.632,26)],[.002+.0064*sin(pi*i/25)**.52 for i in range(26)],redcover,7)
 # Tall vanes feed the central double diffuser. The scimitar shape is visible in chase view.
 def floorZ(x):
  return float(hermite([(0,.166),(.11,.179),(.196,.192),(.228,.177),(.257,.104),(.279,.092),(.314,.203),(.342,.263),(.426,.287),(.546,.294),(.604,.28),(.697,.196),(.806,.124),(.864,.119)])(x)[0])
 floorp=[]
 for x in spaced(0,.865,97):
  z=floorZ(x);y=Z+.058-trail(x)*.91
  floorp.append([(k*x,1.47,.082),(k*x,1.685,.085),(k*x,y-.25,z*.48+.043),(k*x,y-.075,z*.88+.011),(k*x,y-.015,z),(k*x,y,z+.006),(k*x,y+.004,z+.017)])
 strip('Rear aero tunnels',floorp,weave,k>0)
 tube([r[-1] for r in floorp],.0064,lip,6)
 strip('Diffuser recess',[[R(x,floorZ(x)+.006,-.007),R(x,pocket(x),.011)] for x in spaced(0,.73,91)],black,k<0)
 for x in [.218,.303,.483,.663,.811]:
  b=Z+.061-trail(x);z=floorZ(x)
  pts=[(k*x,1.609,.075),(k*x,b-.073,.082),(k*x,b-.026,.103),(k*x,b,z+.018),(k*x,b-.132,z*.75+.027),(k*x,1.64,.111)]
  prism('Diffuser vane',pts,(k*.015,0,0),weave,.005)
  tube([(k*(x+.008),b-.03,.105),(k*(x+.008),b,z+.015)],.0036,lip,6)
 # Satin metal cut-off for the central exhaust.
 for i in [0,1]:
  x=.221+.078*i
  cyl(R(x,.395,.059),.012,.006,1,air,16)
 # Aperture for each active aero ram.
 box((k*.45,1.971,.791),(.156,.178,.046),piano,.017,'Wing pocket')
 box((k*.45,1.978,.813),(.111,.152,.016),air,.006,'Ram seat')
# Recessed single exhaust in its own heat shield, rounded trapezoid profiles.
outline=[(-.17,.644),(-.127,.649),(.127,.649),(.17,.644),(.189,.622),(.154,.537),(.122,.513),(-.122,.513),(-.154,.537),(-.189,.622),(-.17,.644)]
outline=curve(outline,55)[:-1]
def stack(scale,y,zoff=0):
 return [(x*scale,y-.22*x*x,.58+(z-.58)*scale+zoff) for x,z in outline]
strip('Titanium exhaust bezel',[stack(1.36,2.116),stack(1.24,2.159),stack(1.1,2.190),stack(1.04,2.206)],piano,loop=True)
strip('Single hot exhaust',[stack(1.065,2.199),stack(1.,2.22),stack(.948,2.226),stack(.877,2.22),stack(.855,2.152),stack(.814,2.105)],bullet,loop=True)
strip('Inner pipe',[stack(.881,2.202),stack(.01,2.195)],black,loop=True)
tube(stack(.999,2.223),.0036,steel,7,closed=True)
box((0.,2.197,.348),(.485,.034,.144),lip,.012,'Plate frame')
box((0.,2.216,.348),(.457,.009,.119),air,.006,'Plate')
# Custom seven-segment style plaque. All glyphs are drawn with the same small stock.
letters={'P':[[(0,0),(0,1),(.60,1),(.80,.82),(.79,.60),(.62,.48),(0,.48)]],
 '1':[[(.17,.79),(.51,1),(.51,0)],[(.18,0),(.84,0)]]}
for i,glyph in enumerate('P1'):
 for path in letters[glyph]:
  tube([(-.064+.066*i+.052*u+.012*v,2.224,.313+.072*v) for u,v in path],.0047,silver if i==0 else orange,7)
for k in [-1,1]:
 for x in [.19]:
  cyl((k*x,2.223,.348),.006,.006,1,alloy,9)
 for x in [.433,.465]:
  tube([(k*x,1.926,.78),(k*x,1.97,.828)],.0205,steel,12)
# Linked telescoping piston mesh, animated around its base by the vehicle script.
group='Rams'
origins[group]=(0,1.954,.752)
for k in [-1,1]:
 for x,t,degree in [(.424,1.942,.049),(.477,1.971,.031)]:
  cyl((k*x,1.954,.7965),.0119,.089,2,alloy,18)
  cyl((k*x,1.954,.7725),.0155,.041,2,bullet,18)
group='Wing'
origins[group]=(0,2.005,.885)
for k in [-1,1]:
 topblade=[];bottomblade=[]
 for x in spaced(0,.832,67):
  q=x/.832
  c=1.993+.035*cos(q*2*pi)-.027*q
  depth=.347-.051*q*q+.012*cos(q*2*pi)
  z=.872-.022*sin(q*pi*1.23)+.017*q**3
  z+=.041*smooth(q,.85,1.)
  upper=[];lower=[]
  for v in [-.005,0,.026,.066,.154,.26,.40,.58,.71,.85,.937,.975,.997,1.]:
   y=c+depth*(v-.45)
   m=z-.016*cos(v*pi*.9)+.027*max(v,0.)**2.9
   thick=.008+.021*max(0.,sin(v*pi))**.57*(1-.38*v)
   upper.append((k*x,y,m+thick));lower.append((k*x,y,m-thick))
  topblade.append(upper);bottomblade.append(lower)
 strip('Deformable airfoil',topblade,paint,k<0)
 strip('Carbon underside',bottomblade,lip,k>0)
 strip('End cap',[topblade[-1],bottomblade[-1]],paint,k>0)
 strip('Trailing edge',[[row[-1],lo[-1]] for row,lo in zip(topblade,bottomblade)],paint,k>0)
 strip('Leading edge',[[row[0],lo[0]] for row,lo in zip(topblade,bottomblade)],paint,k<0)
 tube([r[-1] for r in topblade],.0038,lip,6)
 # Side brackets carry the airfoil on the tops of the lifting rams.
 box((k*.451,1.982,.843),(.133,.133,.025),paint,.012,'Pivot plate')
 for x in [.425,.474]:
  cyl((k*x,2.003,.841),.026,.022,0,steel,20)
  cyl((k*x,2.003,.841),.012,.028,0,bright,9)
# Centre brake light in the bottom of the main plane.
tube([(x,2.213,.907-.012*(x/.174)**2) for x in spaced(-.157,.157,27)],.004,center,7)
group='Body'

# Five bifurcating spokes, ceramic discs, independent calipers and separate wheel origins.
for rearaxle in [False,True]:
 for k in [-1,1]:
  s=1.335 if rearaxle else -1.335
  width=.315 if rearaxle else .245
  r=.349 if rearaxle else .327
  rr=.259 if rearaxle else .246
  cx=k*(.802 if rearaxle else .829)
  c=(cx,s,r+.003)
  key=('R' if rearaxle else 'F')+('R' if k>0 else 'L')
  group='Wheel'+key;origins[group]=c
  h=width*.5
  def W(x,y=0,z=0):return (cx+k*x,s+y,c[2]+z)
  def ring(points,m,n=72):spin(c,[(k*x,v) for x,v in points],0,m,n)
  ring([(-h+.009,rr-.005),(-h-.002,rr+.02),(-h+.001,r-.024),(-h+.011,r-.01),(-h+.026,r-.003),(-h+.038,r-.001),(0,r),(h-.039,r-.001),(h-.022,r-.004),(h-.009,r-.011),(h+.0005,r-.026),(h+.002,r-.043),(h-.001,rr+.004),(h-.005,rr-.008)],rubber,84)
  for rad in [rr+.006,rr+.009,r-.02,r-.025]:
   ring([(h+.0004,rad-.0013),(h+.002,rad-.001),(h+.0025,rad),(h+.0003,rad+.0015)],wall)
  for t in [-.43,-.12,.16,.46]:
   ring([(t*h-.004,r-.0001),(t*h+.003,r-.00005)],black,68)
  ring([(-h+.017,rr-.029),(-h+.013,rr-.008),(-h+.017,rr-.003),(h-.014,rr+.001),(h+.002,rr+.002),(h+.004,rr-.004),(h+.002,rr-.01),(h-.026,rr-.016),(-h+.023,rr-.019)],bullet,84)
  ring([(h+.003,rr-.002),(h+.005,rr-.0035),(h+.005,rr-.0055)],steel,84)
  ring([(h-.027,rr-.018),(h-.07,rr-.02),(h-.083,rr-.028)],weave)
  ring([(h-.074,.023),(h-.063,.081),(h-.048,.076),(h-.023,.067),(h-.014,.045),(h-.013,.008)],bullet,56)
  for j in range(5):
   theta=2*pi*j/5+.07
   for u in [-1,1]:
    rows=[]
    for rad,dep,width0,turn in [(.041,-.025,.020,.005),(.068,-.032,.016,.011),(.105,-.024,.012,.023),(.164,-.009,.009,.048),(.223,-.004,.008,.060),(rr-.016,-.002,.011,.062),(rr-.006,-.004,.015,.061)]:
     row=[]
     for w0,off in [(-1,-.026),(-1,-.008),(-.91,-.002),(-.69,0),(.68,0),(.99,-.003),(1.,-.011),(.91,-.028)]:
      v=turn*u+width0*w0
      row.append(W(h+dep+off,rad*cos(theta)-v*sin(theta),rad*sin(theta)+v*cos(theta)))
     rows.append(row)
    strip('Twin leg',rows,bullet,loop=True)
    strip('Diamond cut edge',[[r0[2],r0[3]] for r0 in rows],steel)
   cyl(W(h-.012,.047*cos(theta+.6),.047*sin(theta+.6)),.0108,.012,0,black,15)
   cyl(W(h-.005,.047*cos(theta+.6),.047*sin(theta+.6)),.0063,.009,0,steel,6)
  cyl(W(h-.011),.030,.012,0,piano,34)
  cyl(W(h-.004),.021,.009,0,carbon,34)
  tube([W(h+.002,-.012,-.005),W(h+.002,-.009,.0),W(h+.002,.012,.005)],.0024,alloy,5)
  rad=.191 if rearaxle else .195
  cyl(W(h-.079),rad,.024,0,disc,72,.003)
  for rv in [.105,.137,.171,rad-.002]:
   ring([(h-.066,rv),(h-.066,rv+.0014)],steel)
  for j in range(21):
   for i in range(3):
    a=j*2*pi/21+.046*i;rv=.128+.024*i
    cyl(W(h-.066,rv*cos(a),rv*sin(a)),.0046,.003,0,black,7)
  group='Caliper'+key;origins[group]=c
  pos=1 if rearaxle else -1
  box(W(h-.076,.162*pos,.011),(.062,.084,.198),cal,.021,'Carbon ceramic caliper')
  for n in range(3):
   box(W(h-.043,.165*pos,.043-.026*n),(.004,.018,.007),weave,.001)
group='Body'
# Reuse the project's isolated GLB exporter. The only animated objects are the nine
# wheel / caliper / chassis nodes and two active rear wing assemblies.
export=lib[lib.index('# Evaluate bevels once.'):]
export=export.replace('Studio/FXXK.blend','Studio/P1.blend').replace('Game/Art/FXXK.glb','Game/Art/P1.glb')
exec(compile(export,__file__,'exec'))
