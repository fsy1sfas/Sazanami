"""Compile the shoreline, road and scenic props in metres. +s drives clockwise, d positive lake-side."""
import numpy as np, math, cv2, json, struct, random, sys, os
from pathlib import Path
from math import *
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
root=here.parent
out=root/'Game'/'Art'
rng=np.random.default_rng(45575)
random.seed(128)
def norm(v):
 return v/np.maximum(.0000001,np.linalg.norm(v,axis=-1,keepdims=True))
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2*t)
def mix(a,b,k):return a+(b-a)*k
def range1(a,b,n):return np.linspace(a,b,n)
P=np.array(json.loads((root/'Research'/'route.json').read_text()),float)[:,[0,2,1]]
P=np.vstack([P,P[:1]])
D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
C=CubicSpline(D,P,bc_type='periodic')
dist=np.linspace(0,D[-1],20001)
path=C(dist)
dx=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
L=dx[-1]
N=4096
arcd=CubicSpline(dx,path,bc_type='periodic')
def road(s):
 s=np.asarray(s)%L
 p=arcd(s);v=norm(arcd(s,1))
 a=arcd(s,2)
 r=norm(np.stack([-v[...,2],v[...,0]*0,v[...,0]],-1))
 curv=(a*r).sum(axis=-1)
 slope=np.clip(-curv*4.4,-.052,.052)
 return p,v,r,slope,curv
def get(s,x=0,h=0):
 p,v,r,bank,k=road(s)
 a=p+r*np.asarray(x)[...,None]
 a[...,1]+=h+bank*x
 return a
S=np.arange(N)*(L/N)
R,F,B,Bank,K=road(S)
track=np.column_stack([R,F,B,Bank,K]).astype('<f4')
with open(out/'ribbon.fxx','wb') as fo:
 fo.write(struct.pack('<If',N,L));fo.write(track.tobytes())
tree=cKDTree(R[:,[0,2]])
def closest(x,z):
 pos=np.column_stack([np.ravel(x),np.ravel(z)])
 dist,i=tree.query(pos,workers=5)
 ofs=pos-R[i][:,[0,2]]
 s=S[i]+(ofs*F[i][:,[0,2]]).sum(-1);d=(ofs*B[i][:,[0,2]]).sum(-1)
 return s.reshape(np.shape(x))%L,d.reshape(np.shape(x)),i.reshape(np.shape(x))
def noise(x,y,scale,seed=0):
 x=np.array(x)/scale;y=np.array(y)/scale
 xi=np.floor(x);yi=np.floor(y);u=smooth(0,1,x-xi);v=smooth(0,1,y-yi)
 def h(i,j):
  r=np.sin((xi+i)*127.1+(yi+j)*311.7+75.51*seed)*43758.5453
  return (r-np.floor(r))*2-1
 return mix(mix(h(0,0),h(1,0),u),mix(h(0,1),h(1,1),u),v)
def fbm(x,z,sc,n=5,r=.49,seed=0):
 return sum((r**i)*noise(x+.23*z,z-.23*x,sc/(2.028**i),seed+i*5) for i in range(n))
def mountain(s,d,x,z,y,bank):
 # Left-hand banks alternate between a rock cut and meadow. Lake lies in the loop.
 steep=(.5+.5*np.sin(.0097*s+.8)*np.cos(.0038*s-.4))**2
 steep+=.72*smooth(400,565,s)*(1-smooth(1000,1140,s))
 t=np.maximum(0,-d-7.4)
 b=np.maximum(0,d-7.4)
 lift=(.095+steep*.38)*t + (2.8+steep*10.)*(1-np.exp(-t*.08))
 lift=lift+smooth(0,12,t)*(1.3*fbm(x,z,9,3)+.66*noise(x,z,2.7)) + smooth(6,85,t)*fbm(x,z,63,4)*6.5
 lift=np.minimum(lift,32+np.maximum(t-52,0)*.52)
 lake_slope=.43+.30*(.5+.5*np.sin(s*.018))
 lake_slope*=.72+.25*np.cos(s*.011)+.2*np.sin(s*.031)
 down=lake_slope*b+smooth(0,26,b)*(fbm(x,z,34,4)*3.5)
 yy=y+bank*np.clip(d,-7,7)-.095+lift-down
 # Deck free-spans a small southern inlet
 bridge=smooth(2960,3025,s)*(1-smooth(3455,3515,s))
 yy=mix(yy,-4.+noise(x,z,31),bridge*(1-smooth(14,53,np.abs(d))))
 yy=np.maximum(-5,yy)
 return yy
def height(x,z):
 s,d,i=closest(x,z)
 dy=(s-S[i]+L/2)%L-L/2
 y=R[i,1]+F[i,1]*dy
 return mountain(s,d,x,z,y,Bank[i]),s,d
def output_begin(name):
 global fil,cnt
 fil=open(out/(name+'.fxx'),'wb')
 fil.write(b'SAZ1'+struct.pack('<I',0));cnt=0
def end():
 print('meshes',cnt,'MB',round(fil.tell()/1e6,1),flush=True)
 fil.seek(4);fil.write(struct.pack('<I',cnt));fil.close()
def write(name,p,n,uv,color,ix,vis=0,cast=1,instances=None):
 global cnt
 p=np.asarray(p,dtype='<f4').reshape(-1,3);n=np.asarray(n,dtype='<f4').reshape(-1,3)
 uv=np.asarray(uv,dtype='<f4').reshape(-1,2)
 if color is None:color=np.broadcast_to(np.ones((1,4)),(len(p),4))
 color=np.asarray(color,'<f4').reshape(-1,4);ix=np.asarray(ix,dtype='<i4').ravel()
 assert len(p)==len(n)==len(uv)==len(color),(name,p.shape,n.shape,uv.shape,color.shape)
 assert len(ix) and ix.max()<len(p) and np.isfinite(p).all(),name
 inst=np.array(instances,dtype='<f4').reshape(-1,16) if instances is not None else np.zeros((0,16),'<f4')
 fil.write(struct.pack('<24sIIIff',name.encode(),len(p),len(ix),len(inst),vis,cast))
 for a in [p,n,uv,color,ix,inst]:fil.write(a.tobytes())
 cnt+=1
def quads(nx,ny):
 a=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel()
 return np.stack([a,a+1,a+nx,a+1,a+1+nx,a+nx],axis=-1)
def grid(name,p,uv=None,col=None,vis=0,cast=1,normal=None,up=True):
 y,x=p.shape[:2];ix=quads(x,y)
 if normal is None:
  normal=norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
 if up and normal[...,1].mean()<0:normal=-normal;ix=ix[:,[0,2,1,3,5,4]]
 if uv is None:uv=p[...,[0,2]]
 write(name,p,normal,uv,col,ix,vis,cast)
def section(name,svals,coords,cast=1,vis=0,c=None):
 s=np.asarray(svals)
 a,v,r,b,k=road(s);coords=np.asarray(coords,float)
 x,y=coords[:,0],coords[:,1]
 p=a[:,None,:]+r[:,None,:]*x[None,:,None];p[:,:,1]+=b[:,None]*x[None,:]+y
 uv=np.stack(np.broadcast_arrays(x[None,:],s[:,None]),axis=2)
 if c is not None:c=np.broadcast_to(np.array(c),(len(s),len(x),4))
 grid(name,p,uv,c,vis,cast)
def save_road():
 print('route length',L,'steepest',np.max(abs(F[:,1])),flush=True)
 for chunk in range(32):
  s=np.arange(128*chunk,128*(chunk+1)+1)*L/N
  section('Asphalt',s,[(-6.68,-.045),(-6.41,0),(-5.62,0),(-4.15,0),(-1.9,0),(0,0),(1.9,0),(4.15,0),(5.62,0),(6.41,0),(6.68,-.045)],0)
  for sign in [-1,1]:
   section('Shoulder',s,[(sign*6.38,-.018),(sign*6.69,-.028),(sign*7.19,-.055),(sign*7.8,-.137)],0)
   # formed double wave steel beam with dark inset and catch lip
   profile=[(7.12,.36),(6.978,.404),(6.96,.458),(7.06,.523),(7.084,.561),(6.967,.638),(6.96,.703),(7.08,.784),(7.155,.784),(7.155,.749)]
   section('Rail',s,[(sign*x,y) for x,y in profile],1,325)
   if chunk in range(24,28):
    section('Bridge',s,[(sign*7.,-.22),(sign*7.83,-.22),(sign*7.89,.116),(sign*7.34,.116),(sign*7.35,1.06),(sign*7.48,1.06),(sign*7.48,.99)],1,560)
    section('Vermilion',s,[(sign*7.4,1.075),(sign*7.4,1.16),(sign*7.54,1.16),(sign*7.54,1.06)],1,560)
 # road deck, underside and silhouette at distance
 sb=range1(2920,3560,300)
 section('Bridge',sb,[(-7.52,-.12),(-7.52,-1.07),(-6.35,-1.8),(6.35,-1.8),(7.52,-1.07),(7.52,-.12)],1,1000)
 for dr in [-1,1]:
  section('Vermilion',sb,[(dr*7.6,-.198),(dr*7.6,-1.07),(dr*7.33,-1.13)],1,1000)
def save_land():
 # Near road use a 1.5 metre mesh, extending to a broad specular lake and surrounding ridge.
 print('banks',flush=True)
 for iz in range(-6,5):
  for ix in range(-2,8):
   z0=iz*174;x0=ix*174
   x,z=np.meshgrid(np.linspace(x0-1.5,x0+175.5,119),np.linspace(z0-1.5,z0+175.5,119))
   d0=tree.query([x0+87,z0+87])[0]
   if d0>195:
    x,z=np.meshgrid(np.linspace(x0-6,x0+180,32),np.linspace(z0-6,z0+180,32))
   h,s,d=height(x,z)
   edge=smooth(96.,275.,-d)
   far=35+np.abs(d)*.312+fbm(x,z,175,6,.515,3)*35+fbm(x,z,38,5,.44,55)*6
   h=mix(h,far,edge)
   h=np.where(d>80,mix(h,-4,smooth(80,135,d)),h)
   if np.max(h)<-1:continue
   p=np.stack([x,h,z],-1)
   n=norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
   col=np.stack([np.clip(.51+fbm(x,z,35,4,.6,22)*.26,0,1),np.clip(abs(d)/35,0,1),np.clip(s*.0+.5+.5*np.cos(s*.015),0,1),np.ones_like(s)],-1)
   keep=(slice(1,-1),slice(1,-1))
   grid('Terrain',p[keep],col=col[keep],normal=n[keep],cast=1)
 # Mountain range ring with tree line and glacier
 print('range',flush=True)
 for level in [0,1]:
  for part in range(8):
   a,u=np.meshgrid(np.linspace(part*pi/4,(part+1)*pi/4,121),np.linspace(0,1,42))
   r=(735+u*885 if level==0 else 1350+u*1790)+np.sin(a*7+2.4)*84
   x=446+np.sin(a)*r;z=-160-np.cos(a)*r
   f=fbm(x,z,406,6,.51,level*22)
   peaks=127+f*74+55*np.sin(3*a+1)+np.sin(8*a)*27 if level==0 else 290+f*152+162*np.cos(6*a+.8)
   h=mix(-46,peaks,smooth(0,.57,u))-smooth(.61,1,u)*120
   h*=1-.73*np.exp(-((np.sin((a+.107)*.5)*4.4)**2))
   p=np.stack([x,h,z],-1)
   col=np.stack([np.clip(.625+f*.19,0,1),np.full_like(u,float(level)),u,np.ones_like(u)],-1)
   grid('Range',p,col=col,cast=0)
 # A striated volcanic cone viewed above the pines from the start straight.
 for part in range(10):
  a,u=np.meshgrid(np.linspace(part*pi/5,(part+1)*pi/5,88),np.linspace(0,1,115))
  r=106+u**1.15*1690
  cx,cz=335,-2740
  w=a+.042*np.sin(7*a+u*8)+.024*np.sin(23*a-u*5)+.031*fbm(x=u*5,z=a*12,sc=2.,n=3)
  ridge=fbm(52.*np.sin(w),52.*np.cos(w)+u*.92,4.1,5,.57,11)
  x=cx+np.sin(a)*r;z=cz+np.cos(a)*r
  h=(736.*(1-u)**1.68+42)*(1+.016*np.cos(a*6))+(5+25*u)*ridge+fbm(x,z,77,4,.53,2)*7.7-18.
  h+=4*np.sin(3*a)*np.exp(-u*10)
  snow=smooth(305.,449.,h+71*ridge+28*fbm(x,z,41,4,.59,12))
  p=np.stack([x,h,z],-1)
  col=np.stack([snow,np.clip(ridge*.35+.5,0,1),u,np.ones_like(u)],-1)
  grid('Summit',p,col=col,cast=0)
if __name__=='__main__':
 output_begin('landscape')
 save_road();save_land();end()

