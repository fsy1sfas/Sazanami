from model import *
def simulate_tag(tag,params=Gains(),show=False,x0=None,step=.2):
 r=interpolate_plan(tag,step)
 if x0 is None:
  x0=start()
  if r[0,0]>.01:
   x0[:5]=r[0,:5];x0[5]=x0[4]*x0[2]/(1.11*(13.15+.00146*x0[2]**2));x0[6]=1.;x0[10]=r[0,10];x0[11]=6
 sol=chase(r,params,x0);h,u,m=sol
 s=h[1:,0]
 def res(j):return np.interp(s,r[:,0],r[:,j])
 err=h[1:,1]-res(1);dv=h[1:,2]-res(2);dh=h[1:,3]-res(3);dw=h[1:,4]-res(4)
 gap=6.96-abs(h[1:,1])-np.maximum(1.205+abs(np.sin(h[1:,3]+h[1:,9]))*.68,1.025+2.28*abs(np.sin(h[1:,3]+h[1:,9])))
 print('%s %.5f t %.4f end %.1f near wall %.3f box %.3f@%.1f | track %.2f dv[%.2f,%.2f] S%.2f'%(tag,params.pace,len(u)/120,s[-1],m[:,7].min(),gap.min(),s[gap.argmin()],max(abs(err)),dv.min(),dv.max(),u[:,3].sum()/120))
 if show:
  print('   s     v   x      err    dv    dh     dYaw    u     z    throttle br    slide    room')
  for i in np.arange(0,len(u),show):
   print('%6.1f %4.1f %5.2f %6.2f %5.2f %6.3f %6.3f %6.2f %6.2f %4.2f %4.2f %4.2f %5.2f'%(s[i],h[i+1,2],h[i+1,1],err[i],dv[i],dh[i],dw[i],u[i,2],m[i,3]/m[i,2],h[i+1,6],h[i+1,7],h[i+1,8],gap[i]))
 return sol
if __name__=='__main__':
 for tag in sys.argv[1:]:
  for pace in [1.,.999,.998,.997,.996,.995,.99,.985,.98,.975]:
   sol=simulate_tag(tag,Gains(pace=pace))
   if pace==.997:save(sol,tag+'-997')
