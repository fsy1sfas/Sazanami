"""Conservative separations in metres using the real projected body hull, including both mirrors.

The game uses the rectangular test |ds|<=4.65, |dx|<=2.0. This additional independent
audit uses actual world-space projected vertices, not that rectangular threshold.
"""
from course import *
from scipy.spatial import ConvexHull
import json
def body_hull():
 b=(root/'Game/Art/FXXK.glb').read_bytes()
 m=struct.unpack_from('<I',b,12)[0];desc=json.loads(b[20:20+m]);offset=20+m+8
 chunks=[]
 for node in desc['nodes']:
  if 'mesh' not in node:continue
  for primitive in desc['meshes'][node['mesh']]['primitives']:
   acc=desc['accessors'][primitive['attributes']['POSITION']]
   buf=desc['bufferViews'][acc['bufferView']]
   assert acc['componentType']==5126 and acc['type']=='VEC3'
   p=np.ndarray((acc['count'],3),dtype='<f4',buffer=b,offset=offset+buf.get('byteOffset',0)+acc.get('byteOffset',0),strides=(buf.get('byteStride',12),4))
   chunks.append(p+np.asarray(node.get('translation',[0,0,0]),dtype=float))
 p=np.vstack(chunks)
 # x is right, local z points backwards
 xz=p[:,[0,2]]
 return xz[ConvexHull(xz).vertices].copy()
hull=body_hull()
def frames(s):
 t=(np.asarray(s)%length)/ds;i=np.floor(t).astype(np.int64)%n;w=t%1
 p=ribbon[i,:9]*(1-w[...,None])+ribbon[(i+1)%n,:9]*w[...,None]
 def normalize(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
 f=normalize(p[...,3:6]);b=ribbon[i,9]*(1-w)+ribbon[(i+1)%n,9]*w
 right=normalize(np.stack([-f[...,2],b,f[...,0]],-1));up=normalize(np.cross(right,f));right=normalize(np.cross(f,up))
 return p[...,:3],f,right,up
def car(s,x,h):
 pos,front,right,up=frames(s)
 c=np.cos(h)[...,None];sn=np.sin(h)[...,None]
 rw=(right*c-front*sn)[...,[0,2]]
 bk=(-front*c-right*sn)[...,[0,2]]
 center=(pos+x[...,None]*right+.009*up)[...,[0,2]]
 return center[...,None,:]+rw[...,None,:]*hull[:,0,None]+bk[...,None,:]*hull[:,1,None]
def projected_distance(a,b):
 # Separating axis theorem. Positive projection gap is a lower bound on planar separation.
 edges=np.concatenate([np.roll(a,1,axis=1)-a,np.roll(b,1,axis=1)-b],axis=1)
 axes=np.stack([-edges[:,:,1],edges[:,:,0]],axis=2)
 axes/=np.maximum(1.e-12,np.linalg.norm(axes,axis=2,keepdims=True))
 da=a@axes.transpose(0,2,1);db=b@axes.transpose(0,2,1)
 sep=np.maximum(da.min(axis=1)-db.max(axis=1),db.min(axis=1)-da.max(axis=1))
 return sep.max(axis=1)
def rail_margin(h):
 # Closest signed distance of the projected contour from the two inside lips at +/- 6.96m.
 # Each lip is the piecewise linear polyline used in the world generator (one sample every 0.96 m).
 i=np.floor((h[:,0]%length)/ds).astype(int)
 pos,f,r,up=frames(dist)
 xz=pos[:,[0,2]]
 rn=np.column_stack([-f[:,2],f[:,0]]);rn/=np.linalg.norm(rn,axis=1,keepdims=True)
 result=np.full(len(h),np.inf)
 for side in [1,-1]:
  rail=xz+rn*side*6.96
  a=rail[(i[:,None]+np.arange(-4,5))%n]
  b=rail[(i[:,None]+np.arange(-3,6))%n]
  segments=b-a;unit=segments/np.linalg.norm(segments,axis=-1,keepdims=True)
  inward=np.stack([unit[:,:,1],-unit[:,:,0]],axis=2)*side
  contour=car(h[:,0],h[:,1],h[:,3]+h[:,9])
  # Signed projection onto every supporting line in the local segment; taking a minimum
  # is conservative on a locally convex lip. A second distance to endpoints is reported separately.
  for j in range(a.shape[1]):
   gap=np.sum((contour-a[:,j,None,:])*inward[:,j,None,:],axis=2)
   result=np.minimum(result,gap.min(axis=1))
 return result
def contour_pass(traces,dt=1/120):
 results=[]
 for i,a in enumerate(traces):
  for j,b in enumerate(traces[i+1:],i+1):
   ix=np.where(abs(a[:,0]-b[:,0])<7.8)[0]
   if not len(ix):continue
   best=np.inf;at=0
   for k in range(0,len(ix),80):
    rows=ix[k:k+80];ha=a[rows];hb=b[rows]
    u=car(ha[:,0],ha[:,1],ha[:,2]);v=car(hb[:,0],hb[:,1],hb[:,2])
    gaps=projected_distance(u,v);q=np.argmin(gaps)
    if gaps[q]<best:best=gaps[q];at=rows[q]
   results.append((i,j,round(float(best),6),round((at+1)*dt,6),round(float(a[at,0]),4),round(float(a[at,1]),4),round(float(b[at,1]),4)))
 return results
def audit(path,competitors=3):
 rows=np.fromfile(work/(path+'.trace'),dtype='<f8').reshape(-1,13+4*competitors)
 h=rows[:,:13];others=rows[:,13:].reshape(len(h),competitors,4)
 margin=rail_margin(h);q=margin.argmin()
 print(path,'rail',margin[q],h[q,0],h[q,1])
 if competitors:
  traces=[np.c_[h[:,:2],h[:,3]+h[:,9]]]+[others[:,i,:][:,[0,1,3]] for i in range(competitors)]
  print('player=0; pairs and minima:',contour_pass(traces))
 return margin
if __name__=='__main__':
 print('hull',len(hull),hull.min(axis=0),hull.max(axis=0))
 for s in sys.argv[1:]:audit(s)

