extends Node3D

const Stage=preload("res://world.gd")
const Loop=preload("res://track.gd")
const Driver=preload("res://dynamics.gd")
const Vehicle=preload("res://vehicle.gd")
const Rival=preload("res://opponent.gd")
const Rig=preload("res://camera_rig.gd")
const Atmosphere=preload("res://atmosphere.gd")
const Mix=preload("res://audio.gd")
const Dash=preload("res://hud.gd")
enum {HOME, LIGHTS, RUN, PAUSED, FINISH, PHOTO}
const MODES=["环湖竞速","个人计时","自由驾驶"]
const LEVELS=["轻松","标准","挑战"]
const CAM_NAMES=["追车","近距追车","高位追车","驾驶舱","车顶","前保险杠"]
const PAINTS=["e00815","f2b215","f1efe6","224499","151923"]
const P1_PAINTS=["ff7808","ffd02a","1eae9f","f0f1ed","464958"]
const MODELS=["FXX K","P1"]
const MAKES=["FERRARI","McLAREN"]
const FINISH_S=26.
var car_id=0
var forced_car=-1

func paints():return P1_PAINTS if car_id==1 else PAINTS
func paint_key():return "paint_p1" if car_id==1 else "paint"
func ghost_path():return dir+("best_p1.ghost" if car_id==1 else "best.ghost")

var world
var tr
var d
var hero
var cabin
var camera
var ambience
var audio
var dash
var rivals=[]
var state=HOME
var prior=HOME
var photo_prior=HOME
var mode=0
var diff=1
var palette=0
var stage_clock=0.
var total_clock=0.
var race_clock=0.
var countdown=0.
var best=0.
var last_best=0.
var new_best=false
var lap=1
var lap_origin=0.
var rank=4
var final_rank=0
var sector=0
var sector_times=[]
var total_lap=0.
var sectors=[.245,.526,.775,1.]
var announcement=""
var ann_timer=0.
var quiet=false
var telemetry=false
var auto_show=false
var active=true
var start_pad=0.
var manual_cam=.0
var dragging=false
var pointer_moved=false
var drag0=Vector2.ZERO
var menu_yaw=0.
var speed_label=0.
var config=ConfigFile.new()
var dir="user://"
var is_test=false
var auto_test=false
var screenshot_wait=false
var scrapes=0.
var time_since=.0
var controller=-1
var best_path=PackedVector3Array()
var drive_path=PackedVector3Array()
var path_rate=.0833333
var ghost_index=0
var ghost_visible=true
var ghost_pos=Vector3.ZERO
var ghost_car
var delta_time=0.
var ghost_gap=0.
var toast=""
var toast_timer=0.
var sim_override=[]
var end_s=0.
var assist=true
var quality=2
var current_season=0
var hud_on=true
var peak=0.
var last_pose=Transform3D.IDENTITY
var toast_color=Color.WHITE
var mute=false
var smoke=[]
var shot_count=0
var drag_duration=0.
var desktop_fps=0
var view_distance=0.
var show_help=false
var manual_pause=false
var warmed=false
var boot_rect
var initial_s=137.0
var lens
var blur_enabled=true
const CONDITIONS=["晴日","薄暮","雨后"]

func _exit_tree():
	if audio:
		for a in audio.voices.values():a.stop()
		while AudioServer.get_bus_effect_count(0)>0:AudioServer.remove_bus_effect(0,0)

func _ready():
	if DisplayServer.get_name()!="headless":DisplayServer.window_set_title("涟湖   /   SAZANAMI")
	for a in OS.get_cmdline_user_args():
		if a=="--road-test":is_test=true
		if a=="--muted":mute=true
	if is_test:
		dir="user://TrackLab/"
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	config.load(dir+"profile.cfg")
	diff=clampi(config.get_value("play","diff",1),0,2)
	car_id=clampi(config.get_value("play","car",0),0,1)
	if OS.get_cmdline_user_args().has("--p1") and not Engine.has_meta("p1_boot"):
		car_id=1
		Engine.set_meta("p1_boot",true)
	if forced_car>=0:car_id=forced_car
	palette=clampi(config.get_value("play",paint_key(),0),0,paints().size()-1)
	quality=clampi(config.get_value("play","quality",2),0,2)
	assist=config.get_value("play","assist",true)
	if is_test:
		quality=2
		diff=1
		palette=0
		assist=true
	var gamepads=Input.get_connected_joypads()
	if not gamepads.is_empty():controller=gamepads[0]
	Input.joy_connection_changed.connect(joy_changed)
	tr=Loop.new()
	end_s=tr.length+FINISH_S
	d=Driver.new(tr)
	d.kind=car_id
	d.assist=assist
	camera=Rig.new()
	camera.tr=tr
	add_child(camera)
	camera.rig=clampi(config.get_value("play","rig",0),0,5)
	if is_test:camera.rig=0
	ambience=Atmosphere.new()
	add_child(ambience)
	ambience.setup(camera)
	world=Stage.new()
	add_child(world)
	world.generate(tr)
	ambience.set_quality(quality)
	world.adjust(quality)
	current_season=clampi(config.get_value("play","light",0),0,2) if not is_test else 0
	blur_enabled=config.get_value("play","blur",true)
	if current_season!=0:ambience.set_sky(current_season,world.material("Asphalt"))
	build_car()
	for i in 3:
		var car=Vehicle.new()
		add_child(car)
		car.build(Color(["e0e5eb","1f62b1","ffac09"][i]),false)
		var other=Rival.new()
		other.config(tr,car,i)
		rivals.append(other)
		car.visible=false
	audio=Mix.new()
	audio.kind=car_id
	add_child(audio)
	audio.music=config.get_value("play","music",true)
	if mute:audio.master=0.
	var post=CanvasLayer.new()
	add_child(post)
	post.layer=1
	var glass=ColorRect.new()
	glass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	glass.mouse_filter=Control.MOUSE_FILTER_IGNORE
	post.add_child(glass)
	lens=ShaderMaterial.new()
	lens.shader=load("res://lens.gdshader")
	glass.material=lens
	dash=Dash.new()
	dash.game=self
	var screen=CanvasLayer.new()
	add_child(screen)
	screen.layer=3
	screen.add_child(dash)
	setup_smoke()
	go_home()
	print("SAZANAMI | ready | ",Engine.get_version_info().string," | ",Time.get_ticks_msec()," ms | ",tr.length," metres")
	if not is_test and not OS.has_feature("editor") and not OS.get_cmdline_args().has("--windowed"):
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

func joy_changed(id,yes):
	if yes:controller=id
	elif controller==id:controller=-1

func setup_smoke():
	for k in [-1,1]:
		var p=GPUParticles3D.new()
		p.amount=72
		p.lifetime=.76
		p.local_coords=false
		p.visibility_aabb=AABB(Vector3(-16,-2,-20),Vector3(32,12,74))
		var pm=ParticleProcessMaterial.new()
		pm.direction=Vector3(.03,.32,1.)
		pm.spread=39.
		pm.gravity=Vector3(0,1.4,0)
		pm.initial_velocity_min=1.5
		pm.initial_velocity_max=3.5
		pm.scale_min=.31
		pm.scale_max=.71
		var cr=GradientTexture1D.new()
		var grad=Gradient.new()
		grad.set_color(0,Color(.72,.75,.77,.35))
		grad.set_color(1,Color(.77,.79,.84,0.))
		cr.gradient=grad
		pm.color_ramp=cr
		p.process_material=pm
		var m=QuadMesh.new()
		m.size=Vector2(1.72,1.72)
		var sh=ShaderMaterial.new()
		sh.shader=load("res://smoke.gdshader")
		m.material=sh
		p.draw_pass_1=m
		p.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		hero.add_child(p)
		p.position=Vector3(k*.849,.123,1.43)
		p.emitting=false
		smoke.append(p)

func build_car():
	hero=Vehicle.new()
	add_child(hero)
	hero.build(Color(paints()[palette]),true,car_id)
	cabin=load("res://inside.gd").new()
	cabin.kind=car_id
	hero.add_child(cabin)
	cabin.visible=false

func select_car(index):
	if state!=HOME or forced_car>=0:return
	var next=posmod(index,2)
	if next==car_id:return
	save_options()
	smoke.clear()
	hero.visible=false
	hero.queue_free()
	if ghost_car:
		ghost_car.queue_free()
		ghost_car=null
	car_id=next
	palette=clampi(config.get_value("play",paint_key(),0),0,paints().size()-1)
	d.kind=car_id
	build_car()
	setup_smoke()
	audio.set_engine(car_id)
	save_options()
	go_home()
	audio.fx("tick",.23,1.09 if car_id else .91)
	print("GARAGE ",MODELS[car_id]," paint ",palette," records ",record_key())

func set_color(n):
	palette=posmod(n,paints().size())
	hero.repaint(Color(paints()[palette]))
	save_options()

func save_options():
	config.set_value("play",paint_key(),palette)
	config.set_value("play","car",car_id)
	config.set_value("play","light",current_season)
	config.set_value("play","blur",blur_enabled)
	config.set_value("play","quality",quality)
	config.set_value("play","rig",camera.rig)
	config.set_value("play","diff",diff)
	config.set_value("play","music",audio.music)
	config.set_value("play","assist",assist)
	config.save(dir+"profile.cfg")

func record_key():
	var base="tt" if mode==1 else ("race_"+str(diff) if mode==0 else "lap")
	return "p1_"+base if car_id==1 else base
func get_record():
	best=config.get_value("record",record_key(),0.)
	return best

func show_toast(message,sec=2.0):
	toast=message
	toast_timer=sec

func go_home():
	state=HOME
	stage_clock=0.
	show_help=false
	menu_yaw=.0
	auto_show=false
	hud_on=true
	d.reset(initial_s,0.)
	hero.transform=d.pose()
	hero.wing_preview=car_id==1
	hero.drs=false
	hero.drive(.8,0.,-.112,false,0.,0.)
	for r in rivals:r.model.visible=false
	for p in smoke:p.emitting=false
	if ghost_car:ghost_car.visible=false
	camera.showcase(initial_s,0.)
	ambience.follow(hero.position)
	get_record()
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	Engine.time_scale=1.

func set_light(index):
	current_season=index
	ambience.set_sky(current_season,world.material("Asphalt"))
	ambience.follow(hero.position)
	save_options()
	show_toast("光照  ·  "+CONDITIONS[current_season])

func open_run(which):
	if state!=HOME:return
	if which not in ["race","challenge"]:return
	save_options()
	get_tree().call_deferred("change_scene_to_file","res://"+which+".tscn")

func cycle_mode(difference):
	mode=posmod(mode+difference,3)
	get_record()
	audio.fx("tick",.145,1.33)

func begin():
	hero.wing_preview=false
	hero.drs=false
	hero.animate_wing(1.,0.,false)
	state=LIGHTS if mode!=2 else RUN
	stage_clock=0.
	show_help=false
	hud_on=true
	ann_timer=0.
	toast_timer=0.
	race_clock=0.
	countdown=3.0 if mode!=2 else 0.
	d.reset(0.,-2.18 if mode==0 else 0.)
	d.assist=assist
	hero.transform=d.pose()
	lap=1
	lap_origin=0.
	sector=0
	sector_times.clear()
	new_best=false
	final_rank=0
	rank=4 if mode==0 else 1
	drive_path=PackedVector3Array()
	ghost_index=0
	best_path=PackedVector3Array()
	delta_time=0.
	if mode==1 and ghost_visible:load_ghost()
	if ghost_car:ghost_car.visible=false
	for o in rivals:
		o.reset()
		o.model.visible=mode==0
	for p in smoke:p.emitting=false
	ambience.follow(hero.position)
	camera.frame_inited=false
	camera.follow(.01,d)
	scrapes=0.
	if mode!=2:audio.fx("tick",.58)
	if mode==2:show_toast("自由驾驶   ·   环湖无限圈",2.5)
	Input.mouse_mode=Input.MOUSE_MODE_HIDDEN
	get_record()
	print("START ",mode,"  target ",end_s,"  record ",best)

func load_ghost():
	var file=ghost_path()
	if not FileAccess.file_exists(file):return
	var f=FileAccess.open(file,FileAccess.READ)
	if f.get_32()!=0x535a3130:return
	var n=f.get_32()
	if n<12 or n>24000 or f.get_length()!=8+12*n:return
	var b=f.get_buffer(12*n).to_float32_array()
	for i in n:
		best_path.append(Vector3(b[3*i],b[3*i+1],b[3*i+2]))
	f.close()
	if not ghost_car:
		ghost_car=Vehicle.new()
		add_child(ghost_car)
		ghost_car.build(Color("50d7dd"),false,car_id)
		for node in ghost_car.model.get_children():
			if not node is MeshInstance3D:continue
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.transparency=.52
		ghost_car.shadow.visible=false

func save_ghost():
	if drive_path.size()<12 or drive_path.size()>24000:return
	var f=FileAccess.open(ghost_path(),FileAccess.WRITE)
	if not f:return
	f.store_32(0x535a3130)
	f.store_32(drive_path.size())
	for p in drive_path:
		f.store_float(p.x)
		f.store_float(p.y)
		f.store_float(p.z)
	f.close()

func ghost_update(dt):
	if mode!=1:return
	if drive_path.size()*path_rate<=race_clock and drive_path.size()<24000:
		drive_path.append(Vector3(d.s,d.x,d.heading+d.slip_angle))
	if not ghost_car or best_path.is_empty():return
	var t=race_clock/path_rate
	var i=floori(t)
	if i>=best_path.size()-1:
		ghost_car.visible=false
		return
	ghost_pos=best_path[i].lerp(best_path[i+1],t-i)
	var dist=absf(d.s-ghost_pos.x)
	ghost_car.visible=dist<175. and (dist>4. or absf(d.x-ghost_pos.y)>1.9)
	if ghost_car.visible:
		ghost_car.transform=tr.place(ghost_pos.x,ghost_pos.y,0.,ghost_pos.z)
		ghost_car.drive(dt,(best_path[i+1].x-best_path[i].x)/path_rate,.0,false,.0,.0)
	while ghost_index+1<best_path.size() and best_path[ghost_index+1].x<=d.s:ghost_index+=1
	delta_time=race_clock-ghost_index*path_rate

func finish():
	var duration=race_clock-lap_origin
	last_best=get_record()
	new_best=last_best<=0. or duration<last_best
	if new_best:
		config.set_value("record",record_key(),duration)
		config.save(dir+"profile.cfg")
		best=duration
		if mode==1:save_ghost()
	audio.fx("go",.43,1.34)
	total_lap=duration
	if mode==2:
		lap+=1
		lap_origin=race_clock
		sector=0
		sector_times.clear()
		announcement=("最快单圈  " if new_best else "完成单圈  ")+dash.clock_text(duration)
		ann_timer=3.15
		return
	state=FINISH
	stage_clock=0.
	final_rank=rank
	for p in smoke:p.emitting=false
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	print("FINISH ",rank,"  time ",race_clock,"  top ",d.top_speed*3.6,"  strikes ",d.wall_count)

func pause_game():
	if state in [RUN,LIGHTS]:
		prior=state
		state=PAUSED
		show_help=false
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	elif state==PAUSED:
		if show_help:show_help=false;return
		state=prior
		camera.frame_inited=false
		Input.mouse_mode=Input.MOUSE_MODE_HIDDEN

func photo():
	if state==PHOTO:
		state=photo_prior
		camera.frame_inited=false
		if state in [RUN,LIGHTS]:Input.mouse_mode=Input.MOUSE_MODE_HIDDEN
		return
	if not state in [HOME,RUN,PAUSED,LIGHTS,FINISH]:return
	photo_prior=state
	state=PHOTO
	camera.photo_radius=6.8
	camera.photo_pitch=.235
	camera.photo_yaw=.76
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func screen_grab():
	if screenshot_wait:return
	screenshot_wait=true
	var dest=ProjectSettings.globalize_path(dir+"Photos")
	DirAccess.make_dir_recursive_absolute(dest)
	var stamp=Time.get_datetime_string_from_system().replace(":","-")
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var res=get_viewport().get_texture().get_image().save_png(dest+"/"+stamp+".png")
	screenshot_wait=false
	if res==OK:show_toast("照片已保存   ·   F4 打开相册",2.6)

func _notification(what):
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and not is_test and warmed and state in [RUN,LIGHTS]:
		pause_game()

func _input(e):
	if not warmed:return
	if e is InputEventMouseButton:
		if e.button_index==MOUSE_BUTTON_LEFT:
			if e.pressed:
				dragging=true
				pointer_moved=false
				drag0=e.position
			else:
				dragging=false
				if not pointer_moved:dash.click(e.position)
		if state==PHOTO and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_DOWN,MOUSE_BUTTON_WHEEL_UP]:
			camera.photo_radius=clampf(camera.photo_radius+(.5 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -.5),3.1,11.8)
		return
	if e is InputEventMouseMotion:
		if dragging:
			if drag0.distance_to(e.position)>5:pointer_moved=true
			if state==HOME:menu_yaw+=e.relative.x*.006
			if state==PHOTO:
				camera.photo_yaw+=e.relative.x*.007
				camera.photo_pitch=clampf(camera.photo_pitch+e.relative.y*.004,-.069,1.35)
		return
	var key=0
	if e is InputEventKey and e.pressed and not e.echo:key=e.keycode
	if e is InputEventJoypadButton and e.pressed:
		key={JOY_BUTTON_A:KEY_ENTER,JOY_BUTTON_B:KEY_ESCAPE,JOY_BUTTON_X:KEY_C,JOY_BUTTON_Y:KEY_R,JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_RIGHT_SHOULDER:KEY_V,JOY_BUTTON_DPAD_LEFT:KEY_LEFT,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT,JOY_BUTTON_DPAD_UP:KEY_UP,JOY_BUTTON_DPAD_DOWN:KEY_DOWN,JOY_BUTTON_BACK:KEY_P}.get(e.button_index,0)
	if key==0:return
	match key:
		KEY_F11:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
			return
		KEY_F12:screen_grab();return
		KEY_F4:
			var folder=ProjectSettings.globalize_path(dir+"Photos")
			DirAccess.make_dir_recursive_absolute(folder)
			OS.shell_open(folder)
			return
		KEY_F3:telemetry=not telemetry;return
		KEY_M:
			audio.music=not audio.music
			show_toast("音乐  "+("开" if audio.music else "关"))
			save_options()
			return
		KEY_H:hud_on=not hud_on;return
		KEY_P:photo();return
		KEY_G:
			quality=(quality+1)%3
			ambience.set_quality(quality)
			world.adjust(quality)
			ambience.weather.ssr_enabled=current_season==2 and quality>0
			save_options()
			show_toast("画质  "+["流畅","均衡","高"][quality])
			return
		KEY_L:
			set_light((current_season+1)%3)
			return
		KEY_B:
			blur_enabled=not blur_enabled
			show_toast("动态模糊  "+("开" if blur_enabled else "关"))
			save_options()
			return
		KEY_F1:
			if state in [RUN,LIGHTS]:
				pause_game()
				show_help=true
			elif state in [PAUSED,HOME]:show_help=not show_help
			return
	if state==PHOTO:
		if key in [KEY_ESCAPE,KEY_ENTER]:photo()
		return
	if show_help and key in [KEY_ESCAPE,KEY_ENTER,KEY_SPACE]:show_help=false;return
	if key==KEY_C:
		camera.rig=(camera.rig+1)%CAM_NAMES.size()
		show_toast(CAM_NAMES[camera.rig])
		save_options()
		return
	if key==KEY_T:
		assist=not assist
		d.assist=assist
		save_options()
		show_toast("转向辅助  "+("开" if assist else "关"))
		return
	if state==HOME:
		match key:
			KEY_ENTER,KEY_KP_ENTER,KEY_SPACE,KEY_W:begin()
			KEY_LEFT,KEY_A:cycle_mode(-1)
			KEY_RIGHT,KEY_D:cycle_mode(1)
			KEY_F5:open_run("challenge")
			KEY_F6:open_run("race")
			KEY_V,KEY_F2:select_car(car_id+1)
			KEY_X:set_color(palette+1)
			KEY_UP,KEY_DOWN:
				if mode==0:diff=posmod(diff+(1 if key==KEY_UP else -1),3);save_options();get_record()
				elif mode==1:ghost_visible=not ghost_visible
			KEY_ESCAPE:get_tree().quit()
	elif state==PAUSED:
		match key:
			KEY_ENTER,KEY_ESCAPE,KEY_SPACE:pause_game()
			KEY_TAB:begin()
			KEY_Q,KEY_BACKSPACE:go_home()
	elif state==FINISH:
		if key in [KEY_ENTER,KEY_TAB,KEY_SPACE,KEY_R]:begin()
		elif key in [KEY_ESCAPE,KEY_BACKSPACE]:go_home()
	else:
		match key:
			KEY_ESCAPE:pause_game()
			KEY_TAB:begin()
			KEY_R:
				if state==RUN:
					d.relocate()
					camera.frame_inited=false
					show_toast("已回到路面中央",1.2)
func button(key):
	return Input.is_physical_key_pressed(key)

func controls():
	if not sim_override.is_empty():return sim_override
	var w=float(button(KEY_W) or button(KEY_UP))
	var b=float(button(KEY_S) or button(KEY_DOWN))
	var st=float(button(KEY_RIGHT) or button(KEY_D))-float(button(KEY_A) or button(KEY_LEFT))
	var brake_hand=button(KEY_SPACE)
	var power=button(KEY_SHIFT)
	if controller>=0:
		w=maxf(w,Input.get_joy_axis(controller,JOY_AXIS_TRIGGER_RIGHT))
		b=maxf(b,Input.get_joy_axis(controller,JOY_AXIS_TRIGGER_LEFT))
		var x=Input.get_joy_axis(controller,JOY_AXIS_LEFT_X)
		if absf(x)>.12:st=signf(x)*pow((absf(x)-.12)/.88,1.26)
		brake_hand=brake_hand or Input.is_joy_button_pressed(controller,JOY_BUTTON_A)
		power=power or Input.is_joy_button_pressed(controller,JOY_BUTTON_RIGHT_SHOULDER)
	return [w,b,st,brake_hand,power]

func _physics_process(dt):
	if not active:return
	if state in [PAUSED,PHOTO]:return
	stage_clock+=dt
	if state==HOME:return
	if state==FINISH:
		d.v=move_toward(d.v,0.,dt*10.)
		d.s+=d.v*dt
		d.x=lerpf(d.x,0.,dt*.66)
		d.heading=lerpf(d.heading,0.,dt*4.)
		d.slip_angle=lerpf(d.slip_angle,0.,dt*5.)
		d.rpm=lerpf(d.rpm,1540.,dt*2.7)
		d.throttle=0.
		for o in rivals:
			if mode==0:o.run(dt,d,rivals,race_clock+stage_clock,diff)
		return
	var inp=controls()
	if state==LIGHTS:
		d.rev(dt,inp[0])
		var previous=ceili(countdown)
		countdown-=dt
		if countdown<=0.:
			state=RUN
			countdown=0.
			stage_clock=0.
			audio.fx("go",.58)
		elif previous!=ceili(countdown):audio.fx("tick",.53,1.+(3.-previous)*.1)
		return
	race_clock+=dt
	d.step(dt,inp[0],inp[1],inp[2],inp[3],inp[4])
	if mode==0:
		rank=1
		for o in rivals:
			o.run(dt,d,rivals,race_clock,diff)
			o.collide(d,dt)
			if o.s>d.s:rank+=1
	if d.hit>.85:audio.fx("hit",clampf(.19+d.hit*.042,.21,.85),randf_range(.81,1.16))
	scrapes-=dt
	if d.grind and scrapes<0.:
		audio.fx("scrape",clampf(.14+d.v*.008,.18,.63),randf_range(.86,1.13))
		scrapes=.54
	if d.shifting:audio.fx("shift",.42,randf_range(.9,1.1))
	if mode==1:ghost_update(dt)
	var segment_s=d.s-(lap-1)*tr.length
	if sector<3 and segment_s>=sectors[sector]*tr.length+FINISH_S:
		sector_times.append(race_clock-lap_origin)
		sector+=1
		ann_timer=1.7
		announcement="S"+str(sector)+"   "+dash.clock_text(race_clock-lap_origin)
	if segment_s>=end_s:finish()

func _process(dt):
	if not active:return
	if total_clock>.48:warmed=true
	dt=minf(dt,.069)
	total_clock+=dt
	toast_timer=maxf(0.,toast_timer-dt)
	ann_timer=maxf(0.,ann_timer-dt)
	if state==HOME:
		camera.showcase(initial_s,stage_clock,menu_yaw)
	elif state==PHOTO:
		var xdir=float(button(KEY_RIGHT) or button(KEY_D))-float(button(KEY_LEFT) or button(KEY_A))
		var ydir=float(button(KEY_UP) or button(KEY_W))-float(button(KEY_DOWN) or button(KEY_S))
		camera.photo_yaw+=xdir*dt
		camera.photo_pitch=clampf(camera.photo_pitch+ydir*dt*.54,-.052,1.38)
		camera.photograph(hero.transform)
	elif state!=PAUSED:
		hero.transform=d.pose()
		var braking=d.brake>.1 or d.slide>.21 or state==FINISH
		hero.drs=d.drs
		hero.drive(dt,d.v,d.wheel,braking,clampf(d.lat*.00137,-.026,.026),clampf(d.ax*.00168,-.026,.019))
		if mode==0:
			for o in rivals:o.show_at(dt,d.s)
		if state!=FINISH:
			var backwards=button(KEY_Q) or (controller>=0 and Input.is_joy_button_pressed(controller,JOY_BUTTON_LEFT_SHOULDER))
			camera.follow(dt,d,backwards)
		else:
			var dist=5.2
			var pose=hero.transform
			var yaw=.65+.35*sin(stage_clock*.42)
			camera.position=pose.origin+pose.basis.z*dist*cos(yaw)+pose.basis.x*dist*sin(yaw)+Vector3.UP*1.49
			camera.fov=40.
			camera.look_at(pose.origin+Vector3.UP*.55-pose.basis.x*1.06,Vector3.UP)
		ambience.follow(hero.position)
		for p in smoke:
			p.emitting=(d.slide>.47 or d.grind) and absf(d.v)>9. and state==RUN
	var inside=camera.rig==3 and state in [RUN,LIGHTS,PAUSED] and not camera.back
	cabin.visible=inside
	hero.model.visible=not inside
	if inside:cabin.follow(dt,d)
	audio.update(dt,d.rpm,d.throttle,d.v,d.slip,state==HOME,state in [PHOTO,PAUSED],camera.rig>=3,d.deploy)
	lens.set_shader_parameter("speed",minf(1.,absf(d.v)/81.) if state==RUN and blur_enabled else 0.)
	lens.set_shader_parameter("boost",1. if state==RUN and d.deploy and blur_enabled else 0.)
	lens.set_shader_parameter("cockpit",1. if inside else 0.)
	lens.set_shader_parameter("turn",clampf(d.lat*.047,-1.,1.))
	lens.set_shader_parameter("effect",.0 if quality==0 else 1.)
	lens.set_shader_parameter("style",float(current_season))
	dash.queue_redraw()

