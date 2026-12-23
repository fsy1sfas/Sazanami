from sound import *
def play():
 t=np.arange(18*R)/R;mix=np.zeros((len(t),2))
 def read(name):
  return sf.read('../'+name+'.ogg',always_2d=True)[0]
 def event(name,sec,gain):
  x=read(name); start=round(sec*R)
  mix[start:start+len(x)]+=x*gain
 rpm=np.interp(t,[0,1.6,2.5,3.15,5.55,5.68,7.66,7.8,10.35,10.5,11.6,13.4,14.2,16.4,16.54,18],[1400,1400,3600,3100,8940,5680,8890,6110,8910,6710,7250,4760,5610,8650,6410,7330])
 throttle=np.interp(t,[0,1.6,2.45,2.76,3.0,3.1,11.6,11.75,13.38,13.65,14.05,14.25,18],[0,0,.72,.05,.1,1,1,0,.04,.5,.12,1,1])
 for i in [5.55,7.66,10.35,16.4]:
  throttle*=np.interp(t-i,[-.055,.013,.084,.17],[1,.02,.03,1]);event('shift',i,.52)
 bins=[1400,3200,5600,8200]
 pos=np.interp(np.log(rpm),np.log(bins),np.arange(4))
 for j,b in enumerate(bins):
  for driven in [0,1]:
   g=np.cos(pi/2*np.minimum(abs(pos-j),1))*np.sqrt(throttle if driven else 1-throttle)
   a=read('v12_'+('on_' if driven else 'off_')+str(b))[:,0]
   idx=np.cumsum(rpm/b)%len(a)
   mix[:]+=np.interp(idx,np.arange(len(a)),a)[:,None]*g[:,None]*.65
 speed=np.interp(t,[0,3,11.5,14,18],[0,0,.9,.44,.86])
 for name,g in [('road',.24*speed),('wind',.34*speed**2),('skid',.31*np.interp(t,[11.75,12.15,12.74,13.6],[0,1,.82,0]))]:
  a=read(name); mix[:]+=a[np.arange(len(t))%len(a)]*g[:,None]
 for i in [0,1,2]:event('tick',i,.45)
 event('go',3,.52)
 if Path('../score.ogg').exists():mix[:]+=read('score')[R*26:R*44]*.32
 sf.write('drive.wav',mix,R)
 print('peak',abs(mix).max())
if __name__=='__main__':play()
