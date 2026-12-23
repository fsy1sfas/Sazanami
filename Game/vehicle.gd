extends Node3D
var model
var body
var wheels=[]
var calipers=[]
var lamps=[]
var shell_paint=[]
var stop_led
var wheel_angle=0.
var back_angle=0.
var shadow
var kind=0
var wing
var rams
var wing_rest=Vector3.ZERO
var wing_amount=0.
var wing_tilt=0.
var wing_preview=false
var airbrake=false
var drs=false

func build(col=Color("e00815"),is_player=true,car_type=0):
	kind=car_type
	model=load("res://Art/P1.glb" if kind==1 else "res://Art/FXXK.glb").instantiate()
	add_child(model)
	for part in model.get_children():
		if not part is MeshInstance3D:continue
		part.layers=2
		if part.name.begins_with("Wheel"):wheels.append(part)
		if part.name.begins_with("Caliper"):calipers.append(part)
		if part.name=="Body":body=part
		if part.name=="Wing":
			wing=part
			wing_rest=part.position-Vector3.UP*.031
		if part.name=="Rams":rams=part
		for id in part.mesh.get_surface_count():
			var orig=part.mesh.surface_get_material(id)
			if not orig:continue
			var typ=orig.resource_name
			var mat=orig.duplicate()
			mat.cull_mode=BaseMaterial3D.CULL_DISABLED
			if typ in ["Rosso","Papaya"]:
				shell_paint.append(mat)
				mat.albedo_color=col
				mat.metallic=.40 if not kind else .47
				mat.roughness=.21 if not kind else .196
				mat.clearcoat_enabled=true
				mat.clearcoat=.95
				mat.clearcoat_roughness=.105
			if typ in ["TailLED","RainLED"]:
				mat.emission_enabled=true
				mat.emission=Color(1,.008,.002)
				mat.emission_energy_multiplier=1.8 if typ=="TailLED" else .9
				lamps.append(mat)
				if typ=="RainLED":stop_led=mat
			if typ in ["Crystal","Nero","EngineCrystal","Piano"]:
				mat.metallic=.62
				mat.roughness=.115 if typ!="EngineCrystal" else .175
				mat.clearcoat_enabled=true
				mat.clearcoat=.72
				mat.clearcoat_roughness=.08
			if typ=="Signature":
				mat.emission_enabled=true
				mat.emission=Color("c0e7ff")
				mat.emission_energy_multiplier=2.25
			part.set_surface_override_material(id,mat)
	shadow=MeshInstance3D.new()
	shadow.mesh=PlaneMesh.new()
	shadow.mesh.size=Vector2(2.69,5.46) if kind else Vector2(2.83,5.84)
	shadow.layers=2
	shadow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var shade=ShaderMaterial.new()
	shade.shader=load("res://contact.gdshader")
	shadow.material_override=shade
	add_child(shadow)
	shadow.position.y=.023
	if is_player:print("P1" if kind else "FXX K"," | ",body," | wheels ",wheels.size()," | LEDs ",lamps.size()," | active aero ",wing!=null)

func repaint(col):
	for surface in shell_paint:surface.albedo_color=col

func animate_wing(dt,speed,braking):
	if not wing:return
	# High-speed lift and progressive braking pitch. The ram base stays in the deck.
	var opening=1. if wing_preview else smoothstep(16.,39.,absf(speed))
	airbrake=braking and speed>25. and not wing_preview
	if airbrake:opening=1.
	var angle=deg_to_rad(23. if airbrake else (-4. if drs else 4.))
	wing_amount=move_toward(wing_amount,opening,dt*(3.3 if airbrake else 1.64))
	wing_tilt=lerpf(wing_tilt,angle*opening,1.-exp(-9.4*dt))
	# Rotation around the hinge at 1.984 m. Positive pitch raises the trailing edge.
	var lift=.249*wing_amount
	wing.rotation.x=-wing_tilt
	wing.position=wing_rest+Vector3(0,lift+.044*(cos(wing_tilt)-1)+.021*sin(wing_tilt),.082*wing_amount-.044*sin(wing_tilt))
	var pin=wing.transform*Vector3(0,-.044,-.002)
	var travel=pin-rams.position
	var normal=travel.normalized()
	rams.basis=Basis(Vector3.RIGHT,travel/.089,Vector3(0,-normal.z,normal.y))

func drive(dt,speed,steer,braking,lean,pitch):
	wheel_angle=fmod(wheel_angle-speed*dt/(.327 if kind else .345),TAU)
	back_angle=fmod(back_angle-speed*dt/.349,TAU) if kind else wheel_angle
	for w in wheels:
		var front=w.name.begins_with("WheelF")
		w.rotation=Vector3(0,-steer if front else 0.,0)
		w.rotate_object_local(Vector3.RIGHT,wheel_angle if front else back_angle)
	for w in calipers:
		if w.name.begins_with("CaliperF"):w.rotation.y=-steer
	if kind:
		# All sprung parts, including the actuator hardware, share one body transform.
		var lean0=lerpf(model.rotation.z,lean,1.-exp(-dt*9.))
		var pitch0=lerpf(model.rotation.x,pitch,1.-exp(-dt*11.))
		model.rotation=Vector3(pitch0,0,lean0)
		animate_wing(dt,speed,braking)
	else:
		body.rotation.z=lerpf(body.rotation.z,lean,1.-exp(-dt*9.))
		body.rotation.x=lerpf(body.rotation.x,pitch,1.-exp(-dt*11.))
	for m in lamps:
		m.emission_energy_multiplier=(6.0 if braking else (.85 if m==stop_led else 2.1))

