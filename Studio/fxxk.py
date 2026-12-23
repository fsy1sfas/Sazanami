"""Sazanami | body buck in metres. Coordinates x right, s towards rear, z up."""
import bpy, math, os, random, sys, bmesh
from math import *
from mathutils import Vector, Matrix
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
M={}
def material(name,hexcode,r=.28,m=.0,coat=0,em=0):
 a=bpy.data.materials.new(name)
 a.use_nodes=True
 a.use_backface_culling=False
 c=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
 a.diffuse_color=c
 sh=a.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',c),('Metallic',m),('Roughness',r),('Coat Weight',coat),('Coat Roughness',.095),('Emission Color',c),('Emission Strength',em)]:
  if k in sh.inputs:sh.inputs[k].default_value=v
 M[name]=a
 return name
red=material('Rosso','e20813',.215,.37,1)
darkred=material('Garnet','73050c',.24,.3,.6)
black=material('Cavities','060708',.88,.01)
carbon=material('Carbonio','1f2024',.37,.39,.22)
rubber=material('Slick','202126',.64,.02)
wall=material('Sidewall','18191d',.51,.05)
roof=material('Nero','111520',.15,.48,.88)
glass=material('Crystal','17232e',.092,.46,.94)
bay=material('EngineCrystal','121923',.16,.42,.6)
alloy=material('Forged','c3c5ca',.23,.87,.3)
bright=material('Polished','c5c6c7',.20,.94,.45)
steel=material('Machined','57565b',.37,.85)
disc=material('Ceramic','454348',.53,.63)
silver=material('Argento','eceff2',.25,.42,.56)
lamp=material('Drl','e7f6ff',.14,.2,.4,3.)
tail=material('TailLED','ff1511',.19,.2,.48,3.)
center=material('RainLED','ff2012',.22,.15,.5,1.5)
amber=material('Giallo','ffd01b',.32,.15,.4)
green=material('Verde','159854',.3,.1)
grill=material('Perforated','2b2d32',.42,.6)
leather=material('Alcantara','2f3034',.74,.01)
copper=material('Inconel','9d775d',.27,.83)
def vec(p):return Vector((p[0],-p[1],p[2]))
group='Body'
parts={}
def mesh(name,vs,faces,mat,smooth=True,bev=0):
 me=bpy.data.meshes.new(name)
 me.from_pydata([vec(p) for p in vs],[],faces);me.update()
 ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob)
 me.materials.append(M[mat])
 if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 if bev:
  md=ob.modifiers.new("Edge catches","BEVEL");md.width=bev;md.segments=3;md.limit_method='ANGLE';md.angle_limit=.43;md.harden_normals=True
  md=ob.modifiers.new('Weighted','WEIGHTED_NORMAL');md.keep_sharp=True
 parts.setdefault(group,[]).append(ob)
 return ob
def strip(name,rows,mat,rev=False,loop=False,smooth=True,bev=0):
 w=len(rows[0]);v=[p for row in rows for p in row];fs=[]
 for j in range(len(rows)-1):
  for i in range(w if loop else w-1):
   a=j*w+i;b=j*w+(i+1)%w
   f=(a,b,b+w,a+w);fs.append(f[::-1] if rev else f)
 return mesh(name,v,fs,mat,smooth,bev)
def prism(name,pts,shift,mat,bev=0):
 a=np.array(pts,dtype=float);b=a+shift;n=len(a)
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
 fs+=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 ob=mesh(name,list(a)+list(b),fs,mat,False,bev)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
 return ob
def box(c,d,m,b=0,n='Part'):
 x,t,z=c;u,v,w=[a*.5 for a in d]
 return prism(n,[(x-u,t-v,z-w),(x+u,t-v,z-w),(x+u,t+v,z-w),(x-u,t+v,z-w)],(0,0,w*2),m,b)
def tube(ps,r,mat,n=8,name='Bead',closed=False):
 ps=np.array(ps,dtype=float);rows=[];last=None
 for i,p in enumerate(ps):
  tang=ps[(i+1)%len(ps) if closed else min(i+1,len(ps)-1)]-ps[i-1 if closed or i else 0]
  tang/=max(1.e-7,np.linalg.norm(tang))
  if last is None: last=np.eye(3)[np.argmin(np.abs(tang))]
  ax=np.cross(tang,last);ax/=max(1.e-7,np.linalg.norm(ax));other=np.cross(ax,tang);last=other
  rr=r[i] if isinstance(r,(tuple,list)) else r
  rows.append([p+rr*(cos(a)*ax+sin(a)*other) for a in ang(n)])
 if closed:rows.append(rows[0])
 return strip(name,rows,mat,loop=True)
def ang(n):return [2*pi*i/n for i in range(n)]
def spaced(a,b,n):return np.linspace(a,b,n)
def spin(c,profile,axis,mat,n=48,name='Lathe'):
 rows=[]
 for dep,r in profile:
  rows.append([tuple(c[k]+(dep if k==axis else r*(cos(a) if k==(axis+1)%3 else sin(a))) for k in range(3)) for a in ang(n)])
 return strip(name,rows,mat,loop=True)
def cyl(c,r,h,axis,mat,n=40,b=.001):
 b=min(h*.3,b,r*.3)
 return spin(c,[(-h/2,.00001),(-h/2,r-b),(-h/2+b,r),(h/2-b,r),(h/2,r-b),(h/2,.00001)],axis,mat,n)
def ell(c,d,m,n=20):
 rows=[]
 for a in spaced(-pi*.499,pi*.499,n//2+1):
  rows.append([(c[0]+d[0]*cos(a)*cos(b),c[1]+d[1]*cos(a)*sin(b),c[2]+d[2]*sin(a)) for b in ang(n)])
 return strip('Fairing',rows,m,loop=True)
def hermite(keys):
 a=np.asarray(keys,float);u=a[:,0];p=a[:,1:]
 h=np.diff(u);d=np.diff(p,axis=0)/h[:,None];m=np.empty_like(p);m[0]=d[0];m[-1]=d[-1]
 m[1:-1]=(d[:-1]+d[1:])*.5
 m[1:-1]=np.where(d[:-1]*d[1:]<=0,0,np.sign(m[1:-1])*np.minimum(abs(m[1:-1]),np.minimum(abs(d[:-1]),abs(d[1:]))*2.5))
 def interp(s):
  i=int(np.clip(np.searchsorted(u,s)-1,0,len(u)-2));x=max(0,min(1,(s-u[i])/h[i]))
  return p[i]*(2*x**3-3*x*x+1)+p[i+1]*(-2*x**3+3*x*x)+h[i]*x*(1-x)*((1-x)*m[i]-x*m[i+1])
 return interp
def curve(ps,N=40):
 l=[0.]
 for a,b in zip(ps[:-1],ps[1:]):l.append(l[-1]+math.dist(a,b))
 f=hermite([[a,*p] for a,p in zip(l,ps)])
 return [f(t) for t in spaced(0,l[-1],N)]
def blade(name,pts,m,w=.004):
 return prism(name,pts,(0,0,-w),m,min(.002,w*.32))
# Body sections from nose to closing panel: half-width, central surface, inner crease, fender crown, edge, waist inset.
profile=hermite([
 (-2.485,.105,.402,.394,.39,.388,0),(-2.43,.46,.432,.406,.398,.382,.00),
 (-2.32,.755,.472,.449,.437,.405,.005),(-2.19,.885,.510,.488,.506,.457,.022),
 (-1.98,.954,.572,.543,.602,.542,.022),(-1.75,.980,.629,.599,.701,.638,.012),
 (-1.54,.994,.669,.637,.758,.708,.004),(-1.325,1.002,.705,.672,.788,.735,.0),
 (-1.08,.985,.738,.708,.77,.691,.016),(-.90,.954,.751,.734,.73,.652,.034),
 (-.72,.939,.757,.749,.723,.645,.058),(-.38,.927,.769,.754,.738,.666,.104),
 (-.04,.923,.792,.784,.751,.681,.126),(.24,.924,.837,.808,.755,.663,.14),
 (.52,.946,.878,.843,.739,.607,.15),(.72,.974,.917,.835,.727,.554,.1),
 (.9,.993,.942,.822,.764,.671,.026),(1.115,1.019,.920,.795,.797,.751,.008),
 (1.325,1.025,.884,.789,.82,.77,0),(1.55,1.016,.849,.778,.838,.762,0),
 (1.78,.997,.821,.768,.837,.722,.004),(1.99,.97,.808,.779,.827,.706,.008),
 (2.125,.936,.836,.822,.821,.704,0),(2.19,.882,.855,.835,.809,.72,0)])
def arch(s):
 d=abs(abs(s)-1.325);r=.397 if s>0 else .382
 if d<r:return (.365 if s>0 else .345)+sqrt(max(.0,r*r-d*d))
 if d<r+.033:return .107+(.258 if s>0 else .238)*(1-(d-r)/.033)**2
 return .105
def topsection(s):
 w,c,i,f,edge,d=profile(s)
 a=max(0,1-abs(s+1.82)/.96);b=max(0,1-abs(s-1.24)/.7)
 return [(0,c),(.16*w,c-.004),(.34*w,c+(i-c)*.38-.009*a),(.52*w,i),(.614*w,i+(f-i)*.18-.012*a-.057*b),(.714*w,i+(f-i)*.65-.008*b),(.824*w,f-.005),(.87*w,f),(.918*w,f-.005),(.96*w,f+(edge-f)*.24),(.99*w,f+(edge-f)*.61),(w,edge)]
def top(s,u):
 row=topsection(s);return float(np.interp(abs(u),[p[0] for p in row],[p[1] for p in row]))
def side_row(s):
 w,c,i,f,e,d=profile(s);low=arch(s);e=max(e,low+.017)
 low=max(low,.105+max(0,(-s-1.76)*.064)+max(0,(s-1.75)*.14))
 return [(w,e),(w+.002,e*.89+low*.11),(w-.004-d*.23,.74*e+.26*low),(w-.016-.75*d,.52*e+.48*low),(w-.022-d,.34*e+.66*low),(w-.018-.73*d,.29*e+.71*low),(w-.007-d*.22,.165*e+.835*low),(w-.004,low+.024),(w-.012,low+.005),(w-.029,low),(w-.080,low+.002)]
def side(s,z):
 q=side_row(s)[:9][::-1];return float(np.interp(z,[p[1] for p in q],[p[0] for p in q]))
ss=sorted(set(list(spaced(-2.485,2.19,171))+[-2.47,-2.46,-2.455]+[float(sign*1.325+r*sin(a)) for sign,r in [(-1,.382),(1,.397)] for a in spaced(-pi/2,pi/2,43)]+[sign*1.325+v*(r+k) for sign,r in [(-1,.382),(1,.397)] for v in [-1,1] for k in [.003,.008,.015,.024,.034]]))
# Keep the arches high enough at the fender shoulder.
def fullrow(s):
 r=topsection(s);sidep=side_row(s)
 for j in range(7,len(r)):
  x,z=r[j];r[j]=(x,max(z,sidep[0][1]+(.012 if j<11 else 0)))
 return r[:-1]+sidep
for sign in [-1,1]:
 q=lambda x,s,z:(sign*x,s,z)
 strip('Clamshell',[[q(x,s,z) for x,z in fullrow(s)] for s in ss],red,sign>0)
 strip('Inner return',[[q(x,s,z),q(x*.62,s,.127)] for s in ss for x,z in [fullrow(s)[-1]]],black,sign>0)
 for rear in [-1,1]:
  cx=1.325*rear;r=.397 if rear>0 else .382
  sl=[s for s in ss if abs(s-cx)<r+.033]
  strip('Wheel well', [[q(fullrow(s)[-1][0],s,arch(s)-.002),q(.585,s,arch(s)-.002)] for s in sl],black)
  strip('Wheel arch lip',[[q(fullrow(s)[-2][0],s,arch(s)),q(fullrow(s)[-2][0]-.012,s,arch(s)-.011)] for s in sl],carbon)
 # lower sill
 strip('Rocker',[[q(side(s,.14)-.07,s,.143),q(side(s,.14)+.037,s,.116),q(side(s,.14)+.052,s,.081),q(side(s,.14)-.025,s,.076)] for s in spaced(-.915,.90,38)],carbon,sign<0)
 # scooped side intake over door
 opening=[(.19,.656),(.37,.620),(.52,.56),(.732,.478),(.898,.415),(.81,.38),(.616,.351),(.456,.355),(.353,.393),(.29,.51)]
 def sidepatch(name,coords,mat,offset=.009):
  center_s=sum(p[0] for p in coords)/len(coords);center_h=sum(p[1] for p in coords)/len(coords)
  rows=[]
  for k in spaced(.001,1,13):
   row=[]
   for s,z in coords:
    s=center_s+(s-center_s)*k;z=center_h+(z-center_h)*k
    row.append(q(side(s,z)+offset,s,z))
   rows.append(row)
  strip(name,rows,mat,sign<0,True)
 sidepatch('Intake well',opening,black,.012)
 sidepatch('Inlet web',[(.385,.54),(.768,.405),(.688,.38),(.475,.375),(.407,.412)],grill,.016)
 # door shutline and side number. Spline ribbons follow physical panels.
 def ribbon(keys,m,delta=.009):
  f=hermite(keys)
  rows=[]
  for s in spaced(keys[0][0],keys[-1][0],95):
   z,h=f(s)
   rows.append([q(side(s,v)+delta,s,v) for v in spaced(z-h*.5,z+h*.5,5)])
  strip('Side livery',rows,m,sign<0)
 ribbon([(-.99,.573,.085),(-.89,.514,.087),(-.74,.408,.063),(-.56,.321,.043),(-.36,.286,.033),(.03,.305,.031),(.38,.345,.029),(.69,.393,.026),(.912,.442,.014)],silver,.018)
 for a,mat in enumerate([green,silver,red]):
  t=-.937+.04*a
  sidepatch('Tricolore',[(t,.47),(t+.039,.476),(t+.041,.493),(t,.49)],mat,.025)
 for m,b in [(silver,.009),(roof,0)]:
  def digit(s,z):
   if sign>0:s=-1.055-s
   return q(side(s,z)+(.027 if not b else .022),s,z)
  def badge(poly):
   a=np.array(poly,float);cen=a.mean(axis=0);a=cen+(a-cen)*(1+b*9)
   num=[(s+.39*(z-.46),z) for s,z in a]
   if sign>0:num=[(-1.055-s,z) for s,z in num]
   sidepatch('Race number',num,m,.025 if b==0 else .019)
  badge([(-.682,.61),(-.57,.617),(-.575,.398),(-.665,.39),(-.659,.556),(-.701,.551)])
  # zero built as a closed ring
  rows=[]
  for i in range(33):
   a=i*pi/16;u=copysign(abs(cos(a))**.46,cos(a));v=copysign(abs(sin(a))**.46,sin(a))
   line=[]
   for w,h in [(.151+b,.113+b),(.078-b,.049-b)]:
    s=-.376+u*w;z=.523+h*v+.077*(s+.376);s+=.385*(z-.46)
    line.append(digit(s,z))
   rows.append(line)
  strip('Zero',rows,m)
 for pts in [[(.273,.751),(.255,.649),(.229,.5),(.196,.317),(.153,.112)],[(-.81,.715),(-.863,.62),(-.89,.553)]]:
  tube([q(side(s,z)+.006,s,z) for s,z in curve(pts,32)],.0028,black,6)
 # fuel cap, wing shield
 def shield(s,z):
  a=[(s-.043,z+.033),(s,z+.04),(s+.043,z+.033),(s+.034,z-.012),(s,z-.052),(s-.034,z-.012)]
  sidepatch('Shield border',a,carbon,.012)
  sidepatch('Shield',[(s+(u-s)*.88,z+(v-z)*.88) for u,v in a],amber,.015)
  tube([q(side(s+u,z+v)+.019,s+u,z+v) for u,v in [(-.01,.015),(.004,.018),(-.003,.004),(.012,-.013),(.002,-.031)]],.005,black,5)
 shield(-.87,.659)
 for s,z in [(.857,.656)]:
  tube([q(side(y,h)+.007,y,h) for y,h in curve([(.72,.715),(.701,.692),(.747,.65),(.85,.569),(.907,.534)],23)], [.003+.011*sin(i*pi/22) for i in range(23)],black,7)
box((0,-.05,.119),(1.47,3.93,.096),black,.035,'Undertray')

# Greenhouse: shaped cross-section, swept pillars and rear engine glass.
can=hermite([(-1.26,.38,.713,.705,.70),(-1.15,.598,.755,.734,.70),(-.94,.699,.829,.787,.716),(-.61,.747,.985,.86,.736),(-.30,.747,1.102,.924,.755),(-.08,.733,1.154,.965,.771),(.151,.707,1.16,.973,.792),(.398,.666,1.134,.955,.82),(.53,.632,1.116,.949,.839),(.84,.543,1.052,.91,.834),(1.16,.449,.991,.88,.805),(1.51,.364,.922,.836,.784),(1.80,.291,.857,.807,.771),(1.954,.222,.807,.793,.77)])
def canopy(s,u,off=0):
 w,h,shoulder,base=can(s);v=abs(u)
 # round over the roof, roll out into sill
 k=1-max(0,1-v**3.75)**.68
 z=h-(h-base)*k-.016*v*v
 z=max(top(s,w*v)-.008,z)
 return (u*w,s,z+off)
def band(name,st,en,u1,u2,mat,dz=.0,n=44,m=16):
 return strip(name,[[canopy(t,a,dz) for a in spaced(u1,u2,m)] for t in spaced(st,en,n)],mat,True)
band('One piece screen',-1.23,.49,-1,1,glass,0,61,55)
band('Enamel roof',-.234,.492,-.758,.758,roof,.003,34,37)
band('Frame',.486,1.95,-1,1,red,0,57,57)
band('V12 cover',.492,1.898,-.686,.686,bay,.006,45,29)
for k in [-1,1]:
 q=lambda x,s,z:(k*x,s,z)
 # Roof rails, silver window outlines and A-pillar
 band('Roof cant',-.268,.49,k*.717,k*.789,roof,.006,36,5)
 for a,b in [(.738,.836),(.836,.9)]:
  band('Side extractor',.504,1.848,k*a,k*b,carbon if a==.738 else silver,.009,47,6)
 strip('Window surround',[[canopy(s,k*a,.007) for a in [.956,.968,.977,.99,1]] for s in spaced(-1.057,.5,72)],silver)
 strip('Windshield pillar',[[canopy(s+x,k*(.713+.267*u),.008) for x in [-.046,.0,.035]] for u in spaced(0,1,32) for s in [-.246-.620*u**1.33]],roof)
 strip('Quarter window',[[canopy(.34+x-.024*u,k*(.756+.207*u),.011) for x in [-.014,.012]] for u in spaced(0,1,16)],carbon)
 for t in [.483,-.254]:
  tube([canopy(t,k*a,.006) for a in spaced(0,.751,25)],.0025,black)
 for u in [.67,.735]:
  tube([canopy(t,k*u,.012) for t in spaced(.51,1.864,44)],.0045,black)
 for t in np.arange(.566,1.78,.044):
  tube([canopy(t+v*.018,k*(.696+.118*v),.012) for v in (0,.5,1)],.002,grill,4)
 # V12 intake covers under the back glass and dark bands
 for i in range(6):
  t=.858+.093*i
  strip('Plenum',[[canopy(t+y,k*v,.009+.006*sin((v-.13)*pi/.405)) for v in spaced(.13,.535,8)] for y in [-.034,-.026,.026,.034]],steel if i>3 else carbon)
 tube([canopy(s,k*.046,.012) for s in spaced(.62,1.71,26)],.009,darkred)
 tube([canopy(s,k*.545,.013) for s in spaced(.725,1.625,22)],.006,steel)
 for s in [.57,.93,1.36,1.73]:
  a=canopy(s,k*.638,.015);cyl(a,.011,.005,2,steel,14)
 # Mirror stanchions with sculpted pods
 arm=[q(.713,-.669,.775),q(.79,-.666,.798),q(.931,-.693,.884),q(1.079,-.675,.927)]
 tube(curve(arm,16),[.023-i*.00068 for i in range(16)],carbon,10)
 ell(q(1.102,-.674,.95),(.101,.076,.072),roof,26)
 ell(q(1.102,-.627,.95),(.087,.028,.054),steel,22)
 ell(q(1.102,-.606,.95),(.078,.014,.047),glass,22)
 tube([q(1.102+.087*cos(a),-.624,.95+.055*sin(a)) for a in ang(32)],.004,carbon,6,closed=True)
 # Flying buttress intake and silver fender graphic
 def topstrip(name,keys,mat,off=.008):
  f=hermite(keys);rows=[]
  for s in spaced(keys[0][0],keys[-1][0],56):
   a,b=f(s)
   rows.append([q(x,s,top(s,x)+off) for x in spaced(a,b,10)])
  strip(name,rows,mat,k>0)
 topstrip('Haunch inlet',[(.725,.68,.686),(.892,.628,.806),(1.108,.565,.737),(1.469,.526,.648),(1.775,.547,.564)],black,.009)
 topstrip('Haunch livery',[(.891,.812,.817),(1.095,.766,.97),(1.29,.697,.96),(1.583,.683,.872),(1.766,.714,.727)],silver,.010)
 topstrip('Front fender livery',[(-2.187,.601,.675),(-2.01,.617,.783),(-1.79,.619,.81),(-1.484,.604,.759),(-1.266,.609,.692),(-1.128,.646,.67)],silver,.011)
 topstrip('Lamp mask',[(-2.209,.541,.67),(-2.162,.605,.74),(-2.115,.689,.769),(-2.039,.759,.796),(-1.893,.811,.818)],roof,.015)
 topstrip('Running lights',[(-2.19,.6,.673),(-2.159,.652,.725),(-2.135,.716,.754),(-2.104,.753,.765)],lamp,.019)
 topstrip('Hood slits',[(-2.212,.235,.245),(-2.049,.271,.324),(-1.882,.362,.37)],black,.008)
 topstrip('Central release',[(-2.132,.014,.038),(-1.955,.020,.262),(-1.68,.011,.389),(-1.502,.01,.426),(-1.224,.008,.497),(-1.148,.008,.454)],carbon,.007)
 topstrip('Hood pinstripe',[(-2.48,.058,.075),(-2.395,.117,.147),(-2.16,.294,.322),(-1.811,.44,.464),(-1.296,.551,.567),(-1.088,.597,.614)],silver,.015)
 for s in [-1.859,-1.785,-1.711,-1.637,-1.563,-1.489,-1.415]:
  w=.31+(s+1.859)*.24
  tube([q(v,s,top(s,v)+.011) for v in spaced(.048,w,13)],.005,grill,5)
 for t in [-1.669,-.978]:
  tube([q(x,t,top(t,x)+.0024) for x in spaced(.55,.926,21)],.0018,darkred,5)
 # Inset carbon radiator inlets and cheeks up to leading edge
 def nose(x):
  return -2.485+.046*(x/.445)**2+.139*(x/.887)**4+.076*(x/.887)**8
 rows=[]
 for x in spaced(0,.908,56):
  s=nose(x);z=top(s,x)
  ss0=float(np.interp(x,[.105,.46,.755,.885,.954],[-2.485,-2.43,-2.32,-2.19,-1.98]))
  rows.append([q(x,ss0+.02,top(ss0+.02,x)-.004),q(x,s,z-.013),q(x,s-.012,z-.034),q(x,s-.003,.352+.027*x),q(x,s+.041,.31+.025*x),q(x,s+.094,.196),q(x,s+.02,.176),q(x,s-.004,.147),q(x,s,.126)])
 strip('Nose bowl',rows,red,k>0)
 rows=[]
 for x in spaced(.066,.842,57):
  s=nose(x)-.044-.026*x;f=max(0,sin(pi*(x-.066)/.776))**.30
  lo=.196-.027*f;hi=.236+.113*f
  rows.append([q(x,s-.013,lo),q(x,s-.003,lo+.016),q(x,s-.003,hi-.015),q(x,s-.009,hi)])
 strip('Radiator',rows,black,k>0)
 for x in spaced(.117,.817,31):
  f=max(0,sin(pi*(x-.066)/.776))**.30
  tube([q(x,nose(x)-.054-.026*x,.206-.028*f),q(x,nose(x)-.054-.026*x,.22+.112*f)],.002,grill,4)
 for x in [.096,.613,.81]:
  tube([q(x,nose(x)-.064-.026*x,.182),q(x-.039,nose(x-.039)-.064-.026*x,.342)],.014,carbon,8)
 # sweeping splitter
 rows=[]
 for x in spaced(0,.945,65):
  s=nose(x);v=.10+.022*x+.092*max(0,(x-.81)/.135)
  rows.append([q(x,s+.27,.098),q(x,s-.041,v-.024),q(x,s-.052,v),q(x,s-.036,v+.014),q(x,s+.097,v+.047)])
 strip('Front splitter',rows,carbon,k>0)
 strip('Splitter line',[[q(x,nose(x)-.044,.112+.024*x),q(x,nose(x)+.008,.131+.024*x)] for x in spaced(0,.812,48)],silver,k>0)
 # panel seams and skirt flick
 prism('Canard',[q(.932,-2.102,.13),q(.974,-2.009,.207),q(.985,-1.949,.218),q(.992,-1.83,.133),q(.981,-1.75,.114)],(k*.019,0,0),carbon,.006)
# windshield wiper, nose roundel and air intake
tube([canopy(t,.55*(t+1.22),.015) for t in spaced(-1.143,-.37,30)],.008,carbon,7)
tube([canopy(t,.55*(t+1.22)-.048,.012) for t in spaced(-.902,-.288,26)],.006,black,7)
box((0,-2.336,top(-2.336,0)+.013),(.049,.063,.011),amber,.004,'Nose badge')
tube([(0,s,top(s,0)+.022) for s in [-2.353,-2.32]],.006,black,5)
prism('Telemetry fin',[(-.019,.217,1.152),(-.019,.345,1.194),(-.019,.422,1.194),(-.019,.43,1.138)],(.038,0,0),carbon,.009)
# Rear fenders / central active lip
for k in [-1,1]:
 q=lambda x,s,z:(k*x,s,z)
 # Thin rising blade grown into outside haunch, terminating in a black wing.
 finrows=[]
 for s,u,v,base,crest in [(1.26,.789,.948,.797,.816),(1.45,.777,.986,.792,.844),(1.66,.812,.999,.774,.889),(1.875,.876,.994,.732,.988),(2.07,.914,.984,.721,1.067),(2.178,.926,.976,.762,1.102),(2.272,.944,.968,.928,1.12),(2.346,.958,.966,1.101,1.127)]:
  finrows.append([q(u,s,base),q(u+.32*(v-u),s,base+(crest-base)*.34),q(v-.022,s,crest-.014),q(v-.011,s,crest),q(v,s,crest-.005),q(v+.003,s,base+.047),q(v-.009,s,base-.017),q(u,s,base-.015)])
 strip('Flying fence',finrows,red,k>0,True)
 wing=[]
 for x in spaced(.706,.969,10):
  a=(x-.706)/.263
  wing.append([q(x,s-.011*a,z-.035*a) for s,z in [(2.082,1.086),(2.086,1.096),(2.13,1.108),(2.211,1.117),(2.336,1.147),(2.346,1.143),(2.302,1.126),(2.175,1.087),(2.105,1.077)]])
 strip('Bi-plane wing',wing,carbon,k>0,True)
 prism('Tip plate',[q(.7,2.057,1.076),q(.7,2.079,1.116),q(.7,2.34,1.159),q(.7,2.295,1.079),q(.7,2.257,1.051),q(.7,2.103,1.051)],(k*.009,0,0),carbon,.006)
 for s in [2.111,2.213]:cyl(q(.697,s,1.084),.006,.012,0,alloy,10)
 # tail fairing
 rows=[]
 for x in spaced(0,.744,53):
  d=(x/.744)**2
  rows.append([q(x,2.071,.808-.041*d),q(x,2.144,.854-.02*d),q(x,2.225-.043*d,.878-.032*d),q(x,2.249-.046*d,.862-.035*d),q(x,2.256-.048*d,.825-.025*d),q(x,2.244-.044*d,.769-.028*d),q(x,2.20-.028*d,.696+.012*d),q(x,2.139,.685)])
 strip('Rear airbrake',rows,red,k<0)
 strip('Silver lip',[[q(x,2.248-.046*d,.868-.034*d),q(x,2.256-.046*d,.846-.032*d),q(x,2.258-.048*d,.84-.031*d)] for x in spaced(0,.735,48) for d in [(x/.744)**2]],silver)
 # recess, tail lamps
 rows=[]
 for x in spaced(.707,.967,27):
  a=(x-.707)/.26;s=2.21-.078*a**1.6
  rows.append([q(x,s-.038,.817-.024*a),q(x,s,.834-.032*a),q(x,s+.004,.791-.038*a),q(x,s-.018,.716-.017*a),q(x,s-.039,.685+.03*a),q(x,s-.09,.695)])
 strip('Tail binnacle',rows,roof,k<0)
 for r,mat in [(.016,steel),(.013,black),(.007,tail)]:
  tube([q(x,2.22-.078*a**1.6+(.016-r)*.65,.810-.036*a) for x in spaced(.728,.946,25) for a in [(x-.707)/.26]],r,mat,8)
 for x in spaced(.747,.933,23):
  a=(x-.707)/.26
  cyl(q(x,2.236-.078*a**1.6,.811-.036*a),.0048,.004,1,tail,8)
 # broad tail corner wraps around black vents
 rows=[]
 for z,inner,outer,s in [(.146,.656,.908,2.092),(.166,.676,.949,2.135),(.201,.813,.967,2.137),(.263,.836,.976,2.12),(.401,.826,.987,2.124),(.496,.758,.994,2.157),(.589,.714,.992,2.181),(.674,.678,.982,2.18),(.703,.674,.982,2.162),(.719,.743,.955,2.125)]:
  rows.append([q(inner,1.964,z),q(inner,s-.019,z),q(inner+.017,s,z),q(outer-.059,s-.008,z),q(outer-.015,s-.048,z),q(outer,1.972,z),q(outer,1.804,z)])
 strip('Tail brake duct',rows,red,k<0)
 # grille backing
 strip('Vent',[[q(x,2.104-.053*x,z) for x in spaced(.0,.90,16)] for z in [.134,.279,.429,.549,.714,.79]],black,k<0)
 for j in range(11):
  z=.505+.016*j
  for i in range(29):
   x=.162+i*.019+(j%2)*.0095
   if x>.687+.25*(.68-z):continue
   # Wire diamonds
   a=[q(x+.0095*cos(v),2.152-.031*x,z+.008*sin(v)) for v in ang(4)]
   strip('Wire mesh',[[p,(p[0]*.16+k*x*.84,p[1]+.002,p[2]*.16+z*.84)] for p in a+a[:1]],grill,smooth=False)
 # Center spine
 rows=[]
 for z,x,w,s in [(.395,.085,.031,2.29),(.443,.09,.037,2.303),(.534,.106,.044,2.309),(.679,.131,.055,2.305),(.751,.121,.052,2.284),(.785,.098,.029,2.248)]:
  rows.append([q(x-w,2.087,z),q(x-w,s-.024,z),q(x-w*.7,s,z),q(x,s,z),q(x+w*.43,s-.045,z),q(x+.052,2.102,z)])
 strip('Central buttress',rows,red,k>0)
 strip('Carbon shelf',[[q(x,2.082,.55),q(x,2.207-.047*x,.546),q(x,2.241-.049*x,.52),q(x,2.263-.054*x,.458),q(x,2.226,.426),q(x,2.118,.414)] for x in spaced(.119,.803,26)],carbon,k>0)
 # exhaust tubes with turned metal rim
 c=q(.763,2.202,.309)
 spin(c,[(-.102,.080),(.022,.076),(.042,.071),(.042,.065),(.026,.064),(-.097,.058)],1,copper,48)
 spin(c,[(.027,.073),(.043,.072),(.045,.068),(.041,.065)],1,bright,48)
 cyl(q(.763,2.222,.309),.064,.005,1,black)
 # diffuser with tall open tunnels, turned corners and vertical vanes
 rows=[]
 for x,z in [(.243,.062),(.247,.205),(.261,.326),(.272,.382),(.291,.401),(.332,.413),(.61,.409),(.643,.404),(.666,.391),(.683,.359),(.697,.29),(.709,.17),(.716,.119)]:
  y=2.466-(x-.245)*.34
  rows.append([q(x,2.046,z*.74),q(x,y-.082,z),q(x,y,z),q(x+.007,y+.001,z-.008),q(x+.009,y-.051,z-.013),q(x+.01,2.044,z*.74-.012)])
 strip('Tunnel',rows,carbon,k>0)
 for x in [.239,.38,.518,.692]:
  end=2.47-(x-.24)*.32
  prism('Diffuser strake',[q(x,1.866,.08),q(x,1.91,.276),q(x,end-.032,.393),q(x,end,.334),q(x,end-.011,.07),q(x,end-.048,.061)],(k*.013,0,0),carbon,.005)
 tube([q(x,2.473-(x-.246)*.34,z) for x,z in [(.246,.067),(.257,.297),(.272,.378),(.296,.401),(.329,.408),(.59,.407),(.653,.395),(.68,.372),(.702,.264),(.718,.13)]],.004,steel,6)
 prism('Outer flick',[q(.89,1.867,.603),q(1.024,1.861,.671),q(1.049,2.161,.732),q(.901,2.153,.689)],(0,0,-.016),carbon,.003)
box((0,2.146,.58),(.185,.088,.314),black,.02)
box((0,2.247,.491),(.092,.094,.148),carbon,.011)
for i in range(6):
 for j in range(9):cyl(((i-2.5)*.0122,2.299,.44+.0128*j),.005,.011,1,center,8)
box((0,2.28,.605),(.064,.042,.043),carbon,.006)
cyl((0,2.306,.604),.015,.018,1,steel,18)
box((0,2.232,.339),(.535,.248,.133),carbon,.046,'Air channel')
strip('Venturi',[[ (x,2.34,.292+x*x*.48),(x,2.377,.167+x*x*.29),(x,2.386,.084),(x,2.054,.076)] for x in spaced(-.24,.24,31)],carbon)
cyl((.265,2.2,.575),.029,.135,1,copper,24)
tube([(-.347+.041*cos(a),2.314,.435+.041*sin(a)) for a in ang(30)],.007,red,8,closed=True)
tube([(-.347,2.31,.469),(-.347,2.24,.488)],.011,steel)
# Sazanami lightning mark
pts=[(-.039,.637),(-.01,.679),(-.028,.679),(.000,.719),(.036,.719),(.009,.686),(.027,.686),(-.020,.637)]
prism('Sazanami bolt',[(x,2.237,z) for x,z in pts],(0,.007,0),bright,.001)

# Centre lock, 12 tapered spokes, vented discs and independent suspension pivots.
origins={'Body':(0,0,0)}
for rear in [False,True]:
 for k in [-1,1]:
  t=1.325 if rear else -1.325;w=.339 if rear else .291;r=.356 if rear else .338;rr=.262 if rear else .25
  ox=k*((1.018 if rear else .997)-w*.5)
  z=r+.003;c=(ox,t,z)
  key=('R' if rear else 'F')+('R' if k==1 else 'L')
  group='Wheel'+key;origins[group]=c
  hw=w*.5
  def W(x,y=0,h=0):return (ox+k*x,t+y,z+h)
  def wheelprof(p,mat,n=64):
   return spin(c,[(k*x,rad) for x,rad in p],0,mat,n)
  tire=[(-hw+.006,rr-.006),(-hw-.001,rr+.011),(-hw-.003,r-.035),(-hw+.001,r-.021),(-hw+.009,r-.008),(-hw+.022,r-.002),(-hw+.035,r-.0004),(-hw+.069,r),(.0,r+.0007),(hw-.063,r),(hw-.033,r-.0006),(hw-.021,r-.002),(hw-.009,r-.009),(hw-.002,r-.021),(hw+.002,r-.037),(hw+.003,rr+.015),(hw+.001,rr-.002)]
  wheelprof(tire,rubber,80)
  for rad in [rr+.009,rr+.015,r-.024,r-.021]:
   wheelprof([(hw+.002,rad-.0013),(hw+.004,rad),(hw+.0025,rad+.0013)],wall,80)
  wheelprof([(-hw+.018,rr-.003),(hw,rr+.003),(hw+.004,rr),(hw+.004,rr-.005),(hw,rr-.009),(hw-.034,rr-.012),(-hw+.018,rr-.016)],alloy)
  wheelprof([(hw-.04,rr-.013),(hw-.105,rr-.015),(hw-.114,rr-.023)],steel)
  wheelprof([(hw+.004,rr-.004),(hw+.006,rr-.009),(hw+.002,rr-.012)],bright)
  for i in range(12):
   a=pi*2*i/12+.05
   rows=[]
   for rad,tw,dep,yaw in [(.035,.021,hw-.027,0),(.069,.017,hw-.031,.001),(.098,.013,hw-.017,.003),(.203,.009,hw-.001,.008),(rr-.006,.014,hw-.002,.01)]:
    rows.append([W(dep+dd,rad*cos(a)-(u+yaw)*sin(a),rad*sin(a)+(u+yaw)*cos(a)) for u,dd in [(-tw,-.018),(-tw,-.003),(-tw*.7,.001),(tw*.66,.001),(tw,-.004),(tw,-.026),(-tw,-.031)]])
   strip('Forged spoke',rows,alloy,loop=True)
  wheelprof([(hw-.072,.022),(hw-.064,.09),(hw-.047,.087),(hw-.029,.073),(hw-.023,.058),(hw-.016,.05),(hw-.011,.044),(hw-.011,.022)],alloy,48)
  cyl(W(hw-.015),.037,.048,0,steel,10,.004)
  cyl(W(hw+.009),.028,.011,0,bright,12,.003)
  cyl(W(hw+.016),.017,.005,0,carbon,24)
  for j in range(6):
   a=j*pi/3+.03;cyl(W(hw-.014,.051*cos(a),.051*sin(a)),.006,.022,0,black,12)
  for j in range(2):
   for i in range(7):
    a=.96+.028*i+j*pi
    tube([W(hw+.004,cos(a)*rad,sin(a)*rad) for rad in [r-.045,r-.034]],.0026,amber,4)
  cyl(W(hw-.083),.201,.027,0,disc,64,.003)
  for rad in [.129,.151,.178,.195]:
   wheelprof([(hw-.068,rad),(hw-.067,rad+.0013)],steel)
  for j in range(24):
   for i in range(3):
    a=pi*2*j/24+i*.043;rad=.143+i*.021
    cyl(W(hw-.068,rad*cos(a),rad*sin(a)),.0046,.002,0,black,7)
  group='Caliper'+key;origins[group]=c
  box(W(hw-.088,-.162*(-1 if rear else 1),.012),(.075,.083,.192),amber,.026,'Brake')
  box(W(hw-.048,-.17*(-1 if rear else 1),.013),(.01,.024,.123),black,.004)
group='Body'
# Evaluate bevels once. Coalesce subparts by material into a small number of draw calls.
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
new=[]
for g,objects in parts.items():
 vert=[];faces=[];mi=[];mats=[];sm=[]
 for ob in objects:
  obj=ob.evaluated_get(dg);me=obj.data;mn=me.materials[0].name
  if mn not in mats:mats.append(mn)
  off=len(vert);orig=vec(origins[g])
  vert.extend([v.co-orig for v in me.vertices])
  for f in me.polygons:
   faces.append(tuple(i+off for i in f.vertices));mi.append(mats.index(mn));sm.append(f.use_smooth)
 me=bpy.data.meshes.new(g+' surfaces');me.from_pydata(vert,[],faces);me.update()
 for m in mats:me.materials.append(M[m])
 me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',sm)
 ob=bpy.data.objects.new(g,me);scene.collection.objects.link(ob);ob.location=vec(origins[g]);new.append(ob)
 print('MESH',g,len(vert),len(faces))
for g,objects in parts.items():
 for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
scene.render.engine='CYCLES'
bpy.context.preferences.filepaths.save_version=0
scene.unit_settings.system='METRIC'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Studio/FXXK.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'Game/Art/FXXK.glb'),export_format='GLB',export_yup=True,export_cameras=False,export_lights=False,export_animations=False,export_materials='EXPORT')
print('BODY READY')

