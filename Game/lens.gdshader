shader_type canvas_item;
render_mode unshaded;
uniform sampler2D frame:hint_screen_texture,repeat_disable,filter_linear;
uniform float speed=0.;
uniform float boost=0.;
uniform float cockpit=0.;
uniform float style=0.;
uniform float effect=1.;
uniform float turn=0.;
void fragment(){
 vec2 uv=SCREEN_UV;
 vec2 center=vec2(.5+turn*.035,.416);
 vec2 off=uv-center;
 vec3 col=textureLod(frame,uv,0.).rgb;
 float radius=length(off*vec2(1.34,1.));
 float outside=smoothstep(.185,.565,radius);
 float mask=1.-(1.-smoothstep(.14,.24,abs(off.x)))*smoothstep(.01,.23,off.y);
 float edge=mix(outside*mask,outside*(1.-smoothstep(.42,.66,uv.y)),cockpit);
 float strength=effect*edge*(speed*speed*.034+boost*.011);
 if(strength>.00045){
   vec2 motion=off*strength;
   vec3 s=col*1.5;
   for(int i=0;i<8;i++){
      float v=(float(i)-3.5)/7.;
      s+=textureLod(frame,uv+motion*v,0.).rgb;
   }
   col=s/9.5;
 }
 vec2 dc=uv-.5;
 float vig=dot(dc,dc);
 col*=1.-.29*vig*vig-.038*vig;
 if(style>.5&&style<1.5){
  col=mix(col,vec3(.985, .982,.98)*col+vec3(.017,.006,.002),.68);
  col+=vec3(-.013,.008,.025)*(1.-smoothstep(.05,.42,col.g));
 }
 if(style>1.5)col=col*vec3(.973,1.002,1.018);
 COLOR=vec4(col,1.);
}
