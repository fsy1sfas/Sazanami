"""Minimum-time, free-line optimal control for the road in the original game.
This generates a spatial plan only. All times for delivery are from Godot, not this model.
"""
from course import *
import casadi as ca
import argparse, time, math
from dataclasses import dataclass
@dataclass
class Setup:
 size:float=4.5
 width:float=5.30
 grip:float=.985
 margin:float=1.
 delay:float=.07
 smooth:float=.0004
 start:float=-2.18
 flying:bool=False
 endurance:bool=False
 race:bool=True
 optimistic:bool=False
 maxiter:int=320
 boost:bool=True
 tag:str='start'
 load:str=''
 verbose:int=3
 scheme:str='std'
 warm:bool=False
 warm_goal:float=.55
 wf:float=.03
 high:float=5.61
 margin0:float=.084
 old:float=.0
 hshape:float=.91
 fixhand:str=''
 shiftmap:str=''
 xcorr:str=''
 maxbend:float=0.
 maxangle:float=.49
 sticky:float=0.
 handlag:float=1.
 tirelag:float=.00415
 widthfix:float=0.
 linrate:float=0.
 calmu:float=.003
 reserves:float=0.
 hand:float=1.
 handpen:float=.00010
 slew:float=.0002
 seedhand:float=.96
 traction:float=1.0
 brake_limit:float=1.
 actuator:float=1.
 reg:float=1.
 minenergy:float=.009
 offset:float=.0
 force:float=0.
 penalty:float=0.
 slipmax:float=.37
 passx:float=5.585
 xclear:float=5.812
 v0choice:bool=False
 time_warm:float=0.
 opt_start:int=0
 minsteps:float=0.
 trace:str=''
 saveprefix:str=''
 ebrake:float=0.
 startspeed:float=84.
 surge:float=1.
 reservex:float=5.88
 gear:float=0.
 wide:float=0.
 lap0:float=1.

def solve(args,extra=None):
 begin_report()
 st=time.monotonic()
 N=int(np.round((length if args.flying else finish)/args.size))
 D=np.linspace(26 if args.flying else 0,finish,N+1);pos=.5*(D[:-1]+D[1:]);step=np.diff(D)
 k=np.diff(k_cumulative(D))/step; grade_i=grade(pos)
 ref_v=guide(D)
 if not args.flying:
  ref_v[0]=0.
  for i in range(1,N+1):
   a=ref_v[i-1];ref_v[i]=min(ref_v[i],(a*a+2*step[i-1]*min(11.7,490/max(12,a)-.00056*a*a-.68))**.5)
 else:
  ref_v[:]=np.minimum(86.,ref_v)
 ref_yaw=np.clip(k_at(D)*ref_v,-.49,.49)
 # variables are interleaved by station to preserve the banded KKT structure
 # x/5, psi/.1, speed^2/3600, yaw/.4, energy, command, throttle, brake, deployment
 lo=np.tile([-args.width/5,-5.6,.002,-2.72,args.minenergy,-1.,0.,0.,0.,0.,0.,-.6],(N+1,1))
 hi=np.tile([args.width/5,5.6,(101/60)**2,2.72,1.,1.,1.,args.brake_limit,1. if args.boost else 0.,1.,args.hand,.6],(N+1,1))
 initial=np.zeros_like(lo);initial[:,2]=(ref_v/60)**2;initial[:,3]=ref_yaw/.4
 initial[:,4]=np.linspace(.997,.1,N+1)
 initial[:,5]=np.clip(ref_yaw*ref_v/(13.15+.00146*ref_v**2),-1,1)
 initial[:,6]=.56;initial[:,7]=.16;initial[:,8]=.11
 # Controlled pulses of the handbrake are permitted only while decelerating.
 if args.hand:
  maxh=np.zeros(N+1)
  for a1,b1 in [(388,594),(635,693),(894,1017),(1230,1400),(1550,1665),(2160,2329),(2368,2516),(2630,2792),(3240,3414)]:
   maxh[(D>a1)&(D<b1)]=args.hand
  hi[:,10]=maxh
 if args.race and not args.flying:
  # reserve a separate passing lane through the field; can be refined from measured time of intersection
  limits=np.interp(D,[0,16,26,34,43,53,65,76,86,98,151,198,285],[-1.8,-2.42,-3.95,-4.86,-5.35,-args.passx+.02,-args.passx,-args.passx,-5.48,-3.83,-2.4,args.width,args.width])
  lo[:,0]=np.minimum(lo[:,0],-np.interp(D,[0,25,40,92,130],[args.width,args.width,5.642,5.642,args.width])/5)
  hi[:,0]=np.minimum(hi[:,0],limits/5)
  initial[:,0]=np.minimum(-.4,hi[:,0]-.04)
 if extra is not None:extra(D,lo,hi,initial)
 if args.load:
  ref=np.load(work/(args.load+'.npz'))
  for i in range(min(12,ref['z'].shape[1])):initial[:,i]=np.interp(D,ref['s'],ref['z'][:,i])
  if args.hand>0 and ref['z'].shape[1]==9:
   initial[:,10]=np.minimum(initial[:,7]*args.seedhand,hi[:,10])
   for i,dt in enumerate(step/np.maximum(ref_v[:-1],2.)):
    initial[i+1,9]=np.clip(initial[i,9]+dt*(5.55*initial[i,10]-2.25),0,1)
 if args.fixhand:
  vals=np.load(work/(args.fixhand+'.npz'))
  hh=np.interp(pos,(vals['s'][:-1]+vals['s'][1:])*.5,vals['z'][:-1,10])
  lo[:-1,10]=hi[:-1,10]=np.clip(hh,0,1)
 if args.warm:
  lo[-1,4]=args.warm_goal
  lo[-1,0]=hi[-1,0]=-.75
  lo[-1,1]=hi[-1,1]=0.
  lo[-1,3]=hi[-1,3]=0.
 if args.maxbend>0.:
  lo[:,1]=-args.maxbend/.1;hi[:,1]=args.maxbend/.1
 if args.widthfix:
  # hard no-grind reserve on sustained shoulder runs, extra space on long on-ramps
  shape=np.array([0,100,180,215,280,467,530,610,690,710,760,820,882,929,988,1095,1180,1205,1267,1313,1336,1390,1484,1530,1618,1727,1811,1850,1923,2040,2200,2250,2330,2420,2490,2512,2544,2633,2696,2718,2790,2875,2934,3003,3170,3265,3357,3430,3500,3600,3653,3679,3716,3980])
  widths=np.array([6.,6.,5.55,5.49,5.535,5.55,5.53,5.53,5.50,5.51,5.52,5.53,5.49,5.5,5.53,5.52,5.52,5.5,5.47,5.3,5.48,5.55,5.54,5.53,5.5,5.52,5.56,5.48,5.52,5.55,5.51,5.53,5.52,5.54,5.46,5.36,5.47,5.51,5.40,5.37,5.51,5.47,5.36,5.45,5.43,5.54,5.54,5.54,5.53,5.52,5.5,5.39,5.51,5.49])
  widths=5.53+(widths-5.53)*args.widthfix
  reserve=np.interp(D,shape,widths)
  lo[:,0]=np.maximum(lo[:,0],-reserve/5);hi[:,0]=np.minimum(hi[:,0],reserve/5)
 if args.xcorr:
  corr=np.load(work/(args.xcorr+'.npz'));rr=np.interp(D,corr['d'],corr['m'])
  hi[:,0]=np.minimum(hi[:,0],rr/5);lo[:,0]=np.maximum(lo[:,0],-rr/5)
 if args.opt_start>0:
  hi[0,4]=1.;lo[0,4]=.05
 if args.flying:
  if not args.endurance:
   lo[0,4]=hi[0,4]=args.lap0
   lo[0,2]=hi[0,2]=(args.startspeed/60.)**2
 else:
  lo[0,:5]=hi[0,:5]=[args.start/5,0.,0.,0.,1.]
  lo[1:,2]=np.maximum(lo[1:,2],np.minimum(.095,D[1:]*.002))
 lo[-1,5:9]=hi[-1,5:9]=0.
 lo[-1,10]=hi[-1,10]=0.
 lo[0,9]=hi[0,9]=0.
 lo[0,11]=hi[0,11]=0.
 if args.v0choice:
  lo[0,2]=(78./60.)**2;hi[0,2]=(86./60.)**2
  lo[0,4]=.08;hi[0,4]=.985
 initial=np.clip(initial,lo,hi)
 opt=ca.MX.sym('o',12,N+1)
 x=opt[0,:]*5;psi=opt[1,:]*.1;q=opt[2,:]*3600.;yaw=opt[3,:]*.4;bat=opt[4,:]
 z=opt[5,0:N];acc=opt[6,0:N];br=opt[7,0:N];boost=opt[8,0:N]
 v=ca.sqrt(q+1.e-7)
 slide=opt[9,:];hand=opt[10,:-1];drift=opt[11,:]
 def ab(r):return r[:,:-1],r[:,1:]
 def mid(r):a,b=ab(r);return (a+b)*.5
 def dif(r):a,b=ab(r);return b-a
 def sm(x,y,eps=.0004):return .5*(x+y-ca.sqrt((x-y)**2+eps))
 def row(a):return ca.DM(a).T
 vm=mid(v);xm=mid(x);pm=mid(psi)
 ke=row(k);ds0=row(step);terrain=row(grade_i)
 scale=(1-ke*xm)/ca.cos(pm)
 dt=scale*ds0/vm
 load_min=13.15+.00146*vm*vm
 maxrate=args.grip*sm(1.069,load_min/vm,.000002)*(1-.235*br)
 command=z*maxrate
 y0,y1=ab(yaw)
 rate=12.-7.*mid(slide)
 mult=ca.exp(-rate*dt)
 mean=command+(y0-command)*(1.-mult)/(rate*dt)*(1.-args.tirelag*rate)
 traction=11.3+.0011*vm*vm
 force=sm(traction,478./vm)
 surge=sm(traction+1.24,601./vm)
 engine=force*acc+(surge-force)*boost*args.surge
 coast=.00056*vm**2+.34+.007*vm+(1.-acc)*1.05+terrain*9.81
 brake=(15.7+.00056*vm**2)*br
 accel=engine-coast-brake-args.ebrake*br-6.55*hand-.14*vm*mid(slide)
 if args.shiftmap:
  shift=np.load(work/(args.shiftmap+'.npz'))
  accel-=row(np.interp(pos,shift['s'],shift['cut']))
 if args.gear>0:
  # smooth proxy for torque interruption during a shift.
  for vshift in [30.141,42.946,54.47,66.93,79.39]:
   accel-=args.gear*ca.exp(-((vm-vshift)/1.12)**2)*engine*(.0265*engine)
 if args.wide>0:
  edge=ca.sqrt(xm*xm+.00001)
  accel-=args.wide*(1.+.03*vm)*(.5+.5*ca.tanh((edge-5.55)/.025))
 regen=(.005*(1-boost)+.117*br+.010*(1.-acc))*args.reg-.099*boost
 if not args.flying:regen=regen*row(np.minimum(1.,np.sqrt(pos*23.)*.06))
 # Continuous shooting on a spatial mesh. Track curvature is integrated, not just sampled at peaks.
 equations=[];bounds1=[];bounds2=[]
 def add(r,a=0.,b=0.):
  equations.append(ca.vec(r));n0=r.numel()
  bounds1.append(np.broadcast_to(a,n0));bounds2.append(np.broadcast_to(b,n0))
 add((dif(x)-ds0*scale*ca.sin(pm))*.45)
 add((dif(psi)-dt*mean+ds0*ke)*10.)
 add((dif(q)-2.*ds0*scale*accel)/150.)
 add((y1-command-(y0-command)*mult)*2.5)
 # First-order direction of the rear axle follows the car's actual slip model.
 r0,r1=ab(drift)
 slideforce=(slide[:,:-1]*(.5+.5*args.tirelag/dt)+slide[:,1:]*(.5-.5*args.tirelag/dt))*sm(.39,vm*.013,.000001)*z*args.hshape+mean*vm*.0026
 add((r1-slideforce-(r0-slideforce)*ca.exp(-dt*6.6))*4.)
 # allow charge to overflow, since a completely full battery cannot take more
 add((dif(bat)-dt*regen)*33.,-np.inf,0.)
 add(boost-acc,-np.inf,0.)
 add(boost+br,-np.inf,1.)
 add(acc+br,-np.inf,1.+args.force)
 add(boost+hand,-np.inf,1.)
 if args.hand:
  # Saturating slide response. Mix at the front of a sample only when the paddle is switching.
  trial=slide[:,:-1]+(5.55*hand-2.25)*dt
  pred=sm(-sm(-trial,0,0.000056),1.,.0000004)
  add((slide[:,1:]-pred)*3.8)
 else:add(slide[:,1:]) 
 if args.v0choice:add(v[0]+7.7*bat[0],-np.inf,87.35)
 if args.actuator>0:
  next_z=z[:,1:];prev_z=z[:,:-1]
  # A full lock reversal has a faster neutral crossing and a slower rise near the stops.
  di=(dt[:,:-1]+dt[:,1:])*.5
  # Approximate rack, including saturation above 0.901 at road speed.
  add(next_z-(prev_z+(1.11-prev_z)*(1.-ca.exp(-di*(12.72-2.87*ca.tanh(prev_z*5.))*args.actuator))),-np.inf,0.)
  add(-next_z-(-prev_z+(1.11+prev_z)*(1.-ca.exp(-di*(12.72+2.87*ca.tanh(prev_z*5.))*args.actuator))),-np.inf,0.)
 if args.minsteps:
  di=(dt[:,:-1]+dt[:,1:])*.5
  for e,rise,fall in [(acc,15.,21.),(br,19.,19.)]:
   last=e[:,:-1];nxt=e[:,1:]
   add(nxt-(last+(1.-last)*(1.-ca.exp(-di*rise*args.minsteps))),-np.inf,0.)
   add(last*ca.exp(-di*fall*args.minsteps)-nxt,-np.inf,0.)
 if args.delay>0.:
  dti=(dt[:,:-1]+dt[:,1:])*.5
  # Continuous steering actuator limits, with margin for 120 Hz sample-and-hold.
  add(dif(z)/dti,-1./args.delay,1./args.delay)
 if args.width>5.25:
  inc=psi+drift
  hlat=slide*sm(.39,v*.013,1e-6)
  # Approximate slip with filtered yaw, with explicit numerical clearance checks at replay.
  slip=0.
  nh=ca.sqrt(ca.sin(inc+slip)**2+.00002)
  clear=ca.sqrt(x*x+.0001)
  add(clear+1.45*nh,-np.inf,args.reservex)
  add(clear+2.238*nh-.41*nh*nh,-np.inf,args.xclear)
  add(clear+.67*nh,-np.inf,5.749-args.margin0)
  add(inc,-args.maxangle,args.maxangle)
 if args.flying and args.endurance:
  add(opt[0:4,0]-opt[0:4,-1])
  add(bat[0]-bat[-1],-np.inf,0.)
 if args.flying and not args.endurance:
  add(psi[0],-.03,.03);add(yaw[0],-.10,.10)
 cost=ca.sum2(dt)
 loss=cost+args.handpen*ca.sum2(hand*(1.-hand)) + args.slew*ca.sumsqr(dif(hand))+args.smooth*(ca.sumsqr(dif(z))+.25*ca.sumsqr(dif(acc))+.25*ca.sumsqr(dif(br))+.2*ca.sumsqr(dif(boost)))+.0000007*ca.sumsqr(z)
 if args.warm:loss=args.wf*loss-v[-1]
 cons=ca.vertcat(*equations)
 nlp={'x':ca.vec(opt),'f':loss,'g':cons}
 opts={'ipopt.print_level':args.verbose,'print_time':False,'ipopt.max_iter':args.maxiter,'ipopt.tol':1e-7,'ipopt.acceptable_tol':2.e-6,'ipopt.mu_strategy':'adaptive','ipopt.bound_relax_factor':1.e-9,'ipopt.bound_push':args.calmu,'ipopt.bound_frac':.00025,'ipopt.max_cpu_time':600.,'ipopt.sb':'yes','ipopt.nlp_scaling_method':'none','ipopt.linear_solver':'mumps'}
 run=ca.nlpsol('dist_'+str(N),'ipopt',nlp,opts)
 print('solving',args.tag,'nodes',N,'init',time.monotonic()-st,flush=True)
 res=run(x0=initial.ravel(),lbx=lo.ravel(),ubx=hi.ravel(),lbg=np.hstack(bounds1),ubg=np.hstack(bounds2))
 zsol=res['x'].full().ravel().reshape(N+1,12)
 ev=ca.Function('val',[opt],[v,dt,command,accel,mean])
 vs,times,cmd,ax,avgyaw=[a.full().ravel() for a in ev(zsol.T)]
 t=np.r_[0.,times.cumsum()]
 print(args.tag,run.stats()['return_status'],'iter',run.stats()['iter_count'],'sec',time.monotonic()-st,'plan',t[-1],'dist',D[-1]-D[0],'min x',min(zsol[:,0]*5),'max x',max(zsol[:,0]*5),'top kph',max(vs)*3.6,'KERS',np.dot(times,zsol[:-1,8]),'br',np.dot(times,zsol[:-1,7]),'throttle',np.dot(times,zsol[:-1,6]),flush=True)
 np.savez(work/(args.tag+'.npz'),s=D,t=t,z=zsol,hand=zsol[:-1,10],v=vs,cmd=cmd,k=k,ax=ax,cost=t[-1],status=run.stats()['return_status'])
 if args.verbose>=3:
  for i in range(0,N+1,max(1,int(140/args.size))):
   print(' %6.1fm %6.2fs  v%5.1f  x%5.2f  h%6.3f  y%6.3f  E%.3f  cmd%6.3f  a%.2f  b%.2f  k%.2f'%(D[i],t[i],vs[i],zsol[i,0]*5,zsol[i,1]*.1,zsol[i,3]*.4,*zsol[i,4:9]),flush=True)
 return t[-1]
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k,vv in vars(Setup()).items():
  p.add_argument('--'+k,default=vv,type=(lambda s:s.lower() not in ['no','false','0']) if type(vv)==bool else type(vv))
 args=p.parse_args()
 solve(Setup(**vars(args)))

