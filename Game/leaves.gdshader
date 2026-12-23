shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform sampler2D canopy:source_color, filter_linear_mipmap,repeat_disable;
uniform float gain=1.;
uniform float threshold=.38;
uniform float drift=.038;
varying vec3 face_normal;
void vertex(){
 vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 float sway=sin(TIME*1.17+p.z*.68+p.x*.38+p.y*.51);
 VERTEX.x+=drift*(1.-UV.y)*sway;
 face_normal=normalize(mat3(VIEW_MATRIX)*MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
 vec4 tex=texture(canopy,UV);
 ALPHA=tex.a;
 ALPHA_SCISSOR_THRESHOLD=threshold;
 ALPHA_ANTIALIASING_EDGE=threshold*.65;
 ALBEDO=tex.rgb*COLOR.rgb*gain;
 NORMAL=normalize(face_normal);
 ROUGHNESS=.97;
 BACKLIGHT=tex.rgb*COLOR.rgb*.38;
}
