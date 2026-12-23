points=[(0,0,14),(0,-190,14),(26,-319,18),(152,-444,20),(193,-531,23),(165,-618,28),(192,-697,33),(315,-786,41),(415,-802,43),(529,-732,40),(673,-731,36),(762,-673,31),(776,-590,26),(729,-478,23),(744,-378,22),(882,-252,24),(943,-127,20),(943,17,16),(907,140,16),(788,239,17),(740,339,22),(742,462,26),(706,539,27),(630,559,27),(456,510,23),(280,504,17),(100,459,15),(23,355,14),(0,208,14)]
if __name__=='__main__':
 from scipy.interpolate import CubicSpline
 import numpy as np
 from pathlib import Path
 import json
 a=np.array(points+points[:1],float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 c=CubicSpline(d,a,bc_type='periodic')
 t=np.linspace(0,d[-1],2000,endpoint=False);r=c(t);v=c(t,1);dv=c(t,2)
 h=(v[:,0]*dv[:,1]-v[:,1]*dv[:,0])/np.linalg.norm(v[:,:2],axis=1)**3
 print('metres',sum(np.linalg.norm(np.roll(r,-1,axis=0)-r,axis=1)),'min radius',1/max(abs(h)), 'max grade',max(abs(v[:,2])))
 path=' '.join(('M' if i==0 else 'L')+f'{x:.1f},{z:.1f}' for i,(x,z,y) in enumerate(r[::6]))
 Path('Research/route.svg').write_text(f'''<svg viewBox="-320 -940 1600 1660" xmlns="http://www.w3.org/2000/svg"><rect x="-320" y="-940" width="1600" height="1660" fill="#14222d"/><path fill="#1e6380" d="{path} Z" stroke-width="16" stroke="#f4f2e8"/><g font-size="36" font-family="Arial" fill="#f4f2e8"><text x="-285" y="-780">SAZANAMI</text><text x="-285" y="-720">LAKE LOOP</text><text x="-280" y="0">01  START →</text><text x="-260" y="-510">02  RIDGE</text><text x="320" y="-850">03  FOREST</text><text x="830" y="-420">04  S-BENDS</text><text x="345" y="610">05  BRIDGE</text><text x="365" y="-40">LAKE</text></g><path d="M-20,-75 L0,-145 L20,-75 Z" fill="#ef5220"/></svg>''',encoding='utf8')
 Path('Research/route.json').write_text(json.dumps(points))
