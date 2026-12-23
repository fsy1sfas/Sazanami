shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
uniform sampler2D waves:repeat_enable,filter_linear_mipmap_anisotropic;
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 uv=wp.xz;
 vec2 v=texture(waves,uv/vec2(17.,34.)+TIME*vec2(.006,.0037)).rg-.5;
 v+=texture(waves,uv/vec2(48.,26.)-TIME*vec2(.003,.0051)).gr-.5;
 vec3 n=normalize(vec3(v.x*.32,1.,v.y*.49));
 NORMAL=normalize(mat3(VIEW_MATRIX)*n);
 float d=abs(dot(NORMAL,VIEW));
 ALBEDO=mix(vec3(.037,.139,.172),vec3(.012,.072,.086),d);
 ROUGHNESS=.29;
 RADIANCE=vec4(.095,.176,.24,.79);
 SPECULAR=.25;
 METALLIC=.78;
}
