shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
void fragment(){
 vec2 p=abs(UV-.5)*2.;
 float d=length(max(p-vec2(.50,.56),0.)*vec2(2.1,2.5));
 float tires=length((abs(p-vec2(.59,.452)))*vec2(6.,8.));
 ALBEDO=vec3(.001,.002,.003);
 ALPHA=max(.81*(1.-smoothstep(.08,1.,d)),.91*(1.-smoothstep(.22,1.,tires)));
}
