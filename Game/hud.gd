extends Control

var game
var plain
var bold
var fast
var digi
var black
var ui_scale=1.
var origin=Vector2.ZERO
const WHITE=Color("fafbfa")
const SUB=Color("ccd2d5")
const RED=Color("ff432c")
const ORANGE=Color("ffac41")
const CYAN=Color("57efd0")
const DARK=Color("0d141b")
var route=PackedVector2Array()
var hitboxes={}
var gauge=[]
var clock_cache={}
var background_tex
var gradients={}
var smallcap

func font0(names:Array,weight=500,italic=false):
	var f=SystemFont.new()
	f.font_names=PackedStringArray(names)
	f.font_weight=weight
	f.font_italic=italic
	f.antialiasing=TextServer.FONT_ANTIALIASING_GRAY
	f.subpixel_positioning=TextServer.SUBPIXEL_POSITIONING_AUTO
	f.generate_mipmaps=true
	return f

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	plain=font0(["Microsoft YaHei UI","Microsoft YaHei","DengXian","Arial"],400)
	bold=font0(["Microsoft YaHei UI","Microsoft YaHei","DengXian","Arial"],700)
	smallcap=font0(["Bahnschrift","Arial"],600)
	fast=font0(["Arial","Segoe UI"],900,true)
	digi=font0(["Bahnschrift","Arial"],700)
	black=font0(["Arial Black","Arial"],900,true)
	for v in game.tr.trace:route.append(map_to(v))

func map_to(v:Vector2):return Vector2(160.,886.)+(v-Vector2(447,-122))*.166
func clock_text(t,full=true):
	var ms=roundi(t*1000.)
	var m=floori(ms/60000.)
	var sec=floori(ms/1000.)%60
	var milli=ms%1000
	if full:return "%02d:%02d.%03d"%[m,sec,milli]
	return "%02d:%02d"%[m,sec]

func text_at(s,x,y,sz,c=WHITE,f=null,al=0,shadow=0.0):
	if f==null:f=plain
	s=str(s)
	if al!=0:x-=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x*al
	var pt=Vector2(roundf(x),roundf(y))
	if shadow>0.:
		draw_string_outline(f,pt+Vector2(1,2),s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,4,Color(0,0,0,shadow*.43))
		draw_string(f,pt+Vector2(1,3),s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,Color(0,0,0,shadow))
	draw_string(f,pt,s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,c)
func line(x,y,x2,y2,c,w=1.):draw_line(Vector2(x,y),Vector2(x2,y2),c,w,true)
func block(x,y,w,h,c):draw_rect(Rect2(x,y,w,h),c)
func slant(x,y,w,h,c,k=12):
	draw_colored_polygon(PackedVector2Array([Vector2(x+k,y),Vector2(x+w+k,y),Vector2(x+w,y+h),Vector2(x,y+h)]),c)
func shade(x,y,w,h,start,end,vertical=false):
	var key=str([start,end,vertical])
	if not gradients.has(key):
		var tex=GradientTexture2D.new()
		tex.width=8 if vertical else 256
		tex.height=256 if vertical else 8
		tex.fill_to=Vector2.DOWN if vertical else Vector2.RIGHT
		var grad=Gradient.new()
		grad.set_color(0,start)
		grad.set_color(1,end)
		tex.gradient=grad
		gradients[key]=tex
	draw_texture_rect(gradients[key],Rect2(x,y,w,h),false)

func keycap(s,x,y,c=WHITE,w=0.):
	if w<=0.:w=maxf(31.,smallcap.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+16.)
	draw_rect(Rect2(x,y-23,w,31),Color(c,.86),false,1.5,true)
	text_at(s,x+w*.5,y,17,c,smallcap,.5)
	return w

func action(key,label,x,y):
	var w=keycap(key,x,y)
	text_at(label,x+w+11,y+1,19,WHITE,plain)
func brand(x,y,minimal=false):
	for j in 3:slant(x+j*15,y-27,10,27,RED,14)
	text_at("SAZANAMI",x+67,y,27,WHITE,black,0,.25)
	if not minimal:
		line(x+255,y-23,x+255,y+2,Color(1,1,1,.43),2)
		text_at("涟 湖",x+280,y,23,WHITE,bold)
func button_box(label,x,y,w,id,accent=RED):
	hitboxes[id]=Rect2(x,y,w,65.)
	var hovered=hitboxes[id].has_point((get_local_mouse_position()-origin)/ui_scale)
	slant(x,y,w,65,accent.lightened(.13) if hovered else accent,14)
	text_at(label,x+36,y+43,26,WHITE,bold)
	line(x+w-39,y+24,x+w-30,y+33,WHITE,3.)
	line(x+w-30,y+33,x+w-39,y+42,WHITE,3.)

func menu():
	shade(0,0,1005,1080,Color(.012,.023,.038,.91),Color(.012,.023,.038,0))
	shade(0,792,1920,288,Color(.012,.023,.038,0),Color(.008,.013,.021,.83),true)
	shade(0,0,1920,158,Color(.012,.023,.038,.27),Color(.012,.023,.038,0),true)
	brand(87,89)
	text_at("01   /   湖岸公路",1829,84,22,WHITE,bold,1.,.6)
	var accent=Color("ff8e28") if game.car_id else RED
	slant(86,153,503,77,Color(.018,.029,.039,.82),12)
	for i in 2:
		var px=98+188*i
		if game.car_id==i:slant(px,161,179,61,accent,10)
		text_at(game.MODELS[i],px+94,202,29,WHITE if game.car_id==i else SUB,fast,.5,.29)
		hitboxes["car"+str(i)]=Rect2(px,157,183,69)
	keycap("V",483,201,WHITE)
	text_at("换车",529,202,20,WHITE,bold)
	hitboxes["swap"]=Rect2(474,158,116,72)
	text_at(game.MAKES[game.car_id],88,321,34,WHITE,fast,0,.34)
	text_at(game.MODELS[game.car_id],76,447,136,WHITE,black,0,.25)
	slant(90,472,73,5,accent,3)
	text_at("3.8 L    /    V8 TWIN TURBO   +   IPAS     /    7 SPEED" if game.car_id else "6.3 L    /    V12   +   HY-KERS     /    7 SPEED",88,523,21,Color("e0e2e6"),smallcap)
	var colors=game.paints()
	for i in colors.size():
		var x=90+i*47
		slant(x,558,33,14,Color(colors[i]),5)
		if i==game.palette:line(x-2,579,x+34,579,WHITE,3.)
		hitboxes["paint"+str(i)]=Rect2(x-4,548,45,40)
	keycap("X",349,574,Color("d9dde0"))
	text_at("车漆",395,575,18,SUB,plain)
	var modes=game.MODES
	for i in modes.size():
		var x=90+i*158
		text_at(modes[i],x,728,26,WHITE if game.mode==i else Color("aeb6be"),bold)
		if game.mode==i:block(x,745,108,4,RED)
		hitboxes["mode"+str(i)]=Rect2(x-9,687,139,66)
	keycap("A / D",541,723,Color("c9cdd1"))
	var detail=["3.93 公里    ·    4 车    ·    "+game.LEVELS[game.diff]+"    ↑↓","3.93 公里    ·    影子车 "+("开" if game.ghost_visible else "关")+"    ↑↓","无限圈    ·    无对手    ·    单圈计时"][game.mode]
	text_at(detail,90,798,21,Color("eceff1"),plain)
	button_box("开始驾驶",87,838,268,"begin",accent)
	keycap("ENTER",396,877)
	if game.best>0.:
		text_at("个人最佳   "+clock_text(game.best),90,948,22,WHITE,bold)
	action("F1","操作",89,1014)
	action("P","拍照",246,1014)
	action("G",["流畅","均衡","高画质"][game.quality],390,1014)
	action("M","音乐 "+("开" if game.audio.music else "关"),566,1014)
	action("L",game.CONDITIONS[game.current_season],775,1014)
	action("ESC","退出",1668,1014)
	button_box("F5   影子挑战",1151,835,296,"duel",Color("007769"))
	button_box("F6   观看跑圈",1486,835,310,"race",Color("20313f"))
	text_at("FXX K   /   01:05.242    ·    120 Hz",1157,941,21,CYAN,bold,0,.76)
	hitboxes["light"]=Rect2(768,973,136,68)
	hitboxes["help"]=Rect2(75,978,146,56)
	hitboxes["photo"]=Rect2(236,978,141,56)
	hitboxes["exit"]=Rect2(1650,978,180,56)

func minimap():
	var a=map_to(game.tr.screen_point(game.d.s))
	draw_polyline(route,Color(.01,.02,.03,.63),12.,true)
	draw_polyline(route,Color(1,1,1,.73),5.3,true)
	var start=map_to(game.tr.screen_point(26.))
	line(start.x-9,start.y,start.x+9,start.y,Color.BLACK,8.)
	for i in 4:block(start.x-9+i*5,start.y-3,4,6,WHITE if i%2==0 else RED)
	if game.mode==0:
		for o in game.rivals:
			var pt=map_to(game.tr.screen_point(o.s))
			draw_circle(pt,6.5,DARK)
			draw_circle(pt,4.5,ORANGE)
	var f=game.tr.screen_point(game.d.s+7.)-game.tr.screen_point(game.d.s)
	var r=Vector2(-f.y,f.x).normalized();f=f.normalized()
	for w in [1.33,1.]:
		draw_colored_polygon(PackedVector2Array([a+f*14*w,a-f*11*w+r*10*w,a-f*6*w,a-f*11*w-r*10*w]),DARK if w>1 else RED)
	var zone="涟湖西岸"
	var ss=fposmod(game.d.s,game.tr.length)
	if ss>2960 and ss<3490:zone="涟湖大桥"
	elif ss>=3490:zone="西岸直道"
	elif ss>2060:zone="东岸长弯"
	elif ss>1400:zone="山口下坡"
	elif ss>465:zone="枫林山道"
	text_at(zone,157,1041,20,WHITE,bold,.5,.69)

func tachometer():
	var p=Vector2(1702,888)
	var d=game.d
	var start=deg_to_rad(148)
	var span=deg_to_rad(244)
	var fraction=clampf(d.rpm/(8500. if game.car_id else 9500.),0.,1.)
	draw_arc(p,157.,start,start+span,96,Color(.032,.047,.055,.51),15.,true)
	draw_arc(p,157.,start,start+span,96,Color(1,1,1,.25),7.,true)
	draw_arc(p,157.,start+.85*span,start+span,22,Color(1,.175,.085,.75),8.,true)
	draw_arc(p,157.,start,start+span*fraction,75,RED if fraction>.89 else WHITE,8.,true)
	for k in range(20):
		var v=Vector2.from_angle(start+span*k/19.)
		draw_line(p+v*144,p+v*(132 if k%2==0 else 139),Color(WHITE if k<16 else RED,.93),2.,true)
	var kph=roundi(absf(d.v)*3.6)
	text_at("%03d"%kph,p.x-2,p.y+32,102,WHITE,fast,.5,.75)
	text_at("KM/H",p.x,p.y+65,20,WHITE,smallcap,.5,.65)
	var box_color=RED if fraction>.845 else Color("efefed")
	slant(p.x-27,p.y-97,46,37,box_color,8.)
	text_at(("R" if d.gear<0 else str(d.gear)),p.x,p.y-68,30,DARK if fraction<=.845 else WHITE,fast,.5)
	text_at("IPAS" if game.car_id else "KERS",p.x-113,p.y+108,18,CYAN if d.deploy else WHITE,smallcap,0,.75)
	for i in range(12):
		slant(p.x-50+i*13,p.y+94,10,13,CYAN if (i+.5)/12<d.kers else Color(1,1,1,.26),3.)
	if game.car_id:
		var label="AIRBRAKE" if game.hero.airbrake else ("DRS" if d.drs else ("AERO" if game.hero.wing_amount>.80 else "P1"))
		slant(1630,639,137,41,Color(.01,.02,.03,.69),10)
		text_at(label,1704,668,22,ORANGE if game.hero.airbrake else CYAN,fast,.5,.44)
	if d.deploy:text_at("DEPLOY",p.x,p.y+139,17,CYAN,fast,.5,.55)
func road_info():
	var d=game.d
	var bottom=Color(.012,.022,.035,.48)
	shade(0,0,1920,215,Color(.005,.009,.014,.49),Color(.02,.025,.035,0),true)
	shade(0,742,1920,338,Color(.014,.022,.036,0),bottom,true)
	shade(0,0,451,228,Color(.008,.015,.022,.31),Color(.012,.016,.023,0))
	shade(1370,665,550,415,Color(.005,.008,.013,0),Color(.005,.01,.014,.28))
	var m=game.mode
	var dist=clampf((d.s-(game.lap-1)*game.tr.length-26.)/game.tr.length,0.,1.)
	if m==0:
		text_at(str(game.rank),61,134,87,WHITE,black,0,.55)
		text_at("/ 4",148,131,34,SUB,fast,0,.52)
		text_at("名次",77,54,20,WHITE,bold,0,.66)
	else:
		text_at("圈数" if m==2 else "计时赛",68,54,20,WHITE,bold,0,.59)
		text_at("%02d"%game.lap,62,133,76,WHITE,fast,0,.66)
	line(225,50,225,140,Color(WHITE,.48),1.6)
	text_at("环湖进度",256,72,21,WHITE,bold,0,.6)
	text_at("%d%%"%floori(dist*100.),256,122,38,WHITE,fast,0,.52)
	slant(258,139,208,5,Color(1,1,1,.32),2)
	if dist>.002:slant(258,139,208*dist,5,RED,2)
	text_at(clock_text(game.race_clock-game.lap_origin),1845,84,43,WHITE,digi,1.,.65)
	if game.mode==1 and game.best_path.size()>0:
		text_at(("%+.2f"%game.delta_time)+"  s",1844,125,25,CYAN if game.delta_time<=0 else ORANGE,digi,1.,.6)
	elif game.best>0.:text_at("最佳    "+clock_text(game.best),1845,126,21,WHITE,bold,1.,.6)
	else:text_at(game.MODELS[game.car_id]+"    /    "+game.MODES[m],1845,126,21,WHITE,bold,1.,.63)
	minimap()
	if game.camera.rig!=3:tachometer()
	elif game.d.deploy:text_at(("IPAS    %d%%" if game.car_id else "KERS    %d%%")%roundi(game.d.kers*100),1823,982,24,CYAN,digi,1.,.66)
	if game.state==game.LIGHTS:
		var light=ceili(game.countdown)
		for j in range(3):
			var p=Vector2(906+j*54,251)
			draw_circle(p,20,Color(.01,.016,.02,.71))
			draw_circle(p,13,RED if j<4-light else Color(.35,.38,.4,.71))
		text_at(str(light),960,204,104,WHITE,fast,.5,.55)
		if game.controller>=0:hint_text("RT  油门      LT  刹车      左摇杆  转向      RB  电能")
		else:hint_text("W  加速      S  刹车      A / D  转向      Shift  电能")
	elif game.stage_clock<.74 and m!=2:
		text_at("GO",960,211,93,WHITE,black,.5,.55)
	elif game.ann_timer>0.:
		text_at(game.announcement,960,189,32,WHITE,bold,.5,.74)
	else:navigator()
	if game.stage_clock<8. and game.state==game.RUN:
		hint_text("C  换视角      空格  手刹      R  回正      Esc  暂停")
	elif game.state==game.RUN and game.stage_clock>=8. and d.v<.4:hint_text("W  加速      S  倒车      R  回正")
	if game.auto_show:text_at("驾驶演示",960,76,24,WHITE,bold,.5,.7)

func hint_text(s):
	var w=plain.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,20).x+65
	slant(960.-w*.5,978,w,50,Color(.012,.018,.024,.56),9)
	text_at(s,965,1011,20,WHITE,plain,.5,.43)
func navigator():
	var d=game.d
	var max_v=game.tr.limit(d.s+8,false)
	var urgent=d.v>max_v+2.3
	var max_k=0.
	var dist=0.
	for j in range(3,33):
		var k=game.tr.curve(d.s+j*6.)
		if absf(k)>absf(max_k):max_k=k;dist=j*6.
	var meters=game.end_s+(game.lap-1)*game.tr.length-d.s
	if meters<175. and game.mode!=2:
		text_at("终点   %d m"%maxi(0,roundi(meters)),960,93,28,WHITE,bold,.5,.7)
		return
	if absf(max_k)<.00485:return
	var safe=sqrt(11.35/maxf(.0001,absf(max_k)-.00033))*3.6
	if dist>maxf(85.,d.v*3.15):return
	var clr=RED if urgent else WHITE
	var sg=1 if max_k>0 else -1
	slant(824,44,267,61,Color(.012,.021,.03,.61),10.)
	if urgent:slant(824,44,7,61,RED,10.)
	var p=Vector2(871,74)
	var h=Vector2(sg*17,0)
	draw_polyline(PackedVector2Array([p-h*.64+Vector2(0,15),p-h*.64+Vector2(0,1),p+Vector2(0,-6),p+h+Vector2(0,-6)]),clr,4.,true)
	for dy in [-9,9]:draw_line(p+h+Vector2(0,-6),p+h*.47+Vector2(0,-6+dy),clr,3.5,true)
	text_at("刹车" if urgent else ("右弯" if sg>0 else "左弯"),911,83,23,clr,bold)
	text_at(str(roundi(safe/5.)*5),1010,85,30,WHITE,digi,.5)
	text_at("km/h",1074,83,16,SUB,smallcap,1.)
func panel(title,subtitle):
	shade(0,0,1920,1080,Color(.007,.014,.024,.94),Color(.008,.012,.016,.13))
	brand(86,88)
	slant(92,287,74,6,RED,3)
	text_at(title,86,405,81,WHITE,bold)
	text_at(subtitle,91,465,25,SUB,plain)
func pause_screen():
	panel("比赛暂停" if game.mode!=2 else "已暂停",game.MODES[game.mode]+"    /    "+clock_text(game.race_clock-game.lap_origin))
	button_box("继续驾驶",86,562,284,"resume")
	action("ESC","继续",430,602)
	action("TAB","重新开始",92,706)
	action("Q","返回主菜单",92,774)
	action("P","拍照模式",92,842)
	action("F1","全部操作",92,910)
	hitboxes["retry"]=Rect2(80,661,278,60)
	hitboxes["home"]=Rect2(80,732,278,60)
	hitboxes["photo"]=Rect2(80,801,278,60)
	hitboxes["help"]=Rect2(80,870,278,60)
func results():
	shade(0,0,1080,1080,Color(.008,.014,.021,.93),Color(.008,.014,.021,0.))
	brand(86,89)
	var heading="计时完成" if game.mode==1 else (["夺得冠军","第二名","第三名","第四名"][clampi(game.final_rank-1,0,3)])
	text_at("涟湖环线    /    "+game.MODES[game.mode],90,289,25,SUB,bold)
	text_at(heading,80,395,85,WHITE,bold)
	text_at(clock_text(game.total_lap),84,498,69,WHITE,fast)
	if game.new_best:
		slant(94,536,159,40,RED,9)
		text_at("个人新纪录",112,564,23,WHITE,bold)
	else:text_at("个人最佳     "+clock_text(game.best),93,565,24,WHITE,bold)
	text_at("最高时速",91,661,22,SUB,plain)
	text_at("%d km/h"%roundi(game.d.top_speed*3.6),335,661,26,WHITE,digi,1.)
	text_at("护栏碰撞",91,711,22,SUB,plain)
	text_at(str(game.d.wall_count),335,711,26,WHITE,digi,1.)
	button_box("再跑一圈",86,820,271,"retry")
	action("ENTER","重试",425,861)
	action("ESC","返回主菜单",93,973)
	hitboxes["home"]=Rect2(81,932,295,64)
func help_panel():
	block(-300,-300,2700,1900,Color(.009,.018,.029,.84))
	brand(340,188)
	text_at("驾驶操作",340,282,51,WHITE,bold)
	line(342,324,1579,324,Color(WHITE,.28),1.5)
	var controls=[["W / ↑","油门"],["S / ↓","刹车，停稳后倒车"],["A / D","转向"],["Space","手刹 / 滑移"],["Shift","释放电能，刹车回充"],["R","回正到路面中央"],["T","转向辅助   "+("开" if game.assist else "关")],["Tab","重新发车"],["C / Q","切换视角 / 按住回望"],["P","拍照模式，拖动旋转、滚轮变焦"],["F12 / F4","保存照片 / 打开相册"],["H / F3","隐藏界面 / 帧率"],["G / M","画质 / 音乐"],["F11 / B","全屏或窗口 / 动态模糊"],["Esc","暂停或返回"],["V / X / L","切换车辆 / 车漆 / 光照时段"]]
	for i in controls.size():
		var x=343+646*floori(i/8.)
		var y=381+62*(i%8)
		keycap(controls[i][0],x,y,WHITE,118)
		text_at(controls[i][1],x+149,y+1,23,WHITE,plain)
	text_at("手柄    RT 油门    LT 刹车    左摇杆转向    RB 电能    A 手刹    X 切换视角    Y 回正",342,910,21,SUB,plain)
	action("ESC","返回",1408,961)
	hitboxes["close"]=Rect2(1388,917,190,70)
func click(pt):
	pt=(pt-origin)/ui_scale
	if game.show_help:game.show_help=false;return
	for id in hitboxes:
		if not hitboxes[id].has_point(pt):continue
		match id:
			"begin","retry":game.begin()
			"car0":game.select_car(0)
			"car1":game.select_car(1)
			"swap":game.select_car(game.car_id+1)
			"duel":game.open_run("challenge")
			"race":game.open_run("race")
			"resume":game.pause_game()
			"home":game.go_home()
			"photo":game.photo()
			"help":game.show_help=true
			"light":game.set_light((game.current_season+1)%3)
			"exit":get_tree().quit()
			_:
				if id.begins_with("paint"):game.set_color(int(id.right(1)))
				if id.begins_with("mode"):game.mode=int(id.right(1));game.get_record()
		return
func _draw():
	if not game or not game.tr:return
	hitboxes.clear()
	ui_scale=minf(size.x/1920.,size.y/1080.)
	origin=(size-Vector2(1920,1080)*ui_scale)*.5
	draw_set_transform(origin,0.,Vector2.ONE*ui_scale)
	if game.screenshot_wait:return
	if not game.show_help and (game.hud_on or game.state in [game.PAUSED,game.FINISH,game.HOME]):
		match game.state:
			0:menu()
			1,2:road_info()
			3:pause_screen()
			4:results()
			5:hint_text("拖动  环绕      滚轮  变焦      F12  保存照片      H  隐藏      P  返回")
	if game.show_help:help_panel()
	if game.toast_timer>0.:
		var s=game.toast
		var w=bold.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,22).x+60
		slant(960.-w*.5,854,w,52,Color(.012,.018,.023,.76),9)
		text_at(s,966,888,22,WHITE,bold,.5)
	if game.telemetry:
		text_at("%d FPS     %d draw     %.1f ms"%[Engine.get_frames_per_second(),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),1000./maxf(1.,Engine.get_frames_per_second())],1822,1045,17,CYAN,digi,1.,.8)

