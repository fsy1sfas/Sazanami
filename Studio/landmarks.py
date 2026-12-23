from geometry import *
# Directional signage and track identity. All elements rendered from vector primitives.
W=2048
im=Image.new('RGB',(W,W),'#161c20');di=ImageDraw.Draw(im)
def txt(text,x,y,size,col='white',center='mm',face='arialbd.ttf'):
 f=ImageFont.truetype('C:/Windows/Fonts/'+face,size)
 di.text((x,y),text,fill=col,font=f,anchor=center)
def rect(a,b,c,d,col):di.rectangle([a,b,c,d],fill=col)
def slashes(x,y,h,sz,col):
 for j in range(3):
  a=x+sz*1.53*j;di.polygon([(a,y+h),(a+sz,y+h),(a+sz+h*.61,y),(a+h*.61,y)],fill=col)
rect(0,0,2047,246,'#141820')
rect(0,0,2047,12,'#ff3930');rect(0,235,2047,247,'#f3452c')
for j in range(2):
 for k in range(5):
  for i in range(5):
   if (k+i)%2==0:
    x=18+k*42+j*1804;rect(x,20+i*42,x+42,61+i*42,'#f0ece4')
slashes(352,54,141,39,'#ef3826')
txt('S A Z A N A M I',1107,129,150,'#f8f7f2',face='arialbi.ttf')
txt('01',1653,127,109,'#ff4a30',face='arialbi.ttf')
for i in range(2):
 x=i*512;y=256
 rect(x,y,x+511,y+511,'#e6e4d9');rect(x+10,y+10,x+501,y+501,'#ffb51c')
 for z in range(2):
  cx=x+68+z*204
  vs=[(cx,330),(cx+103,330),(cx+230,512),(cx+103,697),(cx,697),(cx+126,512)]
  if i:vs=[(2*x+512-u,v) for u,v in vs]
  di.polygon(vs,fill='#15191b')
for j in range(2):
 x=1024+512*j
 rect(x,256,x+511,767,'#0d181f')
 rect(x+11,268,x+499,755,'#f3f1e8')
 txt(['100','50'][j],x+256,489,234,'#1b2227',face='arialbd.ttf')
 rect(x+43,651,x+469,708,'#df3328')
for i in range(2):
 x=i*1024
 rect(x,768,x+1023,1279,'#264d78' if i==0 else '#126859')
 di.rounded_rectangle([x+17,786,x+1004,1257],radius=27,outline='white',width=9)
 txt(['涟湖大桥','高原公路'][i],x+426,935,122,face='msyhbd.ttc')
 txt(['Sazanami Bridge','Highland Pass'][i],x+420,1093,66,face='arialbd.ttf')
 txt('↑',x+861,1000,224,face='msyhbd.ttc')
 txt(['03    650 m','02    350 m'][i],x+408,1194,57,face='arialbd.ttf')
for i in range(4):
 x=i*512;rect(x,1280,x+511,2047,['#d5231c','#f8f6ea','#132531','#f37a2a'][i])
 for j in range(3):
  txt(['S','A','Z'][j],x+254,1407+j*212,201,('#202d39' if i==1 else '#fbfaf5'),face='arialbi.ttf')
 slashes(x+60,1950,62,67,('#202d39' if i==1 else '#fbfaf5'))
im.save(out/'signs.png')
def area(x,y,w,h):return ((x+2)/W,(y+2)/W,(x+w-2)/W,(y+h-2)/W)
def signpost(q,p,w,h,r,u,uv):
 a,b,c,d=uv
 q.face([p-r*w/2-u*h/2,p+r*w/2-u*h/2,p+r*w/2+u*h/2,p-r*w/2+u*h/2],norm(np.cross(r,u)),uv=[(a,d),(c,d),(c,b),(a,b)])
def ori(s):
 p,f,r,b,k=road(float(s))
 return p,f,r,b
def to_world(s,x,y):
 p,f,r,b=ori(s);return p+x*r+UP*(y+b*x)
def put(s,x,y):
 p,f,r,b=ori(s);return p+x*r+UP*(y+b*x),np.array([r,UP,-f])
def railpost():
 rail=Part();marker=Part()
 rail.box([0,.277,.0],[.132,1.04,.148],rgb('959791'))
 rail.box([0,.812,.0],[.151,.039,.167],rgb('d9d9cc'))
 rail.box([-.065,.563,.0],[.095,.11,.103],rgb('646869'))
 marker.box([0,.884,0],[.047,.211,.052],rgb('414246'))
 marker.box([0,.99,0],[.11,.13,.043],rgb('515454'))
 marker.box([0,.996,.028],[.081,.096,.022],rgb('f4ab34'))
 posts=[];markers=[]
 for j in range(1156):
  s=j*L/1156
  p,f,r,b=ori(s)
  for k in [-1,1]:
   a=atan2(r[2],r[0]);t=transform(p+k*7.178*(r+UP*b),a,(k,1.,1.),bright((1.,1.,1.),U(.78,1.)))
   posts.append(t)
   if j%5==0:markers.append(t)
 rail.batches('Steel',posts,275,1,117);marker.batches('Objects',markers,208,0,128)
def launch():
 scaffold=Part();ad=Part();paint=Part()
 s=26.;p,f,r,b=ori(s);ax=np.array([r,UP,-f])
 dark=rgb('272e33');red=rgb('d83220');white=rgb('e9ece8')
 def at(x,y,z=0):return p+r*x+UP*y-f*z
 def beam(a,b,w,c):scaffold.stick(a,b,w,w,c,6)
 for k in [-1,1]:
  x=k*6.63
  scaffold.box(at(x,.55),(.67,1.52,1.43),dark,ax)
  scaffold.box(at(x,3.12),(.46,4.8,.78),red,ax)
  for off in [-.28,.28]:
   for z in [-.52,.52]:beam(at(x+off,.7,z),at(x+off,7.41,z),.068,dark)
  for j in range(6):
   y=1+j*.89;beam(at(x-.27,y,.52),at(x+.27,y+.79,.52),.033,white)
   beam(at(x+.27,y,.52),at(x-.27,y+.79,.52),.032,white)
  for z in [-.52,.52]:
   beam(at(-6.98,5.52,z),at(6.98,5.52,z),.093,dark)
   beam(at(-6.98,7.27,z),at(6.98,7.27,z),.087,dark)
  for j in range(11):
   x0=-6.9+j*1.255;beam(at(x0,5.57,-.51),at(x0+1.25,7.23,-.51),.056,white)
   beam(at(x0,7.23,-.51),at(x0+1.25,5.57,-.51),.056,white)
 scaffold.box(at(0,6.405,.47),(14.36,1.76,.32),dark,ax)
 signpost(ad,at(0,6.41,.654),14.29,1.738,r,UP,area(0,0,2048,248))
 signpost(ad,at(0,6.41,.299),14.29,1.738,-r,UP,area(0,0,2048,248))
 for j in range(13):
  scaffold.box(at(-6+j,7.33,.19),(.42,.145,.39),dark,ax)
  paint.box(at(-6+j,7.325,.394),(.342,.083,.021),white,ax)
 # vertical paddock banners on both sides
 for k in [-1,1]:
  for j in range(13):
   st=(8+j*11.57) if j<9 else -8-(j-9)*13
   a,v,u,b=ori(st);base=to_world(st,k*7.66,-.28)
   tip=base+UP*U(4.93,5.38);r0=(u*k-v*.28);r0=norm(r0)
   beam(base,tip,.045,dark);beam(tip,tip+r0*1.19,.031,dark)
   col=j%3
   for m in range(8):
    t=m/8;u1=(m+1)/8.
    def atflag(fra,h):return tip+r0*(fra*1.14+.034)-UP*h+v*fra*sin(h*3.4+j+fra*3.)*.13
    for h in range(8):
     lo=.047+h*.433;hi=lo+.433
     x,y,z,w=area(512*col,1280,512,768)
     uv=[(mix(x,z,c if k>0 else 1.-c),mix(y,w,d)) for c,d in [(t,(h+1)/8),(u1,(h+1)/8),(u1,h/8),(t,h/8)]]
     ad.face([atflag(t,hi),atflag(u1,hi),atflag(u1,lo),atflag(t,lo)],-v,uv=uv)
 scaffold.commit('Objects',540);ad.commit('Sign',495);paint.commit('Bright',305,0)
def signage():
 deck=Part();ads=Part()
 dark=rgb('454948');bright0=rgb('c5c4bb')
 for s in np.arange(36,L,16.5):
  p,f,r,b,curv=road(s)
  if abs(curv)<.00745:continue
  k=-1 if curv>0 else 1
  u=norm(r+f*(k*.33));a=to_world(s,7.53*k,1.44)
  deck.stick(a-UP*1.72,a+UP*.26,.057,.051,bright0,7)
  deck.box(a,[1.09,.92,.087],dark,[u,UP,np.cross(u,UP)])
  signpost(ads,a-norm(np.cross(UP,u))*.059,1.05,.88,u,UP,area(0 if k<0 else 512,256,512,512))
 for s in [507,892,1457,1708,2310,2610,2865,3446]:
  for dist in [100,50]:
   t=s-dist;pos,f,r,b=ori(t);p=to_world(t,-7.5,1.72)
   deck.stick(p-UP*2.1,p,.046,.042,bright0)
   deck.box(p,[1.12,1.12,.08],dark,[r,UP,-f])
   signpost(ads,p-f*.052,1.07,1.07,r,UP,area(1024 if dist==100 else 1536,256,512,512))
 for i,s in enumerate([2390,328]):
  p,f,r,b=ori(s);a=to_world(s,-7.55,.0)
  deck.stick(a-UP*.4,a+UP*7.53,.174,.144,bright0,12)
  for h in [5.41,7.22]:
   deck.stick(a+UP*h,a+r*6.48+UP*h,.086,.086,dark,8)
  c=a+UP*6.34+r*3.67
  deck.box(c,[5.69,2.71,.11],dark,[r,UP,-f])
  signpost(ads,c-f*.07,5.61,2.65,r,UP,area(i*1024,768,1024,512))
 deck.commit('Objects');ads.commit('Sign',0,1)
def power():
 # tapering concrete utility poles, transformer cans and sagging conductors
 for lo,hi,k in [(-121,420,1),(693,1250,-1),(1560,2061,1),(2410,2890,1),(3515,3760,-1)]:
  poles=Part();cables=Part()
  last=[]
  for i,s in enumerate(np.arange(lo,hi,43.65)):
   p,f,r,b=ori(s)
   base=to_world(s,k*8.75,-2.82);h=U(11.4,12.6)
   top=base+UP*h
   poles.stick(base,top,.188,.116,rgb('838076'),10,True)
   for t in [.47,2.18]:
    poles.box(top-UP*t,[2.53,.086,.142],rgb('423f3a'),[r,UP,-f])
   poles.stick(top-UP*7.24,top-UP*6.611,.198,.197,rgb('f3a62a'),9)
   for j in range(3):poles.stick(top-UP*(7.24-j*.199),top-UP*(7.141-j*.199),.201,.201,rgb('242627'),9)
   if i%2==0:
    poles.stick(top-UP*3.77+r*.386,top-UP*2.65+r*.386,.242,.226,rgb('52575c'),10,True)
    poles.box(top-UP*3.764+r*.264,[.79,.114,.49],rgb('4a4943'),[r,UP,-f])
   new=[]
   for j,(x,y) in enumerate([(-1.14,.31),(-.21,.29),(1.03,.29),(-.78,1.98),(.61,1.98)]):
    pt=top+r*x-UP*y
    poles.stick(pt-UP*.24,pt,.056,.078,rgb('cec9bc'),6)
    new.append(pt)
    if not last:continue
    start=last[j];dp=pt-start
    for v in range(10):
     def wire(a):return start+dp*a-UP*(sin(a*pi)*(.78+j*.122))
     cables.stick(wire(v/10),wire((v+1)/10),.015,.015,rgb('252829'),3)
   last=new
  poles.commit('Objects',456);cables.commit('Objects',315,0)
def bridge():
 beams=Part();wire=Part();dk=rgb('773027');sun=rgb('b52f1c');s2=rgb('d04926')
 # two inclined trusses span each side of the bridge
 for s0,span,h in [(3032,187,32),(3219,187,32)]:
  for k in [-1,1]:
   def arch(t,x=0,y=0):
    return to_world(s0+span*t,k*(9.16-2.0*sin(t*pi)+x),-.71+sin(pi*t)*h+y)
   for j in range(40):
    t=j/40;n=(j+1)/40
    for offset in [-.79,.79]:
     beams.stick(arch(t,y=offset),arch(n,y=offset),.384,.385,sun,8)
    beams.stick(arch(t,y=-.78),arch(n,y=.79),.138,.138,s2,6)
    if j%2==0:
     beams.stick(arch(t,y=.83),arch(t,y=-.81),.153,.153,sun,6)
     wire.stick(arch(t,y=-.71),to_world(s0+span*t,k*7.83,-.215),.082,.086,dk,7)
   for u in [.19,.31,.43,.55,.67,.79]:
    if k<0:continue
    v=arch(u);p,f,r,b=ori(s0+span*u)
    q=v-2*(9.16-2.0*sin(pi*u))*r
    beams.stick(v,q,.245,.245,s2,8)
    beams.stick(v,arch(u+.054)-r*14,.138,.138,sun,6)
 for s in np.arange(3010,3450,42):
  for k in [-1,1]:
   p=to_world(s,k*5.9,-1.65);beams.stick(p,p-UP*27,1.11,1.4,rgb('94918b'),9)
 beams.commit('Objects',1150);wire.commit('Steel',820)
def torii(s,d,scale):
 b=Part();base,f,r,bank=ori(s);base=base+r*d;base[1]=-1
 r=norm(f*.38+r);a=np.cross(r,UP);c=rgb('bf341e');k=rgb('282620')
 def local(x,y,z=0):return base+(r*x+UP*y+a*z)*scale
 for side in [-1,1]:
  lo=local(side*3,0);hi=local(side*2.61,8.16)
  b.stick(lo,hi,.44*scale,.352*scale,c,12)
  b.stick(lo,local(side*2.883,2.24),.495*scale,.456*scale,k,12)
  b.stick(local(side*2.7,7.44),local(side*2.696,7.68),.481*scale,.47*scale,k,12)
 for y,w,m,h in [(6.36,8.4,c,.389),(7.54,9.9,c,.476),(7.97,10.6,k,.41)]:
  b.box(local(0,y),[w*scale,h*scale,.71*scale],m,[r,UP,a])
 b.box(local(0,7.03),[.65*scale,1.85*scale,.38*scale],c,[r,UP,a])
 b.commit('Objects',1050)
output_begin('landmarks')
railpost();launch();signage();power();bridge();torii(207,87,2.56);torii(2217,109,1.9)
end()
