from sound import *
def fx():
 n=R*6;t=np.arange(n)/R
 def breeze(a,b):
  return rollnoise(n,a,b)
 def stereo(mid,s):
  return np.column_stack((mid+s,mid-s))
 write('road',stereo((breeze(58,165)+.57*breeze(290,1300)+.17*breeze(2200,4700))*(1+.11*breeze(.5,6)),.39*breeze(160,3100)),.12)
 write('wind',stereo((breeze(78,390)+.73*breeze(450,1850)+.22*breeze(2800,7000))*(1+.145*breeze(.3,2)),.54*breeze(230,2800)),.115)
 s=0
 for base in [612,846,1071,1750]:
  freq=base*(1+.018*breeze(1,13)+.009*breeze(20,65))
  p=np.cumsum(freq)/R;p-=np.arange(n)/n*(p[-1]-np.round(p[-1]))
  s+=(np.sin(2*pi*p)+.29*np.sin(4*pi*p))*(.52+.26*breeze(.6,12))*(900/base)**.7
 write('skid',np.tanh(s*.59+breeze(450,4900)*.44+breeze(100,430)*.26),.133)
 def one(name,sec,layers,level=.135):
  n=int(R*sec);t=np.arange(n)/R; y=np.zeros(n)
  for delay,amp,dec,lo,hi in layers:
   u=np.maximum(0,t-delay)
   if lo<0:a=np.sin(2*pi*(-lo*u+(hi+lo)*(1-np.exp(-u*41))/41))
   else:a=rollnoise(n,lo,hi)
   y+=amp*a*(1-np.exp(-u*3000))*np.exp(-dec*u)
  y=np.tanh(y)*np.minimum(1,70*(sec-t))
  write(name,y,level)
 one('hit',.73,[(0,1.2,29,110,1300),(.003,1.25,12,-49,162),(.012,.74,22,40,260),(.03,.5,18,1200,5000),(.074,.54,31,127,670),(.11,.26,26,1100,8100),(.16,.27,18,135,310),(.2,.12,17,-243,238)])
 one('scrape',.64,[(0,.68,5,350,4400),(.01,.57,8,130,410),(.14,.38,13,2000,8300)]+[(i*.033,rng.uniform(.13,.48),54,700,4500) for i in range(11)]+[(.06,.15,12,-1280,820),(.09,.08,11,-2230,1910)])
 one('shift',.23,[(0,.55,52,140,730),(.009,.64,39,-83,180),(.022,.2,53,2000,4400),(.042,.31,28,165,400),(.045,.31,26,470,2500),(.07,.11,29,-545,260)])
 for name,base,dur in [('tick',660,.28),('go',1320,.66)]:
  one(name,dur,[(0,.55,4/dur,-base,base),(.001,.12,9/dur,-base*2,base*2),(.015,.2,3.7/dur,-base/2,base/2),(.035,.19,6/dur,-base*1.5,base*1.5),(.001,.11,130,620,4300)],.155)
if __name__=='__main__':fx()
