extends SceneTree
var game
var dir="user://TrackLab/Screens/"
var v=false
var takes=0
var phase=0
var ended=false
var pass1=false
var best=0.
var gearmax=0
var wmax=0.
var drs_steps=0
var bmax=0
var mode_name=""
var elapsed=0.
var recorded=false
func _initialize():
	if not OS.get_cmdline_user_args().has("--road-test"):
		printerr("Run this test with --road-test to isolate saved data.")
		quit(2)
		return
	call_deferred("start")
func fail(s):
	if ended:return
	ended=true
	printerr("FAIL ",s)
	quit(17)
func key(k,down):
	var e=InputEventKey.new()
	e.keycode=k
	e.physical_keycode=k
	e.pressed=down
	Input.parse_input_event(e)
	Input.flush_buffered_events()
func touch(k):
	key(k,true)
	key(k,false)
func snap(name):
	if not v:return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(dir+name+".jpg",.966)
	print("FRAME ",name)
func start():
	v=DisplayServer.get_name()!="headless"
	dir=ProjectSettings.globalize_path(dir)
	DirAccess.make_dir_recursive_absolute(dir)
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	current_scene=game
	game.warmed=true
	await process_frame
	game.audio.music=false
	if game.car_id!=1:game.select_car(1)
	game.set_color(0)
	game.camera.rig=0
	game.mode=0
	game.assist=true
	game.diff=1
	if v:
		for i in 18:await process_frame
		snap("01-garage")
		await process_frame
	touch(KEY_V)
	print("TEST V ",game.car_id," assist ",game.forced_car," state ",game.state," warm ",game.warmed)
	if game.car_id!=0 or game.hero.kind!=0 or game.d.kind!=0:return fail("V 0")
	if game.audio.engines[0][0].name!="v12_off_1400":return fail("V12")
	game.set_color(0)
	touch(KEY_X)
	if game.palette!=1:return fail("FXX paint")
	touch(KEY_V)
	if game.car_id!=1 or game.hero.kind!=1 or game.d.kind!=1 or game.palette!=0:return fail("V 1 or palette")
	if game.cabin.kind!=1 or game.hero.wheels.size()!=4 or game.hero.shell_paint.size()<2:return fail("body")
	if game.audio.engines[1][3].name!="v8_on_8200":return fail("V8")
	if game.record_key()!="p1_race_1":return fail("keys")
	if v:
		game.menu_yaw=2.93
		for i in 6:await process_frame
		snap("02-rear")
		await process_frame
		game.menu_yaw=0.
		game.audio.start_record()
	print("SWAP OK ",game.record_key()," ",game.audio.engines[0][2].name)
	phase=1
	touch(KEY_ENTER)
	key(KEY_W,true)
	key(KEY_SHIFT,true)
func _physics_process(dt):
	if not game or phase<=0 or ended:return false
	var g=game
	elapsed+=dt
	if phase==1:
		if g.state==g.LIGHTS:
			if takes==0 and g.countdown<1.5:
				snap("03-grid")
				takes=1
			return false
		if g.state!=g.RUN:return false
		var t=g.race_clock
		if g.d.drs:drs_steps+=1
		wmax=maxf(g.hero.wing_amount,wmax)
		gearmax=maxi(g.d.gear,gearmax)
		if takes==1 and t>2.23:
			snap("04-aero")
			takes=2
		if takes==2 and t>3.75:
			snap("05-boost")
			takes=3
		if takes==3 and t>4.05:
			touch(KEY_C);touch(KEY_C);touch(KEY_C)
			takes=4
		if takes==4 and t>4.96:
			snap("06-cockpit")
			takes=5
		if takes==5 and t>5.3:
			key(KEY_W,false);key(KEY_S,true)
			g.camera.rig=1
			takes=6
		if takes==6 and t>5.77:
			snap("07-brake")
			if v and (not g.hero.airbrake or g.hero.wing_tilt<.17):return fail("air brake")
			takes=7
		if takes==7 and t>6.01:
			print("INPUT speed ",g.d.v*3.6," wing ",wmax," tilt ",g.hero.wing_tilt," drs ",drs_steps," gear ",gearmax)
			if gearmax<3 or drs_steps==0 or g.d.v<34. or not g.sim_override.is_empty():return fail("gas")
			key(KEY_S,false);key(KEY_SHIFT,false)
			if v:g.audio.save_record(dir+"drive")
			touch(KEY_TAB)
			if g.state!=g.LIGHTS or g.d.s>.001:return fail("restart")
			g.go_home()
			g.mode=1
			g.begin()
			g.camera.rig=0
			phase=2
			takes=0
			if v:RenderingServer.render_loop_enabled=false
		return false
	if phase==2:
		if g.state==g.FINISH:
			print("P1 LAP ",g.total_lap," s top ",g.d.top_speed*3.6," km/h walls ",g.d.wall_count," ghost ",g.ghost_path())
			if not FileAccess.file_exists(g.ghost_path()):return fail("shadow not saved")
			g.begin()
			if g.best_path.size()<420 or not g.ghost_car or g.ghost_car.kind!=1:return fail("read ghost")
			print("PERSONAL GHOST OK ",g.best_path.size())
			g.sim_override=[]
			g.go_home()
			g.mode=0
			g.warmed=true
			if v:RenderingServer.render_loop_enabled=true
			touch(KEY_F5)
			phase=3
			game=null
			call_deferred("duel")
			return false
		if g.state==g.LIGHTS:
			g.sim_override=[1.,0.,0.,false,false]
		elif g.state==g.RUN:
			var d=g.d
			var vel=d.v
			var speed=g.tr.limit(d.s+5.,true)*.897
			var theta=g.tr.curve(d.s+vel*.214)
			var desired=clampf(theta*86.,-1.35,1.35)
			var limit=minf(minf((12.94+.0014*vel*vel)/maxf(vel,4.),1.07)*1.11,.86+vel*.0047)
			var steer=clampf((theta*vel*.63-d.heading*3.86+(desired-d.x)*.09)/maxf(limit,.06),-1.,1.)
			g.sim_override=[clampf(.64+(speed-vel)*.24,0.,1.),clampf((vel-speed)*.28,0.,1.),steer,false,absf(theta)<.0019]
		return false
	if phase==4:
		var duel_view=current_scene
		if not duel_view.actor or not duel_view.g:return false
		if duel_view.g.state==g.RUN and g.race_clock>3.5:
			if duel_view.actor.kind!=0 or g.car_id!=1 or g.d.kind!=1 or not g.sim_override.is_empty():return fail("P1 vs FXX")
			print("DUEL CHECK ",g.d.s," ref=",duel_view.distance," step ",duel_view.last_tick," t=",g.race_clock)
			key(KEY_W,false)
			snap("09-duel")
			phase=5
			call_deferred("wrap")
	return false
func duel():
	for q in 15:await process_frame
	var host=current_scene
	if not host or host.name!="Challenge":return fail("F5")
	game=host.g
	print("F5 GRID ",game.car_id," ",host.actor.kind," ",host.waiting)
	snap("08-duel-grid")
	await process_frame
	key(KEY_W,true)
	phase=4
func wrap():
	for j in 5:await process_frame
	print("PASS garage, audio, manual input, cockpit, P1 lap, native ghost, F5 race with fixed FXX K.")
	quit()
