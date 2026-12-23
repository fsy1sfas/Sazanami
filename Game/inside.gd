extends Node3D
var kind=0
var aero_label
var shell
var hoop
var speed
var gear
var rpm
var lamps=[]
var bar=[]
var font
var old_turn=0.
var clock=0.
var headlight
var dial

func label(pos,sz,clr,content):
	var obj=Label3D.new()
	obj.position=pos
	obj.font=font
	obj.font_size=sz
	obj.pixel_size=.00046
	obj.text=content
	obj.modulate=clr
	obj.outline_size=0
	obj.shaded=false
	obj.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	obj.double_sided=false
	add_child(obj)
	return obj

func _ready():
	shell=load("res://Art/P1Cabin.glb" if kind else "res://Art/Cabin.glb").instantiate()
	add_child(shell)
	hoop=shell.get_node("Rim")
	for p in shell.get_children():
		if p is MeshInstance3D:
			p.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			p.layers=8
			for j in p.mesh.get_surface_count():
				var a=p.mesh.surface_get_material(j)
				if not a:continue
				if a.resource_name in ["Twill","CarbonTrim"]:
					var cf=ShaderMaterial.new()
					cf.shader=load("res://carbon.gdshader")
					p.set_surface_override_material(j,cf)
	font=SystemFont.new()
	font.font_names=PackedStringArray(["Bahnschrift","Arial"])
	font.font_weight=700
	for i in range(15):
		var obj=MeshInstance3D.new()
		obj.mesh=SphereMesh.new()
		obj.mesh.radius=.0054
		obj.mesh.height=.0108
		obj.mesh.radial_segments=12
		obj.mesh.rings=6
		obj.layers=8
		obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		obj.position=Vector3(-.305+(i-7)*.017,.822,-.56)
		if kind:
			var theta=deg_to_rad(158.-i*9.75)
			obj.position=Vector3(-.305+cos(theta)*.094,.750+sin(theta)*.094,-.512)
		var m=StandardMaterial3D.new()
		m.emission_enabled=true
		m.emission=Color("38ff95" if i<6 else ("ffbd25" if i<11 else "ff1119"))
		m.albedo_color=Color("16181a")
		obj.material_override=m
		add_child(obj)
		lamps.append(m)
	if kind:
		gear=label(Vector3(-.340,.786,-.505),88,Color("ff9025"),"1")
		speed=label(Vector3(-.282,.786,-.504),86,Color.WHITE,"000")
		rpm=label(Vector3(-.343,.757,-.505),33,Color("fff3d5"),"1250")
		label(Vector3(-.277,.759,-.504),24,Color("a0cacb"),"KM/H")
		label(Vector3(-.315,.757,-.504),16,Color("a0cacb"),"RPM")
		aero_label=label(Vector3(-.305,.814,-.506),24,Color("ff9137"),"P1")
		label(Vector3(.282,.677,-.666),67,Color("ff942f"),"P1")
	else:
		gear=label(Vector3(-.305,.76,-.566),171,Color("fff2b0"),"1")
		speed=label(Vector3(-.222,.765,-.566),80,Color.WHITE,"000")
		rpm=label(Vector3(-.393,.765,-.566),56,Color("fff4cf"),"1420")
		label(Vector3(-.222,.729,-.566),31,Color("a5cacd"),"KM/H")
		label(Vector3(-.393,.731,-.566),31,Color("a5cacd"),"RPM")
		label(Vector3(-.305,.716,-.566),20,Color("ff523d")," F X X   K ")
		label(Vector3(.285,.677,-.669),64,Color("ebedf0"),"FXX K")
	# Soft indirect red from the footwell, constrained to the instruments.
	headlight=OmniLight3D.new()
	headlight.position=Vector3(-.32,.96,-.01)
	headlight.light_color=Color("ffd4b4")
	headlight.light_energy=.082
	headlight.omni_range=1.16
	headlight.omni_attenuation=1.56
	headlight.light_cull_mask=8
	add_child(headlight)

func follow(dt,d):
	clock+=dt
	old_turn=lerpf(old_turn,-clampf(d.wheel*5.8+d.steer*.13,-2.14,2.14),1.-exp(-dt*18.))
	hoop.basis=Basis(Vector3(0,.30,.954).normalized(),old_turn)
	gear.text="R" if d.gear<0 else str(d.gear)
	speed.text="%03d"%roundi(absf(d.v)*3.6)
	rpm.text="%04d"%roundi(d.rpm)
	if aero_label:
		aero_label.text="AIRBRAKE" if d.brake>.10 and d.v>25. else ("DRS" if d.drs else ("IPAS" if d.deploy else "P1"))
	for i in lamps.size():
		var on=d.rpm>2700.+i*(368. if kind else 433.)
		if d.rpm>(8100. if kind else 9020.):on=sin(clock*48.)>0.
		lamps[i].emission_energy_multiplier=4.8 if on else .04
