shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
uniform sampler2D asphalt:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D fine:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D pits:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D bump:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D dirt:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform float wet=0.17;
float sat(float a){return clamp(a,0.,1.);}
float stripe(float d,float w,float fw){return 1.-smoothstep(w-fw,w+fw,abs(d));}
float seg(float s,float period,float halfw){float f=min(3.,fwidth(s)*.56);return stripe(mod(s+period*.5,period)-period*.5,halfw,max(.022,f));}
void fragment(){
 float x=UV.x;float s=UV.y;float x1=abs(x);float dx=max(.003,fwidth(x)*.55);
 vec2 uv=UV/3.87+vec2(.21*sin(s*.077)+.53*sin(.029*s+.15),.15*sin(.034*x));
 vec3 a=texture(asphalt,uv).rgb;
 vec3 b=texture(fine,UV/vec2(8.33,9.87)+vec2(.17,.73)).rgb;
 vec3 c=texture(asphalt,UV*.0842+vec2(.72,-.33)).rgb;
 float r=texture(pits,uv).r;
 float chips=sat((a.r*.68+b.r*.18+c.r*.14)*7.5);
 float dark=clamp((b.r-.07)*3.3+.8,.5,1.37);
 vec3 base=(a*.47+c*.17+.185*b)*vec3(.62,.683,.763)*dark;
 base+=vec3(.005,.005,.007);
 float trackpos=x1-2.74+sin(s*.030)*.13+.087*sin(s*.097);
 float tracks=exp(-pow((abs(trackpos)-.94)/.54,2.))*.28+exp(-pow((abs(trackpos)-.94)/.246,2.))*.074;
 float wear=tracks*smoothstep(.02,.35,b.r+.14);
 float outside=smoothstep(4.76,6.59,x1);
 base*=1.-wear+.125*outside;
 float grit=smoothstep(5.97,6.69,x1+c.r*.65);
 base=mix(base,texture(dirt,UV*.419).rgb*.58,grit);
 float patch=smoothstep(.21,.35,b.r+.1*c.r)*.115;
 base*=1.-patch;
 // interrupted center, paired shoulder marks, short raised warning paint
 float edge=stripe(x1-5.82,.085,dx);
 float dashed=stripe(x,.083,dx)*seg(s+2.0,10.,2.95);
 float small=stripe(x1-6.101,.105,dx)*seg(s,1.0,.16);
 float side=stripe(x1-5.46,.067,dx)*seg(s,.69,.18)*smoothstep(.4,.8,.5+.5*sin(s*.026));
 float line=max(max(edge,dashed),max(small*.61,side*.72));
 float start=stripe(s-26.,.12,max(.005,.53*fwidth(s)));
 float grid=seg(s-11.,12.,.062)*stripe(abs(x)-2.48,1.34,dx)*(1.-smoothstep(16.,20.,s));
 float squares=stripe(s-25.,.63,max(.004,.5*fwidth(s)))*step(1.,mod(floor((x+.5)/.417)+floor((s-24.37)/.417),2.));
 line=max(line,max(start,max(squares,grid)));
 float paint=sat(line*(.5+.64*chips)*smoothstep(.005,.072,a.r+.013));
 base=mix(base,vec3(.64,.64,.592)*(.78+.22*chips),paint);
 float center=stripe(x,.052,dx)*seg(s-5.,10.,.085);
 base=mix(base,vec3(.79,.49,.13),center);
 // brake and lock-up streaks, staggered along the lap
 float y=mod(s+21.,183.);
 float linepos=2.31*sin(floor((s+21.)/183.)*41.)+sin(.037*y+.78)*1.4-.3;
 float skid=(1.-smoothstep(.049,.144,abs(abs(x-linepos)-.79)))*smoothstep(0.,3.,y)*(1.-smoothstep(14.,34.,y));
 base*=1.-skid*sat(chips*1.4)*.51;
 vec3 N=normalize(NORMAL);
 vec3 P1=dFdx(VERTEX);vec3 P2=dFdy(VERTEX);
 vec2 dx1=dFdx(uv);vec2 dy1=dFdy(uv);
 vec3 T=normalize(P1*dy1.y-P2*dx1.y);
 vec3 B=normalize(P2*dx1.x-P1*dy1.x);
 vec3 nr=texture(bump,uv).xyz*2.-1.;
 NORMAL=normalize(N+(T*nr.x+B*nr.y)*.44);
 float pool=smoothstep(.46,.96,wet)*smoothstep(.035,.154,b.r*.89+c.r*.19+smoothstep(3.55,6.65,x1)*.053);
 NORMAL=normalize(mix(NORMAL,N,pool*.83));
 ALBEDO=base*(1.-.41*wet-.25*pool);
 ROUGHNESS=clamp(.42+.40*r-.26*wet-.14*wear-.06*paint+.032*outside,.31,.94);
 ROUGHNESS=mix(ROUGHNESS,.098+nr.r*.03,pool);
 SPECULAR=.34+wet*.24+pool*.19;
 METALLIC=.018;
}
