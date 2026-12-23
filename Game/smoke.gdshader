shader_type spatial;
render_mode unshaded,blend_mix,depth_draw_never,cull_disabled;
void vertex(){
 MODELVIEW_MATRIX=VIEW_MATRIX*mat4(vec4(INV_VIEW_MATRIX[0].xyz*length(MODEL_MATRIX[0].xyz),0.),vec4(INV_VIEW_MATRIX[1].xyz*length(MODEL_MATRIX[1].xyz),0.),INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
}
void fragment(){
 ALBEDO=COLOR.rgb;
 ALPHA=COLOR.a*pow(1.-smoothstep(.01,.50,length(UV-vec2(.5))),2.);
}
