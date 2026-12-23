extends Node
var voices={}
var engines=[]
var kind=0
var release_wait=.0
var master=1.
var music=true
var last_shift=0
var capture
var load_level=.0
var cur_rpm=1450.
var counter=0.

const RPMS=[1400.,3200.,5600.,8200.]
func player(file:String,repeat:bool)->AudioStreamPlayer:
	var a=AudioStreamPlayer.new()
	a.name=file
	var s=load("res://Audio/"+file+".ogg")
	s.loop=repeat
	a.stream=s
	a.volume_db=-70.
	add_child(a)
	voices[file]=a
	if repeat:a.play()
	return a

func attach_bank():
	for mode in ["off","on"]:
		var arr=[]
		for r in RPMS:
			arr.append(player(("v8_" if kind else "v12_")+mode+"_"+str(int(r)),true))
		engines.append(arr)

func set_engine(index):
	if kind==index:return
	for bank in engines:
		for a in bank:
			a.stop()
			voices.erase(a.name)
			remove_child(a)
			a.queue_free()
	engines.clear()
	voices.bypass.stop()
	kind=index
	release_wait=.0
	load_level=.0
	cur_rpm=1450.
	attach_bank()

func _ready():
	attach_bank()
	player("bypass",false)
	for n in ["score","wind","road","skid"]:player(n,true)
	for n in ["go","tick","scrape","shift","hit"]:player(n,false)
	var limiter=AudioEffectLimiter.new()
	limiter.ceiling_db=-.75
	limiter.threshold_db=-1.
	AudioServer.add_bus_effect(0,limiter)

func fx(file,amount=1.,pitch=1.):
	if not voices.has(file):return
	var a=voices[file]
	a.volume_db=linear_to_db(maxf(.0001,amount*master))
	a.pitch_scale=pitch
	a.play()

func change(name,amp,pitch=1.):
	var a=voices[name]
	a.volume_db=linear_to_db(maxf(.00005,amp*master))
	a.pitch_scale=pitch

func update(dt,rpm,torque,speed,slip,in_menu,suspended,interior,boost):
	release_wait=maxf(0.,release_wait-dt)
	if kind==1 and not suspended and not in_menu and load_level>.71 and torque<.61 and speed>22. and release_wait<=0.:
		fx("bypass",.29,clampf(rpm/7000.,.86,1.22))
		release_wait=.58
	var f=1.-exp(-dt*12.)
	load_level=lerpf(load_level,torque,f)
	cur_rpm=lerpf(cur_rpm,clampf(rpm,1150.,9590.),1.-exp(-dt*24.))
	var vol=.74
	if in_menu:vol=.28
	if suspended:vol=.075
	if interior:vol*=.83
	var pos=0.
	for i in range(3):
		if cur_rpm>RPMS[i]:
			pos=i+clampf(log(cur_rpm/RPMS[i])/log(RPMS[i+1]/RPMS[i]),0.,1.)
	for i in 4:
		var w=cos(minf(1.,absf(pos-i))*PI*.5)
		for m in 2:
			var a=engines[m][i]
			var level=vol*w*sqrt(clampf((load_level if m else 1.-load_level),.0,1.))
			a.pitch_scale=clampf(cur_rpm/RPMS[i],.33,2.6)
			a.volume_db=linear_to_db(maxf(.00007,level*master))
	var v=clampf(absf(speed)/85.,.0,1.)
	var x=0. if suspended or in_menu else 1.
	change("wind",.35*v*v*x*(.72 if interior else 1.),.72+v*.65)
	change("road",.28*v*x,.67+v*.7)
	change("skid",.31*slip*x,.87+v*.16)
	var bg=.43 if in_menu else (.13 if suspended else .245)
	if not music:bg=0.
	var curr=db_to_linear(voices.score.volume_db)
	change("score",lerpf(curr,bg,1.-exp(-dt*3.)))
	counter+=dt

func start_record():
	capture=AudioEffectRecord.new()
	capture.format=AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(0,capture)
	capture.set_recording_active(true)

func save_record(file):
	if not capture:return
	capture.set_recording_active(false)
	var wav=capture.get_recording()
	if wav:wav.save_to_wav(file)
	AudioServer.remove_bus_effect(0,AudioServer.get_bus_effect_count(0)-1)
	capture=null

