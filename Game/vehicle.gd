extends Node3D
var model
var body
var wheels=[]
var calipers=[]
var lamps=[]
var stop_led
var wheel_angle=0.
var shadow

func build(col=Color("e00815"),is_player=true):
	model=load("res://Art/FXXK.glb").instantiate()
	add_child(model)
	for part in model.get_children():
		if part is MeshInstance3D:
			part.layers=2
			if part.name.begins_with("Wheel"):wheels.append(part)
			if part.name.begins_with("Caliper"):calipers.append(part)
			if part.name=="Body":body=part
			for id in part.mesh.get_surface_count():
				var orig=part.mesh.surface_get_material(id)
				if not orig:continue
				var typ=orig.resource_name
				var mat=orig.duplicate()
				mat.cull_mode=BaseMaterial3D.CULL_DISABLED
				if typ=="Rosso":
					mat.albedo_color=col
					mat.metallic=.40
					mat.roughness=.21
					mat.clearcoat_enabled=true
					mat.clearcoat=.95
					mat.clearcoat_roughness=.105
				if typ=="TailLED" or typ=="RainLED":
					mat.emission_enabled=true
					mat.emission=Color(1,.008,.002)
					mat.emission_energy_multiplier=1.8 if typ=="TailLED" else .9
					lamps.append(mat)
					if typ=="RainLED":stop_led=mat
				if typ=="Crystal" or typ=="Nero" or typ=="EngineCrystal":
					mat.metallic=.62
					mat.roughness=.115 if typ!="EngineCrystal" else .175
					mat.clearcoat_enabled=true
					mat.clearcoat=.72
					mat.clearcoat_roughness=.08
				part.set_surface_override_material(id,mat)
	shadow=MeshInstance3D.new()
	shadow.mesh=PlaneMesh.new()
	shadow.mesh.size=Vector2(2.83,5.84)
	shadow.layers=2
	shadow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat=ShaderMaterial.new()
	mat.shader=load("res://contact.gdshader")
	shadow.material_override=mat
	add_child(shadow)
	shadow.position.y=.023
	if is_player:print("FXX K | ",body," | wheels ",wheels.size()," | LEDs ",lamps.size())

func drive(dt,speed,steer,braking,lean,pitch):
	wheel_angle=fmod(wheel_angle-speed*dt/.345,TAU)
	for w in wheels:
		w.rotation=Vector3(0,(-steer if w.name.begins_with("WheelF") else 0.),0)
		w.rotate_object_local(Vector3.RIGHT,wheel_angle)
	for w in calipers:
		if w.name.begins_with("CaliperF"):w.rotation.y=-steer
	body.rotation.z=lerpf(body.rotation.z,lean,1.-exp(-dt*9.))
	body.rotation.x=lerpf(body.rotation.x,pitch,1.-exp(-dt*11.))
	for m in lamps:
		m.emission_energy_multiplier=(6.0 if braking else (.85 if m==stop_led else 2.1))

