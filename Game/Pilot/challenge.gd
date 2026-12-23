extends Node
## Race a fixed 120 Hz ghost of the verified standard-grid run.
## Uses the normal player's controls and unmodified race clock, no automated player input.
const N=7829
const T=N/120.0
const MARK="01:05.242"
const SUM="05ade704935cbb37aa3cbf24358dc778f3be2efbd1345e30eb9e73d4fe543aaa"
const AQUA=Color("5cf5d9")
var g
var actor
var poses:PackedFloat32Array
var hud
var waiting=true
var last_tick=0
var difference=0.
var distance=0.
var timer=0.
var last_state=-1
var warm=false
var finish_logged=false
var full=false
var at_home=false
var here
var test=false
var out=""
var rings=[]
var held=false
class Gate extends Control:
	var app
	var font=SystemFont.new()
	var digits=SystemFont.new()
	func _ready():
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mouse_filter=Control.MOUSE_FILTER_IGNORE
		font.font_names=PackedStringArray(["Microsoft YaHei UI","Microsoft YaHei","Arial"])
		font.font_weight=700
		digits.font_names=PackedStringArray(["Bahnschrift","Arial"])
		digits.font_weight=700
	func _input(e):
		if not app.g:return
		if app.waiting:
			if e is InputEventKey and e.pressed and not e.echo:
				if e.keycode in [KEY_ENTER,KEY_W,KEY_UP,KEY_KP_ENTER,KEY_SPACE]:
					app.release_car()
				elif e.keycode==KEY_ESCAPE:app.back_to_menu()
				elif e.keycode==KEY_X:app.g.set_color(app.g.palette+1)
				elif e.keycode in [KEY_L,KEY_C,KEY_M,KEY_G,KEY_F11]:app.g._input(e)
			if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:app.release_car()
			if e is InputEventJoypadButton and e.pressed and e.button_index==JOY_BUTTON_A:app.release_car()
			if e is InputEventJoypadMotion and e.axis==JOY_AXIS_TRIGGER_RIGHT and e.axis_value>.6:app.release_car()
	func txt(x,y,s,sz,col=Color.WHITE,numeric=false,center=false):
		var f=digits if numeric else font
		if center:x-=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x*.5
		var p=Vector2(roundf(x),roundf(y))
		draw_string(f,p+Vector2(1.,2.),s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,Color(.0,.0,.0,.40))
		draw_string(f,p,s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,col)
	func box(x,y,w,h,alpha=.8):
		draw_rect(Rect2(x,y,w,h),Color(.012,.029,.052,alpha))
		draw_rect(Rect2(x,y,5,h),AQUA)
	func _draw():
		var game=app.g
		if not game or game.screenshot_wait:return
		var sf=minf(size.x/1920.,size.y/1080.)
		draw_set_transform((size-Vector2(1920,1080)*sf)*.5,0.,Vector2.ONE*sf)
		if app.waiting:
			box(72,64,456,154,.84)
			txt(101,112,"影子挑战    /    "+game.MODELS[game.car_id]+"   vs   FXX K",23,AQUA)
			txt(98,185,MARK,62,Color.WHITE,true)
			if game.best>0.:txt(75,262,"个人最佳    "+game.dash.clock_text(game.best),24)
			box(541,925,838,94,.85)
			txt(960,964,"按 W 或 Enter 发车",30,Color.WHITE,false,true)
			txt(960,999,"你驾驶实车，青色影子可以穿过。      Tab  重开      Esc  返回",19,Color("d2dee4"),false,true)
			return
		if not game.hud_on or game.show_help:return
		if game.state==game.FINISH:
			var v=game.total_lap-T
			box(87,727,559,66)
			txt(115,770,("战胜影子   " if v<-.00001 else ("平局   " if absf(v)<.00001 else "落后影子   "))+"%.3f 秒    /    "%absf(v)+MARK,23,AQUA if v<=0 else Color("ffcf8e"))
			return
		if game.state not in [game.LIGHTS,game.RUN]:return
		box(64,178,354,99,.72)
		txt(82,216,"影子",22,AQUA)
		txt(154,218,MARK,28,Color.WHITE,true)
		var gap=app.difference
		var label="并跑" if absf(gap)<.005 else ("领先" if gap<0 else "落后")
		txt(82,257,label+"  %.2f 秒"%absf(gap),22,AQUA if gap<=0 else Color("ffbc75"))
		if app.last_tick==N:txt(303,257,"已完赛",18,AQUA)
		else:txt(269,257,"%.0f m"%absf(app.distance-game.d.s),19,Color("c2e5ea"),true)
		var pt=game.dash.map_to(game.tr.screen_point(app.distance))
		draw_arc(pt,10,0.,TAU,24,Color("07151e"),6.,true)
		draw_arc(pt,10,0.,TAU,24,AQUA,3.,true)
		if app.actor.visible and not game.camera.back:
			var loc=app.actor.position+Vector3.UP*1.56
			if not game.camera.is_position_behind(loc) and app.distance-game.d.s<115. and app.distance-game.d.s> -2.:
				var p=(game.camera.unproject_position(loc)-(size-Vector2(1920,1080)*sf)*.5)/sf
				if p.y>183. and p.y<845. and p.x>55 and p.x<1865:
					draw_colored_polygon(PackedVector2Array([p+Vector2(-9,-14),p+Vector2(9,-14),p]),AQUA)
					if app.distance-game.d.s<35:txt(p.x,p.y-24,"影子",18,AQUA,false,true)

func _ready():
	here="res://Pilot"
	var args=OS.get_cmdline_user_args()
	test=args.has("--test-duel")
	full=args.has("--full")
	var f=here+"/Input/01_05_242.ghost120"
	if FileAccess.get_sha256(f)!=SUM:
		printerr("Missing or invalid reference trajectory.")
		quit(3);return
	poses=FileAccess.get_file_as_bytes(f).to_float32_array()
	if poses.size()!=(N+1)*8 or Engine.physics_ticks_per_second!=120:quit(4);return
	call_deferred("setup")

func setup():
	g=load("res://main.tscn").instantiate()
	add_child(g)
	g.dir="user://"+("GhostTest/" if test or g.is_test else "GhostDuel/")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(g.dir))
	var cfg=ConfigFile.new()
	if cfg.load(g.dir+"profile.cfg")!=OK:
		var prefs=ConfigFile.new()
		prefs.load("user://profile.cfg")
		for k in prefs.get_section_keys("play") if prefs.has_section("play") else []:cfg.set_value("play",k,prefs.get_value("play",k))
	g.config=cfg
	g.mode=1
	g.ghost_visible=false
	g.assist=cfg.get_value("play","assist",true)
	g.audio.music=cfg.get_value("play","music",true)
	g.quality=clampi(cfg.get_value("play","quality",2),0,2)
	g.ambience.set_quality(g.quality)
	g.world.adjust(g.quality)
	g.camera.rig=0
	g.forced_car=g.car_id
	g.set_color(g.palette)
	var sky=clampi(cfg.get_value("play","light",0),0,2)
	if sky:g.set_light(sky)
	actor=load("res://vehicle.gd").new()
	g.add_child(actor)
	actor.build(Color("21d8c2"),false)
	for part in actor.model.get_children():
		if part is MeshInstance3D:
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.transparency=.44
			for j in part.mesh.get_surface_count():
				var mat=part.get_surface_override_material(j)
				var src=part.mesh.surface_get_material(j)
				if src.resource_name not in ["TailLED","RainLED"]:
					mat.emission_enabled=true
					mat.emission=Color("079f96")
					mat.emission_energy_multiplier=.52 if src.resource_name=="Rosso" else .14
			rings.append(part)
	actor.shadow.visible=false
	var layer=CanvasLayer.new()
	layer.layer=9;add_child(layer)
	hud=Gate.new()
	hud.app=self
	layer.add_child(hud)
	if DisplayServer.get_name()!="headless":
		DisplayServer.window_set_title("涟湖   /   影子挑战   ·   01:05.242")
		if full:DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		if not test:get_window().grab_focus()
	g.warmed=true
	park()
	print("GHOST READY laps=1 target=",T," player=manual hz=120 | data=",poses.size()/8," dir=",g.dir)

func park():
	waiting=true
	g.mode=1
	g.ghost_visible=false
	g.set_process_input(false)
	g.set_physics_process(false)
	g.set_process(false)
	g.begin()
	g.dash.visible=false
	g.audio.voices.tick.stop()
	g.audio.master=0.
	for a in g.audio.voices.values():a.volume_db=-70.
	g.cabin.visible=false
	g.hero.model.visible=true
	g.camera.frame_inited=false
	g.camera.follow(0.,g.d)
	set_ghost(0)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	hud.queue_redraw()
func release_car():
	if not waiting:return
	waiting=false
	g.audio.master=0. if test else 1.
	g.dash.visible=true
	g.set_process_input(true)
	g.set_physics_process(true)
	g.set_process(true)
	g.begin()
	set_ghost(0)
	print("DUEL START user controls enabled")
func set_ghost(i):
	if i==0:last_tick=0;finish_logged=false
	var ix=clampi(i,0,N)
	var j=ix*8
	distance=poses[j]
	actor.transform=g.tr.place(distance,poses[j+1],0.,poses[j+2])
	var dx=absf(poses[j+1]-g.d.x)
	var gap=absf(distance-g.d.s)
	var opacity=smoothstep(.35,1.86,maxf(dx,gap*.41))
	actor.visible=ix<N and gap<360. and opacity>.01
	if actor.visible:
		for part in rings:part.transparency=.945-.545*opacity
		var wheel=clampf(atan2(poses[j+4]*2.65,maxf(poses[j+3],2.1))-poses[j+7]*.71,-.52,.52)
		actor.drive(1./120.,poses[j+3],wheel,poses[j+5]>.10 or poses[j+6]>.21,clampf(poses[j+4]*poses[j+3]*.00137,-.026,.026),0.)
	if ix==N and not finish_logged:
		print("GHOST FINISH   frames=",N," time=",T,"   player_s=",g.d.s)
		finish_logged=true
	last_tick=ix
func time_at(s):
	if s<=0.:return 0.
	if s>=poses[8*N]:return T
	var a=0
	var b=N
	while a+1<b:
		var k=(a+b)>>1
		if poses[k*8]<=s:a=k
		else:b=k
	return (a+clampf((s-poses[a*8])/maxf(.00000001,poses[b*8]-poses[a*8]),0.,1.))/120.
func _physics_process(dt):
	if not g or not actor:return
	if waiting:return
	if g.state==g.HOME:back_to_menu();return
	if g.state==g.LIGHTS:
		if last_tick!=0:set_ghost(0)
		difference=0.
	elif g.state==g.RUN:
		var ix=roundi(g.race_clock*120.)+1
		if last_tick<N or ix<N:set_ghost(ix)
		difference=g.race_clock-time_at(g.d.s)
	elif g.state==g.FINISH:
		if last_state!=g.FINISH:print("DUEL FINISH player=",g.total_lap," gap=",g.total_lap-T)
		actor.visible=false
	last_state=g.state
	return
func _process(dt):
	if not hud:return
	timer+=dt
	hud.queue_redraw()
	if test and DisplayServer.get_name()!="headless":
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://Reports"))
		if timer>1. and out=="":
			get_window().get_texture().get_image().save_png("user://Reports/grid.png")
			out="start"
			release_car()
		elif timer>4.7 and out=="start":
			get_window().get_texture().get_image().save_png("user://Reports/chasing.png")
			out="run"
		elif timer>6. and out=="run":
			get_window().get_texture().get_image().save_png("user://Reports/chasing2.png")
			quit()
	return


func quit(code=0):
	get_tree().quit(code)

func back_to_menu():
	AudioServer.set_bus_mute(0,false)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	get_tree().call_deferred("change_scene_to_file","res://main.tscn")
