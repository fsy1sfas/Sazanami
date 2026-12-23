shader_type spatial;
render_mode cull_disabled;
varying vec3 local;
varying vec3 orig_n;
void vertex(){local=VERTEX;orig_n=NORMAL;}
void fragment(){
 vec3 a=abs(orig_n);
 vec2 uv=(a.z>=max(a.x,a.y))?local.xy:((a.x>=a.y)?local.zy:local.xz);
 uv=mat2(vec2(.79,-.61),vec2(.61,.79))*uv*384.;
 float odd=mod(floor(uv.x)+floor(uv.y),2.);
 float h=cos(6.283*(odd<1.?uv.x:uv.y))*.5+.5;
 float weight=1.-smoothstep(.15,1.9,length(fwidth(uv)));
 float coeff=mix(.5,.71*h+odd*.29,weight);
 ALBEDO=mix(vec3(.009,.011,.014),vec3(.046,.048,.055),coeff);
 METALLIC=.56;
 ROUGHNESS=.245+coeff*.13;
 CLEARCOAT=.48;
 CLEARCOAT_ROUGHNESS=.21;
}
