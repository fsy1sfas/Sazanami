extends Node
## Sazanami FXX K · offline time attack. The official game pack is read-only.
## 120 Hz input playback with a live cross-check on every physics step.
## No position, time, gear, grip, opponent or collision overrides.

const RATE=120
const WIDTH=10
const TITLE="涟湖  /  FXX K    ·    自动驾驶"
var here=""
var game
var output_dir=""
var event="race"
var validate=false
var film=false
var no_audio=false
var full=false
var started=false
var frozen=false
var finished=false
var stopped=false
var close_after=0
var time_to_launch=0
var seq=PackedFloat64Array()
var data={}
var sensor
var n=0
var frames=0
var prev_t=0.
var max_error=.0
var car_hits=0
var wall_hits=0
var graze=0
var hard_hit=0
var min_wall=1000.
var min_car=1000.
var max_speed=.0
var pass_times=[]
var times=[]
var recorded=[]
var previous_rank=4
var shell
var input_node
var replay=0
var skipped=0
var snapshot_seq=PackedFloat64Array()
var follow_zoom=0
var status_code=0
var brake_frames=0
var boost_frames=0
var next_cam=0
var show_txt=true
var intro_t=0.
var hud
var mark
var active_time=0.
var screen_motion=.0
var output_tag=""
var old_pos=Vector3.ZERO
var safety_ran=false

class Seat extends Node:
	var host
	func _input(e):
		if e is InputEventKey and e.pressed and not e.echo:
			host.key(e.keycode)
		if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
			host.click(e.position)
		if e is InputEventJoypadButton and e.pressed:
			match e.button_index:
				JOY_BUTTON_X:host.key(KEY_C)
				JOY_BUTTON_A:host.key(KEY_ENTER)
				JOY_BUTTON_B:host.key(KEY_ESCAPE)
				JOY_BUTTON_START:host.key(KEY_SPACE)

class Overlay extends Control:
	var host
	var title_font=SystemFont.new()
	var number_font=SystemFont.new()
	var zh=SystemFont.new()
	func _ready():
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mouse_filter=Control.MOUSE_FILTER_IGNORE
		title_font.font_names=PackedStringArray(["Arial","Segoe UI"])
		title_font.font_weight=900
		number_font.font_names=PackedStringArray(["Bahnschrift","Arial"])
		number_font.font_weight=600
		zh.font_names=PackedStringArray(["Microsoft YaHei UI","Microsoft YaHei","DengXian"])
		zh.font_weight=600
	func txt(x,y,s,font,px,color):
		draw_string(font,Vector2(x,y),s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)
	func _draw():
		if not host or not host.game:return
		var g=host.game
		if g.screenshot_wait or not g.hud_on:return
		var sf=minf(size.x/1920.,size.y/1080.)
		var center=(size-Vector2(1920,1080)*sf)*.5
		draw_set_transform(center,0.,Vector2.ONE*sf)
		var cyan=Color("62efcf")
		var white=Color("f5fafb")
		var fmt=Color("cbd2d7")
		var dark=Color(.015,.027,.044,.82)
		var red=Color("ff4a39")
		var flight=host.data.get("laps",1)>1
		if host.stopped:
			draw_rect(Rect2(0,425,1920,205),Color(.014,.022,.033,.91))
			txt(425,499,"自动驾驶已停止",zh,36,red)
			txt(425,552,host.mark,zh,23,white)
			txt(425,596,"Esc   返回",zh,19,fmt)
			return
		if host.finished:
			if flight:
				draw_rect(Rect2(0,0,1920,1080),Color(.012,.021,.032,.53))
				draw_rect(Rect2(160,316,620,437),dark)
				draw_rect(Rect2(160,316,7,437),cyan)
				txt(207,377,"FLYING LAP     /     飞驰圈",zh,25,cyan)
				txt(202,492,g.dash.clock_text(host.times[-1]),number_font,81,white)
				txt(210,552,"暖胎圈     "+g.dash.clock_text(host.times[0]),zh,23,fmt)
				txt(210,609,"接触对手   "+str(host.car_hits)+"        擦碰护栏   "+str(host.graze+host.wall_hits),zh,24,white)
				txt(210,696,"Enter  重跑             Esc  返回",zh,22,fmt)
			else:
				draw_rect(Rect2(81,732,492,58),dark)
				draw_rect(Rect2(81,732,5,58),cyan)
				txt(102,770,"自动驾驶    ·    撞车  "+str(host.car_hits)+"    ·    擦栏  "+str(host.graze),zh,22,cyan)
			return
		if not host.started:return
		var banner="AUTO   /   自动驾驶"
		if flight:banner="AUTO   /   "+("暖胎圈" if g.lap==1 else "飞驰圈")
		draw_rect(Rect2(66,176,257,44),dark)
		draw_rect(Rect2(66,176,5,44),cyan)
		txt(87,206,banner,zh,20,cyan)
		if g.race_clock<4.5:
			txt(72,253,"C  视角     Space  暂停     Esc  返回",zh,17,white)
		if g.race_clock>4.5 and host.show_txt:
			draw_rect(Rect2(66,221,257,43),Color(.009,.015,.027,.58))
			txt(86,249,"撞车 "+str(host.car_hits)+"    /    碰栏 "+str(maxi(host.wall_hits,host.graze)),zh,18,white)
		if host.frozen:
			draw_rect(Rect2(0,438,1920,189),Color(.01,.017,.03,.8))
			txt(770,522,"自动驾驶已暂停",zh,45,white)
			txt(742,582,"空格  继续      Tab  重跑      Esc  返回",zh,22,fmt)

func _ready():
	here="res://Pilot"
	output_dir="user://Reports"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--event="):event=arg.trim_prefix("--event=")
		if arg=="--verify":validate=true
		if arg=="--film":film=true
		if arg=="--silent":no_audio=true
		if arg=="--full":full=true
		if arg.begins_with("--report="):output_tag=arg.trim_prefix("--report=").get_file()
	if event!="race":
		printerr("Unknown event ",event)
		quit(2)
		return
	if output_tag=="":output_tag=event
	DirAccess.make_dir_recursive_absolute(output_dir)
	call_deferred("launch")

func fail(reason):
	if stopped:return
	stopped=true
	status_code=3
	mark=reason
	printerr(reason)
	if game:
		game.set_physics_process(false)
		game.set_process(false)
		if hud:hud.queue_redraw()
	if validate or not game:quit(3)

func launch():
	var file=here+"/Input/"+event+".json"
	if not FileAccess.file_exists(file):fail("找不到对应的驾驶数据。");return
	data=JSON.parse_string(FileAccess.get_file_as_string(file))
	var stream_path=here+"/Input/"+event+".bin"
	if not FileAccess.file_exists(stream_path) or not data.has("frames"):fail("驾驶数据缺失。");return
	if FileAccess.get_sha256(stream_path)!=data["sha256"]:fail("驾驶数据校验失败。");return
	if FileAccess.get_sha256("res://Art/ribbon.fxx")!=data["track"]:fail("当前赛道版本与驾驶脚本不匹配。");return
	seq=FileAccess.get_file_as_bytes(stream_path).to_float64_array()
	frames=int(data.frames)
	if seq.size()!=frames*WIDTH or Engine.physics_ticks_per_second!=RATE:fail("输入记录或物理步长不匹配。");return
	var main=load("res://main.tscn")
	game=main.instantiate()
	game.forced_car=0
	add_child(game)
	game.set_process_input(false)
	game.dir="user://AutoPilot/"+event+"/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(game.dir))
	game.config=ConfigFile.new()
	game.config.load(game.dir+"profile.cfg")
	game.set_color(0)
	game.mode=int(data.mode)
	game.diff=int(data.level)
	game.assist=bool(data.assist)
	game.ghost_visible=false
	game.camera.rig=0
	game.warmed=true
	if no_audio:game.audio.master=0.
	if film:game.audio.music=true
	sensor=load("res://dynamics.gd").new(game.tr)
	input_node=Seat.new()
	input_node.host=self
	add_child(input_node)
	var layer=CanvasLayer.new()
	layer.layer=9
	add_child(layer)
	hud=Overlay.new()
	hud.host=self
	layer.add_child(hud)
	if DisplayServer.get_name()!="headless":
		DisplayServer.window_set_title(TITLE)
		if full:DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	time_to_launch=0 if validate and not film else (247 if film else 270)
	if not validate and DisplayServer.get_name()!="headless":get_window().grab_focus()
	print("Autopilot ready ",event," frames ",frames," pack ",ProjectSettings.globalize_path("res://")," save ",game.dir)
	if time_to_launch==0:begin()

func begin():
	AudioServer.set_bus_mute(0,false)
	started=true
	frozen=false
	finished=false
	close_after=0
	n=0
	prev_t=0.
	max_error=0.
	car_hits=0
	wall_hits=0
	graze=0
	hard_hit=0
	max_speed=0.
	min_wall=1000.
	min_car=1000.
	pass_times=[]
	previous_rank=4
	times=[]
	feedback_clear()
	next_cam=0
	game.set_physics_process(true)
	game.set_process(true)
	game.sim_override=[1.,0.,0.,false,false]
	game.begin()
	# A second, private car runs the same inputs without opponents, for contact auditing only.
	sensor.reset(0.,-2.18 if game.mode==0 else 0.)
	sensor.assist=game.assist
	hud.queue_redraw()
func feedback_clear():
	seen_tick=0
	brake_frames=0
	boost_frames=0
	snapshot_seq.clear()
var seen_tick=0
func audit():
	if n==0 or seen_tick==n:return true
	seen_tick=n
	var d=game.d
	var expected=absf(d.s-sensor.s)+absf(d.x-sensor.x)+absf(d.v-sensor.v)+absf(d.heading-sensor.heading)+absf(d.yaw-sensor.yaw)
	max_error=maxf(max_error,expected)
	var gap=5.91-minf(.93,absf(sin(d.heading+d.slip_angle))*1.45)-absf(d.x)
	min_wall=minf(min_wall,gap)
	if d.grind:graze+=1
	if d.hit>.0:hard_hit+=1
	wall_hits=d.wall_count
	max_speed=maxf(max_speed,d.v)
	if d.brake>.1:brake_frames+=1
	if d.deploy:boost_frames+=1
	if game.mode==0:
		for o in game.rivals:
			var delta=maxf(absf(d.s-o.s)-4.65,absf(d.x-o.x)-2.)
			min_car=minf(min_car,delta)
			if delta<=0.:car_hits+=1
		if previous_rank!=game.rank:
			pass_times.append([n,d.s,game.rank])
			previous_rank=game.rank
	if validate:
		snapshot_seq.append_array(PackedFloat64Array([d.s,d.x,d.v,d.heading,d.yaw,d.steer,d.throttle,d.brake,d.slide,d.slip_angle,d.kers,d.gear,d.shift_time]))
		if game.mode==0:
			for o in game.rivals:snapshot_seq.append_array(PackedFloat64Array([o.s,o.x,o.v,o.heading]))
	if d.grind or d.hit>0. or wall_hits>0 or car_hits>0 or expected>.000002:
		fail("检测到接触或车辆偏离计算轨迹，已终止本次计时。")
		return false
	return true

func _physics_process(dt):
	if not game or stopped:return
	if not started:
		time_to_launch-=1
		if time_to_launch<=0:begin()
		else:return
	if frozen:return
	if finished:
		if validate:
			close_after-=1
			if close_after<=0:quit(status_code)
		return
	if absf(dt-1./RATE)>.000000001:
		fail("物理步长已改变，无法继续。");return
	if game.state==game.LIGHTS:
		game.sim_override=[1.,0.,0.,false,false]
		sensor.rev(dt,1.)
		return
	if not audit():return
	if game.mode==2:
		if game.lap>times.size()+1:
			times.append(game.total_lap)
			print("LAP ",times.size(),"   ",game.total_lap)
	elif game.state==game.FINISH:
		times.append(game.total_lap)
	if times.size()==int(data.laps):
		complete()
		return
	if n>=frames:
		fail("输入已经结束，车辆还未冲线。");return
	var j=n*WIDTH
	var d=game.d
	var diff=absf(d.s-seq[j+5])+absf(d.x-seq[j+6])+absf(d.v-seq[j+7])+absf(d.heading-seq[j+8])+absf(d.yaw-seq[j+9])
	max_error=maxf(max_error,diff)
	if diff>.0001:fail("行驶轨迹与当前游戏不匹配，已停止。");return
	var gas=seq[j]
	var brake=seq[j+1]
	var steer=seq[j+2]
	var hand=seq[j+3]>.5
	var kers=seq[j+4]>.5
	if not (gas>=0. and gas<=1. and brake>=0. and brake<=1. and steer>=-1. and steer<=1.):
		fail("输入超出原游戏的合法范围。");return
	game.sim_override=[gas,brake,steer,hand,kers]
	sensor.step(dt,gas,brake,steer,hand,kers)
	n+=1
	return

func complete():
	finished=true
	close_after=325 if film else 3
	var clean=wall_hits==0 and graze==0 and hard_hit==0 and car_hits==0 and max_error<.0001 and frames==n and absf(times[-1]-float(data.time))<.000001
	if game.mode==0 and game.rank!=1:clean=false
	if not clean:status_code=4
	var result={"event":event,"date":Time.get_datetime_string_from_system(),"mode":game.mode,"level":game.diff,"laps":times,"input_frames":n,"hz":RATE,"track_length":game.tr.length,"standing_distance":game.end_s,"rank":game.rank,"max_kmh":max_speed*3.6,"car_contact_frames":car_hits,"wall_strikes":wall_hits,"wall_scrape_frames":graze,"impact_frames":hard_hit,"max_reference_error":max_error,"min_rail_rule_margin_m":min_wall,"min_car_rule_margin_m":min_car if game.mode==0 else null,"overtakes":pass_times,"total_braking_frames":brake_frames,"total_boost_frames":boost_frames,"pass":clean}
	var report=FileAccess.open(output_dir+"/"+output_tag+".json",FileAccess.WRITE)
	if report:
		report.store_string(JSON.stringify(result,"  "))
		report.close()
	if validate:
		var trace=FileAccess.open(output_dir+"/"+output_tag+".trace",FileAccess.WRITE)
		if trace:
			trace.store_buffer(snapshot_seq.to_byte_array())
			trace.close()
	print("VERIFIED ",JSON.stringify(result))
	if not validate and DisplayServer.get_name()!="headless":save_result()
	if game.mode==2:
		game.set_physics_process(false)
		game.set_process(false)
		game.audio.master=0.
		for voice in game.audio.voices.values():voice.volume_db=-70.
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	hud.queue_redraw()

func save_result():
	await get_tree().create_timer(1.7).timeout
	if finished and game:
		await RenderingServer.frame_post_draw
		get_window().get_texture().get_image().save_png(output_dir+"/"+output_tag+".png")

func menu():
	back_to_menu()
func click(pos):
	if finished and game:
		var p=(pos-game.dash.origin)/game.dash.ui_scale
		if game.mode==2 or Rect2(77,805,312,102).has_point(p):begin()
		elif Rect2(75,920,387,107).has_point(p):menu()
func key(code):
	if not game:return
	if code==KEY_ESCAPE:
		back_to_menu()
		return
	if stopped:return
	if (code==KEY_TAB or (finished and code in [KEY_ENTER,KEY_SPACE,KEY_R])):begin();return
	if code==KEY_SPACE and not finished and started:
		frozen=not frozen
		game.set_physics_process(not frozen)
		game.set_process(not frozen)
		if not no_audio:AudioServer.set_bus_mute(0,frozen)
		hud.queue_redraw()
		return
	if code==KEY_F10:show_txt=not show_txt;hud.queue_redraw();return
	if code in [KEY_C,KEY_H,KEY_F3,KEY_F11,KEY_L,KEY_M,KEY_G,KEY_B,KEY_F12]:
		var e=InputEventKey.new()
		e.keycode=code
		e.pressed=true
		game._input(e)
		hud.queue_redraw()
func _process(_dt):
	if hud and game:hud.queue_redraw()
	return



func quit(code=0):
	get_tree().quit(code)

func back_to_menu():
	AudioServer.set_bus_mute(0,false)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	get_tree().call_deferred("change_scene_to_file","res://main.tscn")
