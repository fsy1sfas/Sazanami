shader_type spatial;
render_mode cull_disabled;
uniform sampler2D stone:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D roughstone:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D moss:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D dirt:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform int zone;
varying vec3 world;
varying vec3 n;
void vertex(){world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;n=NORMAL;}
void fragment(){
 vec3 blend=pow(abs(n),vec3(4.0));blend/=max(.001,dot(blend,vec3(1.0)));
 vec2 u=world.xz;
 vec3 r=texture(stone,world.zy/11.2).rgb*blend.x+texture(stone,u/14.).rgb*blend.y+texture(stone,world.xy/10.5).rgb*blend.z;
 vec3 grass=texture(moss,u/16.).rgb;
 vec3 db=texture(dirt,u/5.5).rgb;
 float slope=1.-abs(n.y);
 float fade=smoothstep(38.,235.,length(VERTEX));
 vec3 color;
 if(zone==0){
    float stone_mix=smoothstep(.061,.35,slope+(grass.r-.2)*.44+(COLOR.r-.5)*.27);
    vec3 tint=mix(vec3(.42,.54,.32),vec3(.77,.7,.39),COLOR.r);
    color=mix(grass*tint+db*.074, r*vec3(.69,.78,.9)*(.71+COLOR.r*.61),stone_mix);
    color=mix(db*.77,color,smoothstep(.188,.304,COLOR.g));
    color=mix(color,vec3(.09,.145,.079),fade*.38);
    color=mix(color,r*.57,1.-smoothstep(.14,1.68,world.y));
    color*=.71+.31*smoothstep(.08,.88,world.y);
 }else if(zone==1){
    color=mix(vec3(.025,.063,.048),vec3(.091,.148,.098),COLOR.r);
    color*=.79+grass.g*1.38;
    color=mix(color,r*vec3(.52,.58,.62),smoothstep(.088,.34,slope));
    color=mix(color,vec3(.40,.47,.52),smoothstep(360.,535.,world.y)*.61);
 }else{
    float snow=smoothstep(.22,.82,COLOR.r+(grass.g-.225)*.46+.24*(COLOR.g-.55)-.95*slope);
    color=mix(vec3(.115,.16,.185)*(.51+COLOR.g*1.36),vec3(.82,.87,.951)*(.82+COLOR.g*.32),snow);
    color=mix(color,color*r*3.1,.27);
 }
 ALBEDO=color;
 ROUGHNESS=.885;
 SPECULAR=.19;
}
