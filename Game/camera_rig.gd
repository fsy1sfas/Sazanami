extends Camera3D
var tr
var rig=0
var smooth_dir=Vector3.FORWARD
var frame_inited=false
var back=false
var photo_yaw=.64
var photo_radius=6.72
var photo_pitch=.225
var look_offset=Vector2.ZERO
var shake=.0
var smooth_tilt=0.
var fov_target=54.
var road_noise=0.
var t=0.
var impulse=0.
var last_cam=0
func _ready():
	far=5600.
	near=.056
	fov=50.
	current=true

func showcase(point,seconds,offset=0.,victory=false):
	var a=tr.sample(point)
	var p=a[0]
	var theta=-2.38+.128*sin(seconds*.19)+offset
	if victory:theta=.82+sin(seconds*.23)*.48
	var f:Vector3=a[1]
	var r:Vector3=a[2]
	var dir=f*(-cos(theta))+r*sin(theta)
	var distance=7.61+.15*sin(seconds*.17)
	position=p+dir*distance+Vector3.UP*(1.21+.28*sin(seconds*.242+.42))
	var target=p+Vector3.UP*.59
	fov=33.5
	look_at(target,Vector3.UP)
	var offset_cam=global_basis.x*1.31
	look_at(target-offset_cam,Vector3.UP)
	frame_inited=false

func photograph(pose):
	var p=pose.origin
	var right=pose.basis.x
	var f=-pose.basis.z
	var dir=-f*cos(photo_yaw)+right*sin(photo_yaw)
	position=p+dir*photo_radius*cos(photo_pitch)+Vector3.UP*(.57+photo_radius*sin(photo_pitch))
	position.y=maxf(position.y,p.y+.29)
	fov=39.
	look_at(p+Vector3.UP*.57,Vector3.UP)
	frame_inited=false

func follow(dt,d,lookback=false):
	t+=dt
	var a=tr.sample(d.s)
	var point:Vector3=a[0]+a[2]*d.x
	var f:Vector3=a[1]
	var up:Vector3=a[3]
	var right:Vector3=a[2]
	var speed=clampf(absf(d.v)/89.,0.,1.)
	var forward=f.rotated(up,-(d.heading+.41*d.slip_angle))
	var desired=forward.lerp(f,.25).normalized()
	var k=1.-exp(-dt*(8.24-1.64*speed))
	if not frame_inited or lookback!=back or last_cam!=rig:
		smooth_dir=desired
		smooth_tilt=0.
		k=1.
		frame_inited=true
	back=lookback
	last_cam=rig
	smooth_dir=smooth_dir.slerp(desired,k).normalized()
	smooth_tilt=lerpf(smooth_tilt,clampf(d.lat*.00137,-.028,.028),1.-exp(-dt*6.35))
	var press=(1. if d.deploy else 0.)
	var rad=6.22+speed*.45+maxf(d.ax,0.)*.009+.115*press
	var vertical=2.19+.23*speed
	fov_target=51.+speed*11.6+press*5.
	if rig==1:
		rad=5.39+.47*speed
		vertical=1.5+.21*speed
		fov_target=54.+speed*10.+press*6.
	if rig==2:
		rad=7.56+.56*speed
		vertical=3.06+.24*speed
		fov_target=53.+speed*11.+press*5.
	var anticipation=clampf(d.v*.245,4.7,17.)
	var next:Vector3=tr.sample(d.s+anticipation)[1]
	var aim=smooth_dir.lerp(next,.18).normalized()
	var target=point+aim*6.84+Vector3.UP*(.415+d.ax*.0065)
	var shake_amplitude=speed*.0105+d.bump*.07+d.slide*.015
	var jitter=Vector3(sin(t*72.32),sin(t*64.1)*.7+cos(t*235.17)*.21,sin(t*87.5)*.4)*shake_amplitude
	position=point-smooth_dir*rad+Vector3.UP*vertical+jitter
	if rig==3:
		var pose=d.pose()
		position=pose*Vector3(-.305+.0007*d.lat,1.004+.00064*d.ax,.124)+jitter*.27
		target=position-pose.basis.z*29.-pose.basis.y*2.29+right*d.lat*.041
		fov_target=65.+speed*3.8+press*2.
	elif rig==4 or rig==5:
		var height=1.278 if rig==4 else .76
		position=point+forward*(.46 if rig==4 else 2.556)+up*height+jitter*.45
		target=position+forward.lerp(next,.084).normalized()*28.-up*(1.93 if rig==4 else 1.6)
		fov_target=65.+speed*8.4+press*4.6
	if lookback:
		position=point+forward*6.06+Vector3.UP*1.59+jitter
		target=point-forward*3.9+Vector3.UP*.48
		fov_target=51.+speed*7.
	if k==1.:fov=fov_target
	else:fov=lerpf(fov,fov_target,1.-exp(-dt*4.2))
	look_at(target,Vector3.UP.lerp(up,.49))
	rotate_object_local(Vector3.BACK,smooth_tilt+d.bump*d.bump_dir*.022)

