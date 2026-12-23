extends RefCounted
var s=0.
var x=0.
var v=0.
var tr
var model
var lane=0.
var rank_index=0
var aggression=.9
var done=false
var finish_time=0.
var decel=false
var reaction=0.
var target=0.
var pass_to=0
var pass_time=0.
var sway=0.
var heading=0.
var name=""

func config(t,mesh,i):
	tr=t
	model=mesh
	rank_index=i
	name=["RIVA","KITA","SENNA"][i]
	reset()

func reset():
	s=[6.95,14.1,21.35][rank_index]
	x=[2.12,-2.12,2.12][rank_index]
	lane=[2.45,-2.21,.87][rank_index]
	v=0.
	aggression=[.898,.956,1.018][rank_index]
	done=false
	finish_time=0.
	decel=false
	reaction=[.36,.28,.38][rank_index]
	target=x
	pass_to=0
	pass_time=0.
	sway=0.
	heading=0.
	model.transform=tr.place(s,x)

func run(dt,driver,rivals,race_time,level):
	if race_time<reaction:return
	var a=[.90,1.06,1.14][level]
	var ideal=tr.limit(s+3.,false)*aggression*a
	var optimal=tr.limit(s+17.,false)*aggression*a
	var vmax=clampf(ideal,19.,86.)
	if done:vmax=24.
	var home=lane*.72+sin(s*.009+rank_index*2.4)*1.12+clampf(tr.curve(s+6.)*219.,-2.16,2.16)
	var close=999.
	var ox=0.
	var ov=0.
	for o in rivals:
		if o==self:continue
		var gap=o.s-s
		if gap>.01 and gap<close and absf(o.x-x)<2.65:
			close=gap
			ox=o.x
			ov=o.v
	var front=driver.s-s
	if front>-.1 and front<close and absf(driver.x-x)<2.83 and driver.recovering<=0.:
		close=front
		ox=driver.x
		ov=driver.v
	if close<maxf(9.,v*.59) and ov<v+1.:
		if pass_time<=0:
			pass_to=1 if ox<0. else -1
			if x>ox+.51:pass_to=1
			if x<ox-.51:pass_to=-1
		pass_time=1.15
		home=clampf(ox+pass_to*3.08,-4.85,4.85)
		if close<9.6 and absf(ox-x)<2.14:vmax=minf(vmax,maxf(0.,ov+(close-6.)*1.68))
	elif pass_time>0:
		pass_time-=dt
		home=target
	var change=clampf(home,-4.45,4.45)
	target=lerpf(target,change,1.-exp(-dt*2.8))
	for o in rivals:
		if o==self:continue
		if absf(o.s-s)<5.32 and absf(o.x-x)<2.41:
			var side=1 if x>o.x else -1
			target=clampf(o.x+side*2.56,-4.95,4.95)
	var prev_x=x
	var lat_rate=clampf((target-x)*2.05,-3.28,3.28)
	x+=lat_rate*dt*smoothstep(1.2,13.,v)
	var acc=minf(10.47*aggression*a,431.*aggression*a/maxf(v,17.))-.00065*v*v
	if v>vmax:
		decel=v>vmax+1.1 or optimal<v-3.
		v=move_toward(v,vmax,dt*(12.25 if decel else 5.65))
	else:
		decel=false
		v=move_toward(v,vmax,dt*maxf(acc,0.))
	s+=v*dt
	heading=lerpf(heading,atan2(x-prev_x,maxf(.001,v*dt)),1.-exp(-dt*8.))
	if s>=tr.length+26. and not done:
		done=true
		finish_time=race_time

func collide(d,dt):
	if d.recovering>0. or done:return
	var dz=d.s-s
	var dx=d.x-x
	if absf(dz)>4.65 or absf(dx)>2.00:return
	if absf(dz)>3.37 and absf(dx)<1.66:
		var rel=d.v-v
		if dz*rel<0.:
			if d.collision_time<=0.:d.bump_side(absf(rel)*.57,signf(dx))
			var mid=lerpf(v,d.v,.52)
			if dz<0.:
				v=mid+1.26
				d.v=maxf(0.,mid-1.5)
				d.s=s-4.67
			else:
				v=maxf(0.,mid-1.26)
				d.v=mid+1.5
				s=d.s-4.67
	else:
		var side=-1. if dx<0. else 1.
		var depth=2.012-absf(dx)
		if d.collision_time<=0. and (depth>.014 or absf(d.heading)>.023):d.bump_side(1.93+absf(d.heading*d.v),-side)
		d.x=clampf(d.x+side*depth*.56,-5.87,5.87)
		x=clampf(x-side*depth*.57,-5.60,5.60)
		target=clampf(x-side*.76,-5.12,5.12)
		d.heading=lerpf(d.heading,side*.034,1.-exp(-dt*24.))
		d.v*=1.-.21*dt

func show_at(dt,distance):
	model.visible=absf(s-distance)<362.
	if not model.visible:return
	model.transform=tr.place(s,x,0.,heading)
	var c=tr.curve(s)
	model.drive(dt,v,c*2.65,decel,c*v*v*.00145,0.)

