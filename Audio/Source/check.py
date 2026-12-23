from sound import *
for p in Path('..').glob('*.ogg'):
 a,r=sf.read(p,always_2d=True)
 assert r==48000 and np.isfinite(a).all() and .01<rms(a)<.4 and abs(a).max()<1.0
 print(p.name,len(a)/r,round(abs(a).max(),3),round(rms(a),3),round(abs(a[0]-a[-1]).max(),4))
 if p.name=='score.ogg':sf.write('seam.wav',np.vstack([a[-8*R:],a[:8*R]]),r)
