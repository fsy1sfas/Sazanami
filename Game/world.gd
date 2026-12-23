extends Node3D

var materials={}
var objects=0
var tr
var water
var ambient_scenery=[]
var all_batches=[]
var time_of_day=0

func tex(file):
	return load("res://Art/"+file)

func solid(col,rough=.65,metal=0.,double=false):
	var m=StandardMaterial3D.new()
	m.albedo_color=Color(col)
	m.roughness=rough
	m.metallic=metal
	m.vertex_color_use_as_albedo=true
	if double:m.cull_mode=BaseMaterial3D.CULL_DISABLED
	return m

func material(key:String):
	if materials.has(key):return materials[key]
	var m
	if key=="Asphalt":
		m=ShaderMaterial.new()
		m.shader=load("res://road.gdshader")
		m.set_shader_parameter("asphalt",tex("asphalt_02_Diffuse.jpg"))
		m.set_shader_parameter("fine",tex("asphalt_04_Diffuse.jpg"))
		m.set_shader_parameter("bump",tex("asphalt_02_nor_gl.jpg"))
		m.set_shader_parameter("pits",tex("asphalt_02_Rough.jpg"))
		m.set_shader_parameter("dirt",tex("grass_path_3_Diffuse.jpg"))
	elif key in ["Terrain","Summit","Range"]:
		m=ShaderMaterial.new()
		m.shader=load("res://land.gdshader")
		m.set_shader_parameter("stone",tex("rock_face_03_Diffuse.jpg"))
		m.set_shader_parameter("roughstone",tex("rock_face_03_nor_gl.jpg"))
		m.set_shader_parameter("moss",tex("aerial_grass_rock_Diffuse.jpg"))
		m.set_shader_parameter("dirt",tex("grass_path_3_Diffuse.jpg"))
		m.set_shader_parameter("zone",["Terrain","Range","Summit"].find(key))
	elif key=="Shoulder":
		m=solid("b2b0a9",.94,0.,true)
		m.albedo_texture=tex("grass_path_3_Diffuse.jpg")
		m.uv1_scale=Vector3(.34,.34,.34)
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	elif key=="Rail":
		m=solid("b3b2ab",.38,.71,true)
	elif key=="Bridge":m=solid("979389",.78,0.,true)
	elif key=="Vermilion":m=solid("bb311e",.38,.29,true)
	elif key=="Lake":
		m=ShaderMaterial.new()
		m.shader=load("res://lake.gdshader")
		m.set_shader_parameter("waves",tex("asphalt_02_nor_gl.jpg"))
	else:m=detail_material(key)
	materials[key]=m
	return m

func detail_material(key):
	if key=="Sign":
		var sign_mat=solid("ffffff",.49,.075,true)
		sign_mat.albedo_texture=tex("signs.png")
		sign_mat.emission_enabled=true
		sign_mat.emission=Color.WHITE
		sign_mat.emission_texture=tex("signs.png")
		sign_mat.emission_energy_multiplier=.32
		sign_mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		return sign_mat
	if key=="Steel":return solid("e4e4e4",.45,.47,true)
	if key=="Bright":
		var glow=solid("efefef",.37,.12,true)
		glow.emission_enabled=true
		glow.emission=Color("fff7ec")
		glow.emission_energy_multiplier=2.2
		return glow
	var leaves={"Pines":["needles.png",1.08,.34,.044],"Crown":["crown.png",1.30,.38,.055],"Forest":["forest.png",.81,.31,.0008],"Grass":["grass.png",1.4,.33,.041]}
	if leaves.has(key):
		var m=ShaderMaterial.new()
		m.shader=load("res://leaves.gdshader")
		m.set_shader_parameter("canopy",tex(leaves[key][0]))
		m.set_shader_parameter("gain",leaves[key][1])
		m.set_shader_parameter("threshold",leaves[key][2])
		m.set_shader_parameter("drift",leaves[key][3])
		return m
	if key=="Rock":
		var m=solid("dbdde3",.87,0.,true)
		m.albedo_texture=tex("rock_face_03_Diffuse.jpg")
		m.uv1_triplanar=true
		m.uv1_world_triplanar=true
		m.uv1_scale=Vector3(.15,.15,.15)
		return m
	if key=="Bark":
		var m=solid("a7a59b",.92,0.,true)
		m.albedo_texture=tex("fir_tree_01_bark_diff_1k.jpg")
		return m
	return solid("ffffff",.65,0.,true)

func vec_array(f:FileAccess,tp:int,n:int,sz:int):
	var data=PackedByteArray()
	data.resize(8)
	data.encode_u32(0,tp)
	data.encode_u32(4,n)
	data.append_array(f.get_buffer(n*sz))
	return bytes_to_var(data)

func load_world(name):
	var filename="res://Art/"+name+".fxx"
	if not FileAccess.file_exists(filename):return
	var f=FileAccess.open(filename,FileAccess.READ)
	var flag=f.get_buffer(4).get_string_from_ascii()
	if flag!="SAZ1":return
	var count=f.get_32()
	for it in count:
		var key=f.get_buffer(24).get_string_from_ascii()
		var num=f.get_32()
		var nidx=f.get_32()
		var inst=f.get_32()
		var far=f.get_float()
		var shadow=f.get_float()
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=vec_array(f,TYPE_PACKED_VECTOR3_ARRAY,num,12)
		a[Mesh.ARRAY_NORMAL]=vec_array(f,TYPE_PACKED_VECTOR3_ARRAY,num,12)
		a[Mesh.ARRAY_TEX_UV]=vec_array(f,TYPE_PACKED_VECTOR2_ARRAY,num,8)
		var col=vec_array(f,TYPE_PACKED_COLOR_ARRAY,num,16)
		a[Mesh.ARRAY_COLOR]=col
		a[Mesh.ARRAY_INDEX]=f.get_buffer(nidx*4).to_int32_array()
		var geom=ArrayMesh.new()
		geom.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		if geom.get_surface_count()==0:
			print("failed ",key," ",num," ",nidx)
			return
		geom.surface_set_material(0,material(key))
		var node
		if inst>0:
			var mm=MultiMesh.new()
			mm.transform_format=MultiMesh.TRANSFORM_3D
			mm.use_colors=true
			mm.mesh=geom
			mm.instance_count=inst
			mm.buffer=f.get_buffer(inst*64).to_float32_array()
			node=MultiMeshInstance3D.new()
			node.multimesh=mm
		else:
			node=MeshInstance3D.new()
			node.mesh=geom
		node.name=key+str(objects)
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if shadow>.5 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if far>0:
			node.visibility_range_end=far
			node.visibility_range_end_margin=far*.075
			all_batches.append([node,far])
		add_child(node)
		objects+=1
	f.close()
	print("World ",name," | ",count," parcels in tree at ",Time.get_ticks_msec())

func generate(track):
	tr=track
	load_world("landscape")
	load_world("landmarks")
	load_world("woodland")
	water=MeshInstance3D.new()
	add_child(water)
	water.position=Vector3(465.,0.,-142.)
	water.mesh=PlaneMesh.new()
	water.mesh.size=Vector2(1450,1750)
	water.material_override=material("Lake")
	water.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func adjust(q):
	for a in all_batches:
		a[0].visibility_range_end=a[1]*[.56,.78,1.][q]

