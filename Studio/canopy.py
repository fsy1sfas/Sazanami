"""Build texture atlases for individual boughs and skyline conifers from seeded branching."""
from PIL import Image,ImageDraw,ImageFilter
from math import *
from pathlib import Path
import numpy as np,random
root=Path(__file__).resolve().parent.parent/'Game/Art'
random.seed(367)
U=random.uniform;I=random.randint
def color(c,b=1.):return tuple(min(255,max(0,int(x*b))) for x in c)+(255,)
def foliage():
 global canvas,paint
 canvas=Image.new('RGBA',(1536,1536));paint=ImageDraw.Draw(canvas)
 def line(a,b,width,hue):paint.line((a,b),fill=hue,width=round(width))
 def leaf(x,y,angle,size,br):
  cx=cos(angle);cy=sin(angle);w=size*U(.18,.42)
  p=(x,y);q=(x+cx*size,y+cy*size)
  m=(x+cx*size*.46+cy*w,y+cy*size*.46-cx*w);n=(x+cx*size*.46-cy*w,y+cy*size*.46+cx*w)
  c=U(.69,1.24)*br
  paint.polygon([p,m,q],fill=color((173,185,126),c));paint.polygon([p,n,q],fill=color((132,161,95),c))
 def twig(x,y,a,L,level,b):
  dx,dy=cos(a)*L,sin(a)*L;p=(x,y);q=(x+dx,y+dy)
  line(p,q,max(1,L*.037),color((88,78,62),b))
  if level:
   for k in [1,-1,1,-1]:
    t=U(.35,.99);ang=a+k*U(.26,1.13)
    twig(x+dx*t,y+dy*t,ang,L*U(.45,.72),level-1,b*U(.86,1.04))
  else:
   for j in range(14):
    r=U(.25,1.26);angle=a+U(-1.8,1.8);leaf(x+dx*r+U(-35,35),y+dy*r+U(-35,35),angle,U(24,66),b)
 for a in range(11):
  t=U(-.82,.82)
  twig(756+U(-105,105),1295+U(-135,64),-pi*.5+t,U(285,484),3,U(.71,1.16))
 canvas.resize((1024,1024),Image.Resampling.LANCZOS).save(root/'crown.png')
def forest():
 # radial groupings with deliberately uneven silhouette
 canvas=Image.new('RGBA',(1536,2048));d=ImageDraw.Draw(canvas)
 for col in range(3):
  for row in range(2):
   rand=random.Random(8526+col*77+row)
   u=rand.uniform;bx=256+512*col;by=1024*(row+1)-15
   trunk=(bx,by-970)
   d.line([(bx,by),trunk],fill=(67,57,44,255),width=16)
   for j in range(107):
    f=j/107.;h0=by-152-f*802
    w=(1-f)**.74*u(121,224)
    side=1 if rand.random()>.5 else -1
    shade=u(.52,1.02)*(.78+.32*f)
    a=u(-.13,.5)
    for k in range(22):
     t=k/22.
     x=bx+w*t*side
     y=h0+w*t*(a-.27*t)+u(-9,9)
     l=(14.+w*.27)*(1-.56*t)*u(.45,1.18)
     sh=shade*u(.81,1.19)
     hue=[(95,126,84),(119,136,76),(79,112,93)][col]
     d.line([(x,y),(x+side*l*.72,y-l*.27)],fill=color(hue,sh*.75),width=3)
     for z in range(11):
      tx=x+side*u(-.4,.96)*l
      ty=y-l*u(.0,.79)
      d.polygon([(x,y+6),(tx-7,ty+18),(tx,ty-6),(tx+8,ty+14)],fill=color(hue,sh*u(.74,1.14)))
   for k in range(31):
    y=by-975+k*1.3;d.polygon([(bx,y-15),(bx-4-k*.31,y+41),(bx+4+k*.31,y+41)],fill=color((99,136,88),u(.74,1.14)))
 canvas.save(root/'forest.png')
def fir():
 canvas=Image.new('RGBA',(1536,1536));d=ImageDraw.Draw(canvas)
 def bough(x,y,ang,length,w,level,sh):
  ct=cos(ang);st=sin(ang);x2=x+length*ct;y2=y+length*st
  d.line([(x,y),(x2,y2)],fill=color((96,85,59),sh),width=max(2,int(w)))
  if level>0:
   for i in range(12):
    u=.15+i*.069;side=(-1)**i
    bough(x+(x2-x)*u,y+(y2-y)*u,ang+side*U(.43,1.25),length*U(.24,.5)*(1.-u*.41),w*.42,level-1,sh*U(.88,1.13))
  else:
   for i in range(11):
    u=U(0.,1.12)
    p=x+(x2-x)*u;q=y+(y2-y)*u
    a=ang+U(-1.01,1.01)
    c=cos(a);s=sin(a);l=U(17.,49.)
    d.polygon([(p-s*5,q+c*5),(p+l*c,q+l*s),(p+s*5,q-c*5)],fill=color((119,151,94),sh*U(.73,1.22)))
 for i in range(7):
  bough(768+U(-68,68),1394+U(-66,32),-pi*.5+U(-.61,.61),U(682,1124),16,2,U(.68,1.15))
 canvas.resize((1024,1024),Image.Resampling.LANCZOS).save(root/'needles.png')
foliage();forest();fir()
