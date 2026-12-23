extends Node3D

var weather : Environment
var sun : DirectionalLight3D
var probe : ReflectionProbe
var prev = Vector3(999,999,999)
var camera
var quality := 2

func setup(cam):
	camera=cam
	var env=WorldEnvironment.new()
	add_child(env)
	weather=Environment.new()
	env.environment=weather
	var sky=Sky.new()
	var dome=PanoramaSkyMaterial.new()
	dome.panorama=load("res://Art/kloppenheim_06.hdr")
	dome.filter=true
	sky.sky_material=dome
	sky.radiance_size=Sky.RADIANCE_SIZE_512
	weather.sky=sky
	weather.sky_rotation=Vector3(0,deg_to_rad(-58),0)
	weather.background_mode=Environment.BG_SKY
	weather.background_energy_multiplier=1.12
	weather.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
	weather.ambient_light_color=Color("c5d7ee")
	weather.ambient_light_sky_contribution=.74
	weather.ambient_light_energy=.71
	weather.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	weather.tonemap_mode=Environment.TONE_MAPPER_ACES
	weather.tonemap_white=4.8
	weather.tonemap_exposure=.89
	weather.glow_enabled=true
	weather.glow_intensity=.32
	weather.glow_strength=.86
	weather.glow_bloom=.035
	weather.glow_hdr_threshold=1.34
	weather.glow_blend_mode=Environment.GLOW_BLEND_MODE_ADDITIVE
	weather.ssao_enabled=true
	weather.ssao_radius=.78
	weather.ssao_intensity=2.15
	weather.ssao_power=1.62
	weather.ssao_detail=.70
	weather.ssao_light_affect=.26
	weather.ssao_ao_channel_affect=.08
	weather.adjustment_enabled=true
	weather.adjustment_contrast=1.044
	weather.adjustment_saturation=1.03
	weather.fog_enabled=true
	weather.fog_density=.000535
	weather.fog_light_color=Color("a6bfd5")
	weather.fog_light_energy=1.05
	weather.fog_sun_scatter=.38
	weather.fog_sky_affect=.04
	sun=DirectionalLight3D.new()
	add_child(sun)
	sun.light_color=Color("ffe3bf")
	sun.light_energy=2.38
	sun.light_angular_distance=.52
	sun.shadow_enabled=true
	sun.shadow_bias=.028
	sun.shadow_normal_bias=.75
	sun.directional_shadow_max_distance=162.0
	sun.directional_shadow_split_1=.058
	sun.directional_shadow_split_2=.175
	sun.directional_shadow_split_3=.47
	sun.directional_shadow_blend_splits=true
	sun.look_at(Vector3(0.68,-.51,-.455).normalized(),Vector3.UP)
	probe=ReflectionProbe.new()
	probe.size=Vector3(64,24,64)
	probe.max_distance=98
	probe.origin_offset=Vector3(0,1.1,0)
	probe.cull_mask=1
	probe.enable_shadows=false
	probe.intensity=1.06
	probe.box_projection=true
	add_child(probe)

func follow(at):
	if quality>0 and at.distance_squared_to(prev)>15.0*15.0:
		probe.global_position=at+Vector3.UP*0.01
		prev=at
		probe.update_mode=ReflectionProbe.UPDATE_ONCE

func set_quality(q):
	quality=q
	weather.ssao_enabled=q>0
	weather.glow_enabled=q>0
	probe.visible=q>0
	sun.directional_shadow_max_distance=[70.,115.,162.][q]
	get_viewport().msaa_3d=[Viewport.MSAA_DISABLED,Viewport.MSAA_2X,Viewport.MSAA_4X][q]
	get_viewport().scaling_3d_scale=[.74,.9,1.0][q]
func set_sky(index,road):
	var dome=weather.sky.sky_material
	dome.panorama=load("res://Art/"+["kloppenheim_06.hdr","kloppenheim_06.hdr","rural_asphalt_road.hdr"][index])
	weather.sky_rotation=Vector3(0,deg_to_rad([-58.,144.,-79.][index]),0)
	weather.ambient_light_color=Color(["c5d7ee","9daaca","a2b7ce"][index])
	weather.ambient_light_sky_contribution=[.74,.61,.58][index]
	weather.ambient_light_energy=[.71,.72,.99][index]
	weather.background_energy_multiplier=[1.12,1.04,1.57][index]
	weather.tonemap_exposure=[.89,.92,.96][index]
	weather.fog_density=[.000535,.00061,.00091][index]
	weather.fog_light_color=Color(["a6bfd5","d3af92","92adbe"][index])
	weather.fog_light_energy=[1.05,.79,.92][index]
	weather.fog_sun_scatter=[.38,.38,.27][index]
	weather.adjustment_saturation=[1.03,1.088,.984][index]
	weather.glow_intensity=[.32,.5,.31][index]
	sun.light_color=Color(["ffe3bf","ffc183","e6f1ff"][index])
	sun.light_energy=[2.38,2.72,1.58][index]
	sun.light_angular_distance=[.52,.75,1.73][index]
	sun.look_at([Vector3(.68,-.51,-.455),Vector3(-.609,-.303,.883),Vector3(.342,-.855,.761)][index].normalized(),Vector3.UP)
	road.set_shader_parameter("wet",[.17,.26,.95][index])
	weather.ssr_enabled=index==2 and quality>0
	if weather.ssr_enabled:
		weather.ssr_max_steps=54
		weather.ssr_fade_in=.09
		weather.ssr_fade_out=1.52
		weather.ssr_depth_tolerance=.28
	probe.update_mode=ReflectionProbe.UPDATE_ONCE
	prev=Vector3(999.,999.,999.)
