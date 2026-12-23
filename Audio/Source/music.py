from sound import *
# Lake light / 128 BPM / 48 measures in 4/4
B=60/128; N=int(B*192*R)
drums=np.zeros((N,2),np.float32); pitched=np.zeros_like(drums); space=np.zeros_like(drums)
def place(bus,at,x,pan=0,send=0):
 pos=round(at*B*R)%N
 pair=np.asarray(x)[:,None]*np.sqrt([1-pan,1+pan])[None,:]
 for dst,m in [(bus,1),(space,send)]:
  if not m:continue
  left=min(len(x),N-pos)
  dst[pos:pos+left]+=m*pair[:left]
  if left<len(x):dst[:len(x)-left]+=m*pair[left:]
def timeline(seconds): return np.arange(int(seconds*R))/R
def noise(t,l,h):return rollnoise(len(t),l,h)
def taper(t,d=.01):return np.minimum(1,(t[-1]-t)/d)
def kit():
 t=timeline(.49)
 kick=np.sin(2*pi*(50*t+2.88*(1-np.exp(-t*62))+.56*(1-np.exp(-t*290))))*np.exp(-7.85*t)+.17*noise(t,3500,7300)*np.exp(-255*t)
 kick=np.tanh(kick*1.68)*taper(t)*np.minimum(1,t/.0005)
 t=timeline(.36)
 clap=(noise(t,970,7600)*.53+.31*noise(t,310,1900))*sum(np.where(t>=j,np.exp(-q*(t-j)),0) for j,q in [(0,237),(.009,196),(.021,23)])
 clap+=.49*np.sin(2*pi*(181*t+.6*(1-np.exp(-t*90))))*np.exp(-24*t)
 clap*=taper(t)
 for bar in range(48):
  at=bar*4
  for q in range(4):
   if (bar not in [0,1,24,25,26,27,47] and not(bar%8==7 and q==3)) or (bar in [0,24,47] and q==0):
    place(drums,at+q,kick*.64)
   if q%2 and 3<bar<47 and bar not in range(24,28):
    place(drums,at+q+.008,clap*.37,.04,.19)
   if bar in range(24,28) or bar==47:continue
   for i in ([.5] if bar<8 or 28<=bar<32 else [.255,.5,.76]):
    t=timeline(.23); hat=noise(t,7100,14300)+.17*(np.sin(2*pi*7460*t)+np.sin(2*pi*8700*t))
    place(drums,at+q+i,hat*np.exp(-t*(20 if i==.5 else 72))*taper(t)*(.072 if i==.5 else .033)*rng.uniform(.82,1.15),rng.uniform(-.55,.55),.12)
  if bar in [7,15,23,31,39,46]:
   for i in range(4 if bar in [7,23,46] else 8):
    place(drums,at+3+i/8,clap*(.05+.026*i),-.22,.22)
  if bar in [0,8,16,24,32,40]:
   t=timeline(2.9)
   c=noise(t,3000,13500)*np.exp(-1.85*t)*taper(t)
   place(drums,at,c*.092,-.21,.33)
   place(drums,at-2,c[:int(B*R*2)][::-1]*.078,.36,.38)
def hz(m):return 440*2**((m-69)/12)
def note(at,m,beats,level,role,pan=0):
 f=hz(m); dur=beats*B; tail=dict(pad=.86,bass=.04,lead=.38,pluck=.35)[role]
 t=timeline(dur+tail)
 def osc(detune=0):return 2*pi*f*(1+detune)*t
 stop=np.exp(-np.maximum(0,t-dur)*5/tail)*taper(t)
 if role=='bass':
  ph=osc()
  x=(np.sin(ph)+.45*np.sin(2*ph+.14)+(.19+.3*np.exp(-17*t))*np.sin(3*ph)+.18*np.sin(4*ph))*stop*(1-np.exp(-t*155))
  send=0
 elif role=='pad':
  x=sum(np.sin(osc(d)*i+rng.random()*6)/i**1.25 for d in [-.0028,.0031] for i in range(1,7))*.54
  x*=stop*(1-np.exp(-t*4.7));send=.6
 elif role=='lead':
  ph=osc()+.26*np.sin(2*pi*5.2*t)*np.minimum(t*3,1)
  x=sum((np.sin(i*ph)+.42*np.sin(i*osc(.0035))+.36*np.sin(i*osc(-.004)))/i**1.16 for i in range(1,8))
  x=np.tanh(x)*stop*(1-np.exp(-t*89))*(.6+.4*np.exp(-5*t));send=.45
 else:
  ph=osc()
  x=(np.sin(ph+.98*np.sin(ph*2.003)*np.exp(-t*15))+.46*np.sin(2*ph+.4)+.18*np.sin(3.01*ph))*np.exp(-t*6.2)*stop*(1-np.exp(-t*290));send=.65
 place(pitched,at,x*level,pan,send)
# Bbmaj9, D minor 9, F add9, Csus; alternate bass and suspension on second cycle
chords=[(34,[53,57,60,62,65]),(38,[53,57,60,64,69]),(29,[53,57,60,67,69]),(36,[55,58,62,65,67]),
        (34,[53,57,60,62,69]),(31,[53,58,62,65,69]),(38,[53,57,60,64,69]),(36,[52,55,60,62,67])]
melody=[[(0,74,1.45),(1.5,72,.42),(2.25,69,1.6),(4,65,.7),(5,67,.42),(5.75,69,1.3)],
 [(0,76,.92),(1,74,2.15),(3.5,69,.38),(4.25,72,.5),(5,74,1.5)],
 [(.5,77,1.1),(1.75,76,.46),(2.5,72,1.3),(4,69,.6),(4.75,67,.47),(5.5,65,1.35)],
 [(0,67,1.24),(1.5,69,.42),(2.25,67,.66),(3.5,64,1.85),(6.5,65,.42),(7.25,69,.54)]]
def compose():
 for section in range(24):
  a=section*8;root,chord=chords[section%8]; breakdown=12<=section<=13
  for i,m in enumerate(chord):
   note(a+i*.023,m,7.85,.087 if breakdown else .068,'pad',[-.65,.53,-.28,.75,.1][i])
  for bar in range(2):
   if not breakdown and section!=0 and not(section==23 and bar):
    for i,l in [(0,.8),(1,.38),(1.5,.37),(2,.68),(2.75,.42),(3.5,.39)]:
     note(a+bar*4+i,root+(12 if i==2.75 else 0),l,.265,'bass')
   else:note(a+4*bar,root,3.15,.125,'bass')
   seq=[0,2,3,1,4,3,2,1] if bar==0 else [0,2,4,1,3,2,1,2]
   for i,k in enumerate(seq):
    if (breakdown or section<3) and i in [1,3,4,7]: continue
    if section==23 and bar and i>2:continue
    note(a+bar*4+i*.5,chord[k]+(12 if section in [2,3,12,13,14,15] else 0),.37,.104 if i%2==0 else .072,'pluck',-.38 if i%2 else .35)
  if section in range(4,12) or section in range(16,24):
   for j,(offset,m,l) in enumerate(melody[section%4]):
    if section%8>=4 and j==0:m+=5 if section%4==0 else -5
    if section==23 and offset>=6:continue
    note(a+offset,m,l,.196,'lead',-.06)
    if section>=16:note(a+offset+.009,m-12,l,.083,'lead',.27)
    if section%8>=4 and j in [1,3]:note(a+offset+.75,m+12,.25,.06,'pluck',.61)
def finish():
 beat=(np.arange(N)%round(B*R))/R
 duck=1-.67*np.exp(-beat*11.3)
 pitched[:]*=duck[:,None]
 for c in [0,1]:
  # Circular convolution preserves tails and reflections at the lap boundary.
  t=timeline(2.8); impulse=noise(t,420,5500)*np.exp(-t*2.3)*np.minimum(1,t/.029)
  impulse*=.31/np.linalg.norm(impulse)
  wet=np.fft.irfft(np.fft.rfft(space[:,c])*np.fft.rfft(impulse,N),N)
  pitched[:,c]+=wet+.32*np.roll(space[:,1-c],round(R*B*.75))+.17*np.roll(space[:,c],round(R*B*1.5))
 mix=np.tanh((pitched+drums)*1.25)
 write('score',mix,.182)
if __name__=='__main__':kit();compose();finish()
