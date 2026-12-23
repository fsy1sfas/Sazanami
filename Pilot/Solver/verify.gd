extends SceneTree
# Direct, deterministic headless harness. Uses both original game classes, including AI interaction.
var here=ProjectSettings.globalize_path("res://../Pilot/")
var tr
const DT=1./120.
func _initialize():
	tr=load("res://track.gd").new()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--"):continue
		test(arg)
	quit()
func test(arg):
	var f=FileAccess.open(here+"Work/"+arg+".bin",FileAccess.READ)
	if not f:print("failed to open ",arg);return
	var keys=f.get_buffer(f.get_length()).to_float64_array()
	var laps=1
	var mode=0
	var level=1
	var assist=false
	var detail=true
	for p in OS.get_cmdline_user_args():
		if p.begins_with("--laps="):laps=int(p.split("=")[1]);mode=2
		if p.begins_with("--mode="):mode=int(p.split("=")[1])
		if p.begins_with("--level="):level=int(p.split("=")[1])
		if p=="--assist":assist=true
		if p=="--summary":detail=false
	var d=load("res://dynamics.gd").new(tr)
	d.reset(0.,-2.18 if mode==0 else 0.)
	d.assist=assist
	if mode!=2:
		for j in 361:d.rev(DT,1.)
	var o=[]
	if mode==0:
		for i in 3:
			var bot=load("res://opponent.gd").new()
			bot.config(tr,Node3D.new(),i)
			o.append(bot)
	var max_abs=0.
	var max_x=0.
	var barrier=1000.
	var mingap=1000.
	var contact=0
	var grind=0
	var hits=0
	var rank=1
	var elapsed=0.
	var lap=1
	var last=0.
	var prev_hit=false
	var peak=0.
	var minside=1000.
	var minbody=1000.
	var mincar=1000.
	var info=""
	var out=PackedFloat64Array()
	var count=keys.size()/10
	var jj=0
	for i in count:
		jj=i+1
		var p=i*10
		var err=absf(d.s-keys[p+5])
		max_abs=maxf(max_abs,err)
		max_x=maxf(max_x,absf(d.x-keys[p+6]))
		elapsed+=DT
		d.step(DT,keys[p],keys[p+1],keys[p+2],keys[p+3]>.5,keys[p+4]>.5)
		barrier=minf(barrier,5.91-minf(.93,absf(sin(d.heading+d.slip_angle))*1.45)-absf(d.x))
		minside=minf(minside,6.96-absf(d.x)-1.21*absf(cos(d.heading+d.slip_angle))-2.55*absf(sin(d.heading+d.slip_angle)))
		if d.grind:grind+=1
		rank=1
		for a in o:
			a.run(DT,d,o,elapsed,level)
			var ds=absf(a.s-d.s)
			var dx=absf(a.x-d.x)
			var gap=maxf(dx-2.,ds-4.65)
			mingap=minf(mingap,gap)
			if gap<=0.:contact+=1
			var ng=maxf(dx-2.422,ds-5.12)
			if ng<mincar:
				mincar=ng
				info="time=%.4f s=%.3f dx=%.4f ds=%.4f x=%.3f opp=%s"%[elapsed,d.s,dx,ds,d.x,a.name]
			var body=maxf(dx-2.085,ds-5.1)
			minbody=minf(minbody,body)
			a.collide(d,DT)
			if a.s>d.s:rank+=1
		if d.hit>.00001:hits+=1
		if detail:
			out.append_array(PackedFloat64Array([d.s,d.x,d.v,d.heading,d.yaw,d.steer,d.throttle,d.brake,d.slide,d.slip_angle,d.kers,d.gear,d.shift_time]))
			for a in o:out.append_array(PackedFloat64Array([a.s,a.x,a.v,a.heading]))
		if d.s>=tr.length*lap+26:
			print("LAP ",lap," t=%.6f absolute=%.6f s=%.6f "%[elapsed-last,elapsed,d.s])
			last=elapsed;lap+=1
			if lap>laps:break
	if detail:
		var dest=FileAccess.open(here+"Work/"+arg+".trace",FileAccess.WRITE)
		dest.store_buffer(out.to_byte_array())
		dest.close()
	print(arg," frames=",jj," time=%.6f finish=%.4f rank=%d walls=%d scrapes=%d carFrames=%d hits=%d peak=%.3f"%[elapsed,d.s,rank,d.wall_count,grind,contact,hits,d.top_speed*3.6])
	print("Gaps: wall=%.5f widebox=%.5f cars=%.5f body=%.5f mirrors=%.5f c++ max ds=%.9f max dx=%.9f "%[barrier,minside,mingap,minbody,mincar,max_abs,max_x],info)
	for a in o:a.model.free()
