from course import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import ctypes as ct
from dataclasses import dataclass
lib=ct.CDLL(str(work/'sim.dll'))
pointer=ct.c_void_p;numi=ct.c_int;real=ct.c_double
lib.init.argtypes=[numi,real,pointer]
lib.init.restype=None
flt=np.ascontiguousarray(ribbon,np.float32)
lib.init(n,length,flt.ctypes.data)
lib.simulate.argtypes=[pointer,pointer,pointer,numi,real,numi];lib.simulate.restype=numi
lib.follow.argtypes=[pointer,pointer,pointer,numi,real,pointer,numi,real,pointer];lib.follow.restype=numi
def ptr(a):
 assert a.dtype==np.float64 and a.flags['C_CONTIGUOUS']
 return a.ctypes.data
@dataclass
class Gains:
 grip:float=.986
 pace:float=1.
 k1:float=10.42
 k2:float=6.25
 k3:float=.25
 gaslead:float=.043
 brlead:float=.038
 steerlead:float=.025
 feedback:float=.32
 extra:float=.0
 assisted:float=0.
 boostlead:float=.002

def start(lane=-2.18):
 return np.array([0.,lane,0.,0.,0.,0.,.55,0.,0.,0.,1.,1.,0.])

def forward(keys,x0=None,goal=finish,assist=False):
 keys=np.ascontiguousarray(keys,dtype=np.float64);count=len(keys)
 assert keys.shape==(count,5)
 h=np.empty((count+1,13),float)
 h[0]=start() if x0 is None else x0
 measures=np.empty((count,8))
 steps=lib.simulate(ptr(h),ptr(keys),ptr(measures),count,goal,int(assist))
 return h[:steps+1],keys[:steps],measures[:steps]

def interpolate_plan(tag,step=.2,offset=0.,smooth=.65):
 src=np.load(work/(tag+'.npz'));s=src['s']+offset;mid_s=.5*(s[:-1]+s[1:]);z=src['z']
 dist=np.arange(s[0],s[-1]+step+.01,step)
 q=np.empty((len(dist),12))
 q[:,0]=dist
 q[:,1:5]=PchipInterpolator(s,np.c_[z[:,0]*5,src['v'],z[:,1]*.1,z[:,3]*.4],axis=0)(np.minimum(dist,s[-1]))
 q[:,2]=np.sqrt(np.interp(dist,s,src['v']**2))
 q[:,5]=np.interp(dist,mid_s,src['cmd'])
 j=np.searchsorted(s[1:],dist).clip(0,len(s)-2)
 for col,i in [(6,6),(7,7),(9,8)]:
  q[:,col]=z[j,i]
  if smooth>0:q[:,col]=gaussian_filter1d(q[:,col],smooth/step,mode='nearest')
 q[:,8]=0.
 if 'hand' in src:q[:,8]=src['hand'][j]
 q[:,10]=np.interp(dist,s,z[:,4]);q[:,11]=np.interp(dist,s,src['t'])
 return q
def chase(ref,par=Gains(),x0=None,goal=finish,count=10800):
 keys=np.empty((count,5));h=np.empty((count+1,13));obs=np.empty((count,8))
 if x0 is None:x0=start()
 h[0]=x0
 p=np.array(list(vars(par).values()),float)
 assert p.size==12
 n=lib.follow(ptr(h),ptr(keys),ptr(obs),count,goal,ptr(ref),len(ref),1./(ref[1,0]-ref[0,0]),ptr(p))
 return h[:n+1],keys[:n],obs[:n]
def save(sol,name):
 h,u,m=sol
 np.savez(work/(name+'.npz'),h=h,u=u,m=m)
def read(name):
 a=np.load(work/(name+'.npz'));return a['h'],a['u'],a['m']
def diagnostics(sol,ref=None,verbose=False):
 h,u,m=sol
 dist=h[:,0];x=h[:,1];v=h[:,2]
 left=m[:,7]
 edge=6.96-(np.abs(x)+1.21*np.abs(np.cos(h[:,3]+h[:,9]))+2.55*np.abs(np.sin(h[:,3]+h[:,9])))
 if ref is not None:
  err=x-np.interp(dist,ref[:,0],ref[:,1]);dv=v-np.interp(dist,ref[:,0],ref[:,2])
  print('max x error',abs(err).max(),'max v err',dv.max(),dv.min())
  if verbose:
   print(' s       v    x      err     dv    e    u')
   for i in np.searchsorted(dist,np.arange(0,dist[-1],75)):
    print('%6.1f %5.1f %6.2f %6.2f %6.2f %.2f %+.2f'%(dist[i],v[i],x[i],err[i],dv[i],h[i,10],u[min(i,len(u)-1),2]))
 print('end',dist[-1],'t',len(u)/120,'minimum barrier',min(left),'at',dist[np.argmin(left)],'box margin',min(edge),'at',dist[np.argmin(edge)],'peak',v.max()*3.6,'end KERS',h[-1,10],flush=True)
if __name__=='__main__':
 for a in sys.argv[1:]:
  ref=interpolate_plan(a)
  sol=chase(ref)
  diagnostics(sol,ref,True)
  save(sol,a+'-control')
