extends RefCounted
# Frenet-frame planar dynamics. +x is to the road's right. The bank and vertical
# profile are sampled separately. All internal units are metres, seconds, radians.
var tr
var kind=0
var drs=false
# Separate game balance for the road car. Both models use the same track and clock.
const P1_GEARS=[0.,28.6,41.08,53.85,67.7,80.36,93.9,107.7]
var s=0.
var x=-2.18
var v=0.
var heading=0.
var yaw=0.
var steer=0.
var wheel=0.
var lat=0.
var ax=0.
var rpm=1430.
var gear=1
var throttle=0.
var brake=0.
var slide=0.
var slip_angle=0.
var slip=0.
var kers=1.0
var deploy=false
var shift_time=0.
var shifting=false
var hit=.0
var collision_time=0.
var bump=0.
var bump_dir=0.
var recovering=.0
var assist=true
var grind=false
var top_speed=0.
var wall_count=0
var reverse_wait=.0
const RED=[0.,30.6,43.6,55.3,67.95,80.6,92.4,105.2]

func _init(track):
	tr=track

func reset(pos=0.,side=-2.18):
	drs=false
	s=pos
	x=side
	v=0.
	heading=0.
	yaw=0.
	steer=0.
	wheel=0.
	lat=0.
	ax=0.
	rpm=1430.
	gear=1
	throttle=0.
	brake=0.
	slide=0.
	slip_angle=0.
	slip=0.
	kers=1.
	deploy=false
	shift_time=0.
	shifting=false
	hit=0.
	bump=0.
	bump_dir=0.
	recovering=0.
	top_speed=0.
	wall_count=0
	collision_time=0.
	reverse_wait=.0

func relocate():
	drs=false
	x=0.
	v=maxf(0.,minf(17.,v*.61))
	heading=0.
	yaw=0.
	steer=0.
	slip_angle=0.
	lat=0.
	wheel=0.
	slide=0.
	slip=0.
	gear=1
	recovering=1.65
	bump=0.
	bump_dir=0.
	reverse_wait=0.

func rev(dt,t):
	rpm=lerpf(rpm,1450.+t*(5040.+125.*sin(Time.get_ticks_msec()*.032)),1.-exp(-dt*8.))
	throttle=t*.55

func bump_side(force,sign0):
	hit=maxf(hit,force)
	bump=clampf(force*.073,0.,1.)
	bump_dir=sign0
	collision_time=.25

func step(dt:float,gas:float,stop:float,turn:float,hand:bool,boost:bool):
	hit=0.
	grind=false
	shifting=false
	recovering=maxf(0.,recovering-dt)
	collision_time=maxf(0.,collision_time-dt)
	bump=move_toward(bump,0.,dt*2.62)
	shift_time=maxf(0.,shift_time-dt)
	throttle=lerpf(throttle,gas,1.-exp(-dt*(15. if gas>throttle else 21.)))
	brake=lerpf(brake,stop,1.-exp(-dt*19.))
	var speed=absf(v)
	var curve=tr.curve(s)
	var grade=tr.sample(s)[1].y
	var km=speed*3.6
	var prev=v
	if speed<.47 and stop>.55 and gas<.05:reverse_wait+=dt
	elif stop<.3 or gas>.1:reverse_wait=.0
	var reverse=(reverse_wait>.28 or v<-.13) and stop>.25 and gas<.1
	var p1=kind==1
	var ratios=P1_GEARS if p1 else RED
	var traction=(10.85+.00095*v*v) if p1 else (11.3+.0011*v*v)
	var aero=.00056*v*v
	var rolling=.34+.007*speed
	var power=437. if p1 else 478.
	deploy=boost and throttle>.34 and kers>.004 and v>4. and not hand and brake<.12
	if deploy:
		kers=maxf(0.,kers-dt*.099)
		power=558. if p1 else 601.
	else:
		kers=minf(1.,kers+dt*(.005+.117*brake+.010*(1.-throttle))*minf(speed*.06,1.))
	drs=p1 and speed>42. and throttle>.82 and absf(turn)<.19 and absf(curve)<.0029 and brake<.035 and not hand
	if p1:aero=(.000466 if drs else (.00063 if brake>.12 and speed>25. else .000527))*v*v
	var target_ax=0.
	if reverse:
		gear=-1
		target_ax=-5.2*brake+speed*.37
	elif v<-.06:
		target_ax=(10.2*throttle+1.25)
	else:
		if gear<1:gear=1
		var load_k=clampf(speed/ratios[gear],0.,1.)
		if shift_time<=0.:
			if gear<7 and load_k>.985:
				gear+=1
				shift_time=.093
				shifting=true
			elif gear>1 and speed<ratios[gear-1]*.765:
				gear-=1
				shift_time=.079
				shifting=true
		var engine=minf(traction+(1.24 if deploy else 0.),power/maxf(13.,speed))
		target_ax=engine*throttle*(.35 if shift_time>.024 else 1.)-(15.7+.00056*v*v)*brake
		if speed>.14:target_ax-=aero+rolling+(1.-throttle)*1.05+grade*9.81
	if hand:
		target_ax-=(6.55 if v>0. else -4.0)
	if absf(x)>5.55:target_ax-=signf(v)*(1.+.03*speed)
	target_ax-=signf(v)*slide*speed*.14
	v=clampf(v+target_ax*dt,-12.,101.)
	if not reverse and prev>=0. and v<0.:v=0.
	if not reverse and prev<0. and v>0.:v=0.
	if speed<.35 and gas==0. and not reverse:v=move_toward(v,0.,5.*dt)
	ax=lerpf(ax,(v-prev)/dt,1.-exp(-dt*9.))
	top_speed=maxf(top_speed,v)
	if gear<1:rpm=lerpf(rpm,1550.+speed*353.,1.-exp(-dt*12.))
	else:
		var new_rpm=maxf(1410.+throttle*clampf(1.-speed/17.,0.,1.)*3430.,v/ratios[gear]*(8390. if p1 else 9320.))
		if shift_time>.015:new_rpm*=.934
		rpm=lerpf(rpm,clampf(new_rpm,1280.,8500. if p1 else 9500.),1.-exp(-dt*17.))
	# Tyre circle and steer rack. Velocity heads into the bend before the body
	# catches up. Releasing the handbrake lets rear grip bleed the slip away.
	var response=9.7 if absf(turn)>.08 else 13.2
	if p1:response*=1.08
	if signf(turn)*signf(steer)<0.:response=15.7
	steer=lerpf(steer,turn,1.-exp(-dt*response))
	var grip=(12.94+(.00121 if drs else .00140)*speed*speed) if p1 else (13.15+.00146*speed*speed)
	grip*=1.-.235*brake-.17*float(absf(x)>5.72)
	var cap=clampf(grip/maxf(speed,4.),0.,1.07)
	var steer_gain=minf(.86+speed*.0047,speed*.119)
	var angular=minf(cap*1.11,steer_gain)
	var lateral_grip=clampf((speed-3.)/15.,0.,1.)
	var hz=clampf(speed/31.,0.,1.)
	var look=tr.curve(s+clampf(speed*.22,1.5,15.))
	var aim=(.33*curve+.67*look)*v
	var ease=1.-smoothstep(.05,.82,absf(steer))
	var correction=0.
	if assist and v>2.:
		var center_pull=clampf(-x*.009,-.043,.043)*(.4+.6*hz)
		correction=aim*(.23+.37*ease)+(-heading*2.94+center_pull)*(.27+.73*ease)*lateral_grip
	else:
		correction=-heading*.62*ease*lateral_grip
	var direct=steer*angular*(1. if v>0 else -1.)
	var desired=direct+correction
	if hand and speed>8.:
		slide=move_toward(slide,1.,dt*3.3)
	else:slide=move_toward(slide,0.,dt*2.25)
	var command=clampf(desired,-cap,cap)
	yaw=lerpf(yaw,command,1.-exp(-dt*lerpf(12.,5.,slide)))
	var ds=v*cos(heading)/maxf(.61,1.-curve*x)
	var dx=v*sin(heading)
	if speed>.07:
		heading+=dt*(yaw-curve*ds)
		heading=clampf(heading,-.93,.93)
	else:
		heading=move_toward(heading,0.,dt*.52)
	var drift_target=steer*slide*clampf(speed*.013,.0,.39)+yaw*speed*.0026
	slip_angle=lerpf(slip_angle,drift_target,1.-exp(-dt*6.6))
	s+=ds*dt
	x+=dx*dt
	wheel=lerpf(wheel,clampf(atan2(command*(2.67 if p1 else 2.65),maxf(speed,2.1))*(1. if v>=0. else -1.)-slip_angle*.71,-.52,.52),1.-exp(-dt*13.))
	lat=lerpf(lat,yaw*v,1.-exp(-dt*7.))
	var stress=absf(desired)/maxf(.04,cap)
	var amount=clampf((stress-.85)*2.45+.19*brake,0.,1.)
	slip=lerpf(slip,maxf(amount,slide*.95)*lateral_grip,1.-exp(-dt*9.))
	var boundary=5.91-minf(.93,absf(sin(heading+slip_angle))*1.45)
	if absf(x)>boundary:
		var side=signf(x)
		var normal_speed=maxf(0.,dx*side)
		if normal_speed>.6 and collision_time<=0.:
			wall_count+=1
			bump_side(normal_speed,side)
		grind=speed>3.
		x=side*(boundary-.018)
		if dx*side>0.:
			v*=clampf(.815-normal_speed*.018,.42,.84)
			if absf(v)>28.0:v=signf(v)*minf(absf(v),tr.limit(s+4.,false)*.875)
			heading=-side*clampf(normal_speed*.003,.027,.153)*signf(v)
			yaw=-side*.079
			slip_angle*=.25
		v=move_toward(v,0.,12.35*dt)

func pose():
	return tr.place(s,x,0.,heading+slip_angle)

