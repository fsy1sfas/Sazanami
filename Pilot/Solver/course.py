"""Read only the game's track samples. s and lateral offsets are metres."""
from pathlib import Path
import os, sys, struct
base=Path(__file__).resolve().parents[1]
root=base.parent
work=base/'Work'
work.mkdir(exist_ok=True)
sys.path.insert(0,str(work/'packages'))
import numpy as np
from scipy.interpolate import CubicSpline
raw=(root/'Game/Art/ribbon.fxx').read_bytes()
n,length=struct.unpack_from('<If',raw)
ribbon=np.frombuffer(raw[8:],dtype='<f4').reshape(n,11).astype(float)
ds=length/n
finish=length+26.
dist=np.arange(n)*ds
curve=ribbon[:,10]
slopes=ribbon[:,4]
def k_at(s):
 return curve[np.floor((np.asarray(s)%length)/ds).astype(int)%n]
def grade(s):return np.interp(np.asarray(s)%length,np.r_[dist,length],np.r_[slopes,slopes[0]])
kc=np.r_[0.,curve.cumsum()]*ds
def k_cumulative(s):
 s=np.asarray(s);return np.interp(s%length,np.r_[dist,length],kc)+np.floor(s/length)*kc[-1]
def guide(s,cap=87.):
 v=np.minimum(cap,np.sqrt(13.15/np.maximum(.0001,abs(curve)-.00135)))
 for j in range(2*n-1,-1,-1):
  a=j%n;b=(j+1)%n
  v[a]=min(v[a],(v[b]*v[b]+2*ds*14.)**.5)
 v=np.interp(s%length,np.r_[dist,length],np.r_[v,v[0]])
 for i in range(1,len(v)):
  v[i]=min(v[i],(v[i-1]**2+2*(s[i]-s[i-1])*min(11.,490/max(13.,v[i-1])-.00056*v[i-1]**2-.63))**.5)
 return v
def begin_report():
 print(f'Track {length:.6f}, finish {finish:.6f}, n={n}.',flush=True)

