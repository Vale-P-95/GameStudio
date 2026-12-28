shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled;
#include "res://common.gdshaderinc"
uniform float front = 6.0; uniform float slope=0.055; uniform float t=0.0;
varying vec3 at;
void vertex(){ at=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; float d=at.z-edge(at.x,front);
 VERTEX.y = -slope*edge(at.x,front) + 0.005 + clamp(d,0.0,0.4)*0.004; }
float wav(vec2 p){ return noise(p*4.0+vec2(t*0.7,-t*1.1))*0.6+noise(p*11.0+vec2(-t*1.3,-t*0.9))*0.3+noise(p*27.0+vec2(t,t))*0.1; }
void fragment(){
 vec2 p=at.xz; float d=p.y-edge(p.x,front);
 if(d<0.0) discard;
 float e=0.02; vec2 g=vec2(wav(p+vec2(e,0))-wav(p-vec2(e,0)), wav(p+vec2(0,e))-wav(p-vec2(0,e)))/(2.0*e);
 float amp = 0.012 + 0.03*smoothstep(0.0,1.2,d);
 vec3 nw=normalize(vec3(-g.x*amp,1.0,-g.y*amp));
 float hem = 1.0-smoothstep(0.02,0.24,d);
 float lace = noise(p*13.0+vec2(0.0,t*0.5))*0.6+noise(p*37.0)*0.4;
 float foam = hem*smoothstep(0.38,0.62,lace) + (1.0-smoothstep(0.0,0.035,d))*0.8;
 foam += smoothstep(0.66,0.8,noise(p*5.0+vec2(0,-t*0.6))*0.6+noise(p*19.0)*0.4)*(1.0-smoothstep(0.2,0.8,d))*0.45;
 foam=clamp(foam,0.0,1.0);
 ALBEDO=mix(vec3(0.07,0.12,0.11), vec3(0.82,0.85,0.84), foam);
 ALPHA=max(clamp(0.1+d*0.55,0.0,0.8), foam*0.92);
 ROUGHNESS=mix(0.04,0.75,foam); SPECULAR=0.5;
 NORMAL=normalize((VIEW_MATRIX*vec4(nw,0.0)).xyz);
}
