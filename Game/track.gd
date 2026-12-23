extends RefCounted
var count:int
var length:float
var inv:float
var data:PackedFloat32Array
var trace=PackedVector2Array()
var speed_curve=PackedFloat32Array()
var speed_easy=PackedFloat32Array()

func _init():
	var f=FileAccess.open("res://Art/ribbon.fxx",FileAccess.READ)
	count=f.get_32()
	length=f.get_float()
	inv=count/length
	data=f.get_buffer(count*44).to_float32_array()
	f.close()
	for i in count:
		var j=i*11
		if i%8==0:trace.append(Vector2(data[j],data[j+2]))
		var c=absf(data[j+10])
		speed_curve.append(clampf(sqrt(14.3/maxf(c-.00069,.0001)),22.0,88.))
		speed_easy.append(clampf(sqrt(11.0/maxf(c-.00033,.0001)),21.,79.))
	trace.append(trace[0])
	for i in range(count*2-1,-1,-1):
		var a=i%count
		var b=(i+1)%count
		speed_curve[a]=minf(speed_curve[a],sqrt(speed_curve[b]*speed_curve[b]+2*11.9/inv))
		speed_easy[a]=minf(speed_easy[a],sqrt(speed_easy[b]*speed_easy[b]+2*9.1/inv))

func sample(s:float)->Array:
	var t=fposmod(s,length)*inv
	var i=floori(t)%count
	var a=i*11
	var b=(i+1)%count*11
	var w=t-floorf(t)
	var p=Vector3(lerpf(data[a],data[b],w),lerpf(data[a+1],data[b+1],w),lerpf(data[a+2],data[b+2],w))
	var front=Vector3(lerpf(data[a+3],data[b+3],w),lerpf(data[a+4],data[b+4],w),lerpf(data[a+5],data[b+5],w)).normalized()
	var right=Vector3(-front.z,lerpf(data[a+9],data[b+9],w),front.x).normalized()
	var up=right.cross(front).normalized()
	right=front.cross(up).normalized()
	return [p,front,right,up,lerpf(data[a+10],data[b+10],w)]

func place(s:float,x=0.,h=0.,yaw=0.)->Transform3D:
	var a=sample(s)
	var b=Basis(a[2],a[3],-a[1]).rotated(a[3],-yaw)
	return Transform3D(b,a[0]+a[2]*x+a[3]*(h+.009))

func pos(s:float,x=0.,h=0.)->Vector3:
	var a=sample(s)
	return a[0]+a[2]*x+a[3]*h

func curve(s:float)->float:
	return data[(floori(fposmod(s,length)*inv)%count)*11+10]

func limit(s:float,smart=true)->float:
	var i=floori(fposmod(s,length)*inv)%count
	return speed_curve[i] if smart else speed_easy[i]

func screen_point(s:float):
	var a=pos(s)
	return Vector2(a.x,a.z)

