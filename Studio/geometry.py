from world import *
from collections import defaultdict
U=random.uniform
V=lambda *p: np.array(p,dtype=float)
UP=V(0,1,0)
def basis(a):
 return V(cos(a),0,sin(a)),V(-sin(a),0,cos(a))
class Part:
 def __init__(self):
  self.p=[];self.n=[];self.uv=[];self.c=[];self.ix=[]
 def face(self,vs,normal=None,color=(1,1,1,1),uv=None):
  vs=np.array(vs);num=len(vs);start=len(self.p)
  if normal is None:normal=norm(np.cross(vs[2]-vs[0],vs[1]-vs[0]))
  if uv is None:uv=[(0,1),(1,1),(1,0),(0,0)] if num==4 else [(0,0)]*num
  self.p+=list(vs);self.n+=list(np.broadcast_to(normal,(num,3)));self.c+=list(np.broadcast_to(color,(num,4)));self.uv+=list(uv)
  for i in range(1,num-1):self.ix.extend([start,start+i,start+i+1])
 def box(self,c,size,color=(1,1,1,1),axes=None):
  if axes is None:axes=np.eye(3)
  x,y,z=np.asarray(axes)*np.array(size)[:,None]*.5
  for a,b,d in [(x,y,z),(y,z,x),(z,x,y)]:
   for k in [-1,1]:
    f=c+k*a;pts=[f-b-d,f-b+d,f+b+d,f+b-d]
    self.face(pts if k==1 else pts[::-1],norm(k*a),color)
 def stick(self,a,b,r1,r2,col=(1,1,1,1),seg=7,cap=False):
  a=np.array(a);b=np.array(b);y=norm(b-a);x=norm(np.cross(y,[0.,0.,1.] if abs(y[2])<.9 else [1.,0.,0.]))
  z=norm(np.cross(x,y));ring=[]
  for i in range(seg):
   m=i*2*pi/seg;n=(i+1)*2*pi/seg
   p=cos(m)*x+sin(m)*z;q=cos(n)*x+sin(n)*z
   ring.append(b+r2*p)
   self.face([a+r1*p,a+r1*q,b+r2*q,b+r2*p],[p,q,q,p],col,[(i/seg,0),((i+1)/seg,0),((i+1)/seg,1.8),(i/seg,1.8)])
  if cap:self.face(ring,y,col)
 def leaf(self,a,b,half,normal,col,uv=(0,0,1,1)):
  u,v,uu,vv=uv
  tint=np.array([(*[min(1.,c*k) for c in col[:3]],col[3]) for k in [.61,.62,1.,1.]])
  self.face([a-half,a+half,b+half,b-half],normal,tint,[(u,vv),(uu,vv),(uu,v),(u,v)])
 def commit(self,name,vis=0,cast=1,inst=None):
  if not self.ix:return
  write(name,self.p,self.n,self.uv,self.c,self.ix,vis,cast,inst)
 def batches(self,name,transforms,vis,cast=1,size=146):
  groups=defaultdict(list)
  for trans in transforms:groups[(int(trans[3]//size),int(trans[11]//size))].append(trans)
  for b in groups.values():self.commit(name,vis,cast,b)
def transform(p,angle,scale,col=(1,1,1,1),bank=0.):
 sx,sy,sz=np.broadcast_to(scale,(3,));x,y,z=p
 c=cos(angle);s=sin(angle)
 return [c*sx,0,-s*sz,x,bank*sx,sy,0,y,s*sx,0,c*sz,z,*col]
def bright(col,q):
 return tuple(min(max(0.,v*q),1.) for v in col[:3])+(1.,)
def rgb(h):
 return tuple((int(h[i:i+2],16)/255.)**2.2 for i in [0,2,4])+(1.,)

def tree_model(pine):
 stem=Part();canopy=Part()
 H=13 if pine else 9.6;start=3.18 if pine else 2.38
 center=np.array([U(-.64,.64),0,U(-.53,.53)])
 def trunk(h):return center*(h/H)**1.4+UP*h
 for i in range(5):
  y1=-.82+i*(H+.82)/5;y2=y1+(H+.82)/5
  a=trunk(max(0,y1))+UP*min(0,y1);b=trunk(y2)
  stem.stick(a,b,.232*(1-i/5)**1.37+.021,.232*(1-(i+1)/5)**1.37+.021,seg=8)
 for j in range(6):
  r,t=basis(j*2*pi/6)
  stem.stick(trunk(.62),r*U(.27,.79)-UP*.18,.122,.042,seg=5)
 if pine:
  for j in range(66):
   t=j/66;h=start+(H-start)*t
   r,b=basis(2.39996*j+U(-.22,.22));a=trunk(h);le=U(2.33,3.72)*(1-t)**.71+.24
   end=a+r*le+UP*(.24+U(-.19,.045)*le+.62*t)
   if j<45:stem.stick(a,end*.84+a*.16,.048*(1-t)+.012,.009,seg=4)
   tint=U(.68,.99)*(.80+.20*t)
   for k in [-1,1]:
    w=U(.61,.92);v=b*w+UP*(.63*k)
    canopy.leaf(a-r*.21,end+UP*.58+r*.41,v*(le*.44+.21),norm(r*.76+UP*.83+k*b*.21),bright((.83,1.,.94),tint))
  for j in range(4):
   r,b=basis(j*.78);canopy.leaf(trunk(H-1.5),trunk(H+.94),r*.9,norm(b*.62+UP),(.84,.98,.89,1))
 else:
  for j in range(15):
   h=start+(H-start)*(j/16.)*.73;u=j/15.
   r,b=basis(2.4*j+U(-.31,.31));a=trunk(h)
   le=U(2.38,4.38)*(1-u*.5)
   inner=a+r*le*.49+UP*U(.72,1.5)
   stem.stick(a,inner,.127*(1-u)+.016,.064,seg=6)
   for k in [-1,0,1]:
    end=inner+r*le*U(.29,.59)+UP*U(1.2,2.43)+b*U(.65,1.25)*k
    stem.stick(inner,end,.063,.019,seg=4)
    for l in range(4):
     v,f=basis(U(0,2*pi))
     w=U(1.35,2.22)
     a1=end+v*U(-.92,.92)+f*U(-.82,.85)-UP*U(.86,1.56)
     a2=a1+UP*U(1.73,3.06)+r*U(.5,1.64)+f*.53
     canopy.leaf(a1,a2,(v+UP*U(-.38,.46))*w,norm(r+UP*.94+f*.49),bright((1.,1.,1.),U(.65,1.)*(.83+u*.17)))
 return stem,canopy

def make_forest():
 output_begin('woodland')
 for pine in [True,False]:
  stem,can=tree_model(pine)
  nodes=[];foliage=[]
  for side0 in [-1,1]:
   ss=np.arange(0,L,3.95 if side0<0 else 5.45)+rng.uniform(-1.43,1.43,size=len(np.arange(0,L,3.95 if side0<0 else 5.45)))
   for row in range(3 if side0<0 else 1):
    ds=side0*(rng.uniform(8.62,13.74,len(ss))+row*rng.uniform(6.3,13.42,len(ss)))
    pts=get(ss,ds)
    yy,along,dd=height(pts[:,0],pts[:,2]);pts[:,1]=yy-.26
    for s,d,p in zip(ss,ds,pts):
     if 2955<s<3510 or p[1]<.8 or abs(d)<8.1:continue
     t=sin(s*.0091+.7)+.76*cos(s*.018-1.3)
     if side0>0 and (cos(s*.016)>.05 or 0<s<180 or 1300<s<1870 or 2240<s<2590):continue
     if side0<0 and row==0 and (s<100 and s>32 or 1630<s<1940):continue
     if random.random()>(.78 if pine==(t>-.35) else .19):continue
     if abs(s-25)<15:continue
     scale=U(.73,1.35);angle=U(0,2*pi)
     rot=(scale*U(.81,1.19),scale*U(.8,1.3),scale*U(.9,1.25))
     tint=U(.72,1.)
     if pine:col=bright((.62,.79,.61),tint)
     elif sin(s*.016+2)>.39 or U(0,1)<.25:
      col=bright(random.choice([(.98,.263,.084),(.96,.535,.179),(.93,.174,.063),(.99,.717,.21)]),tint)
     else:col=bright(random.choice([(.53,.791,.36),(.55,.69,.27),(.78,.87,.32),(.28,.59,.33)]),tint)
     nodes.append(transform(p,angle,rot,bright((.7,.72,.74),tint)))
     foliage.append(transform(p,angle,rot,col))
  print('near',pine,len(nodes),flush=True)
  stem.batches('Bark',nodes,323,1,205)
  can.batches('Pines' if pine else 'Crown',foliage,322,1,205)
 # mountain tree belt, crossed silhouettes
 distant=Part()
 for j in range(3):
  a=j*pi/3;r,b=basis(a)
  distant.leaf(-UP*.063,UP,r*.275,norm(b*.4+UP*.85),(.95,1.,.93,1.),(j/3,.004,(j+1)/3,.496))
 nodes=[]
 x=rng.uniform(-314,1320,68000);z=rng.uniform(-1000,731,68000)
 y,s,d=height(x,z)
 far=35+abs(d)*.312+fbm(x,z,175,6,.515,3)*35+fbm(x,z,38,5,.44,55)*6
 y=mix(y,far,smooth(96.,275.,-d))
 mask=(d<-22)&(y>1.)&(y<202)&(rng.random(len(x))<(.58+noise(x,z,87)*.52))
 for a,h,b in zip(x[mask],y[mask],z[mask]):
  sc=U(8.7,20.3)
  nodes.append(transform((a,h-1.1,b),U(0,3.15),(sc,sc,sc),bright((.61,.73,.66),U(.62,.99))))
 print('far',len(nodes),flush=True)
 distant.batches('Forest',nodes,865,0,201)
 # verges with distinct grass patches and seed heads
 meadow=Part()
 for i in range(7):
  r,b=basis(i*2.39)
  a=r*U(.1,.53)
  uv=random.choice([(.185,.746,.511,.89),(.213,.887,.501,.999),(.547,.864,.816,.999),(.57,.723,.829,.859)])
  meadow.leaf(a-UP*.074,a+UP*U(.29,.64)+r*.14,b*U(.36,.58),norm(r*.36+UP*.86),(.93,.97,.87,1.),uv)
 grass=[]
 for side0 in [-1,1]:
  s=rng.uniform(0,L,24700);d=side0*(7.02+rng.exponential(2.55,len(s)))
  pts=get(s,d);Y,_,_=height(pts[:,0],pts[:,2]);pts[:,1]=Y
  for t,dist,p in zip(s,d,pts):
   if 2940<t<3540 or p[1]<.8:continue
   h=U(.54,1.45);siz=U(.6,1.52)
   grass.append(transform(p,U(0,pi),(siz,h,siz),bright((.68,.794,.467),U(.51,1.09))))
 meadow.batches('Grass',grass,108,0,73)
 # boulders, scaled and embedded in outer bank
 from scipy.spatial import ConvexHull
 for typ in range(3):
  rock=Part();xyz=norm(rng.normal(size=(137,3)))*rng.uniform(.81,1.12,(137,1));xyz[:,1]=xyz[:,1]*.883;xyz[:,0]+=xyz[:,1]*.19
  hull=ConvexHull(xyz)
  for face,e in zip(hull.simplices,hull.equations):
   a=xyz[face]
   if np.dot(np.cross(a[2]-a[0],a[1]-a[0]),e[:3])<0:a=a[::-1]
   rock.face(a,norm(norm(a)*.84+e[:3]*.16),(.91,.92,.94,1.),a[:,[0,1]])
  nodes=[]
  s=rng.uniform(0,L,1174);d=-rng.uniform(8.5,22,len(s));pts=get(s,d);Y,_,_=height(pts[:,0],pts[:,2]);pts[:,1]=Y
  for t,dist,p in zip(s,d,pts):
   if 2910<t<3520 or p[1]<.3 or cos(t*.019)<-.5 or t<225 or random.random()<.47:continue
   sc=min(abs(dist)*.72-4.5,U(.41,3.53))
   nodes.append(transform(p,U(0,2*pi),(sc,sc*U(.67,1.56),sc*.78),bright((.72,.73,.79),U(.68,.97))))
  rock.batches('Rock',nodes,279,1,190)
 end()
if __name__=='__main__':make_forest()
