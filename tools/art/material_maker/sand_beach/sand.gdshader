shader_type spatial;
#include "res://common.gdshaderinc"
uniform sampler2D c0:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D c1:source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D c2:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D c3:source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D c4:source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D n0:filter_linear_mipmap_anisotropic; uniform sampler2D n1:filter_linear_mipmap_anisotropic; uniform sampler2D n2:filter_linear_mipmap_anisotropic;
uniform sampler2D n3:filter_linear_mipmap_anisotropic; uniform sampler2D n4:filter_linear_mipmap_anisotropic;
uniform sampler2D h0:filter_linear_mipmap; uniform sampler2D h1:filter_linear_mipmap; uniform sampler2D h2:filter_linear_mipmap;
uniform sampler2D h3:filter_linear_mipmap; uniform sampler2D h4:filter_linear_mipmap;
uniform sampler2D orma_a:filter_linear,repeat_disable; uniform sampler2D orma_b:filter_linear,repeat_disable;
uniform int only = -1;
uniform float slope = 0.055;
uniform float front = 20.0;   // water edge now
uniform float reach = 20.0;   // how far up it came lately
uniform vec4 prints[40];      // x, z, heading, strength
uniform float kind[40];
uniform int count = 0;
varying vec3 at;
const float T = 1.9;

void weights(vec2 p, out float w[5]){
 for(int i=0;i<5;i++) w[i]=0.0;
 if(only>=0){ w[only]=1.0; return; }
 float z = p.y + (noise(p*1.1)-0.5)*0.9 + (noise(p*4.0)-0.5)*0.25;
 float damp = smoothstep(2.9,3.5,z);
 float low = smoothstep(4.7,5.6,z);
 float shells = smoothstep(2.6,3.0,z)*(1.0-smoothstep(3.4,3.9,z))*smoothstep(0.34,0.58,noise(p*1.7+3.0)*0.7+noise(p*7.0)*0.3);
 float churn = (1.0-smoothstep(0.55,1.1,length((p-vec2(1.35,1.15))/vec2(1.0,1.25)) + (noise(p*2.3)-0.5)*0.6));
 w[0]=(1.0-damp); w[1]=damp*(1.0-low); w[2]=low;
 w[4]=churn*w[0]; w[0]-=w[4];
 for(int i=0;i<5;i++) w[i]*=1.0-shells;
 w[3]=shells;
}
float base_h(vec2 p, float w[5]){
 vec2 u=p/T;
 return w[0]*(texture(h0,u).r-0.5)*0.022 + w[1]*(texture(h1,u).r-0.5)*0.006 + w[2]*(texture(h2,u).r-0.5)*0.018
   + w[3]*texture(h3,u).r*0.008 + w[4]*(texture(h4,u).r-0.5)*0.055;
}
// x: height of the boot prints (m), y: broken sand, z: inside a wet print
vec3 stamped(vec2 p){
 vec3 r=vec3(0.0);
 for(int i=0;i<count;i++){
  vec2 d=p-prints[i].xy; if(dot(d,d)>0.08) continue;
  float a=prints[i].z; vec2 q=vec2(cos(a)*d.x - sin(a)*d.y, sin(a)*d.x + cos(a)*d.y);
  vec2 uv=vec2(q.x/0.22+0.5, q.y/0.44+0.5);
  if(any(lessThan(uv,vec2(0.0)))||any(greaterThan(uv,vec2(1.0)))) continue;
  vec3 t = kind[i]<0.5 ? textureLod(orma_a,uv,0.0).rgb : textureLod(orma_b,uv,0.0).rgb;
  float deep = kind[i]<0.5 ? 0.028 : 0.012;
  float h=(t.r-0.5)*2.0*deep*prints[i].w;
  r.x = h<0.0 ? min(r.x,h) : r.x + h*step(-0.004,r.x);
  r.y=max(r.y,t.g*prints[i].w); if(kind[i]>0.5) r.z=max(r.z, clamp(-h/deep*1.5,0.0,1.0));
 }
 return r;
}
void vertex(){
 at=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
 float w[5]; weights(at.xz,w);
 VERTEX.y += (only<0 ? -slope*at.z : 0.0) + base_h(at.xz,w) + stamped(at.xz).x;
}
void fragment(){
 vec2 p=at.xz; vec2 u=p/T; float w[5]; weights(p,w);
 vec3 col = texture(c0,u).rgb*w[0]+texture(c1,u).rgb*w[1]+texture(c2,u).rgb*w[2]+texture(c3,u).rgb*w[3]+texture(c4,u).rgb*w[4];
 vec3 nm = texture(n0,u).rgb*w[0]+texture(n1,u).rgb*w[1]+texture(n2,u).rgb*w[2]+texture(n3,u).rgb*w[3]+texture(n4,u).rgb*w[4];
 vec2 n = nm.xy*2.0-1.0;
 // broad patches so the tile does not show
 col *= 0.9 + 0.2*noise(p*0.9+11.0)*(only<0?1.0:0.5) + 0.05*(only<0?1.0:0.0);
 vec3 s=stamped(p);
 float e=0.004;
 vec2 grad=vec2(stamped(p+vec2(e,0)).x-stamped(p-vec2(e,0)).x, stamped(p+vec2(0,e)).x-stamped(p-vec2(0,e)).x)/(2.0*e);
 float wet = only<0 ? smoothstep(-0.05,0.35, p.y-edge(p.x,reach)) : 0.0;
 float damp = only<0 ? smoothstep(-1.1,0.0, p.y-edge(p.x,reach)) : 0.0;
 float film = only<0 ? smoothstep(-0.55,0.0, p.y-edge(p.x,front))*wet : 0.0;
 vec3 nw = normalize(vec3(n.x - grad.x*0.8, sqrt(max(1.0-dot(n,n),0.15)), -n.y - grad.y*0.8 + (only<0?slope:0.0)));
 nw = normalize(mix(nw, vec3(0,1,slope), film*0.55));
 col *= mix(1.0, 0.82, damp);
 col *= mix(1.0, 0.56, wet);
 col *= 1.0 - 0.06*s.y*(1.0-wet) - clamp(-s.x*3.0,0.0,0.09)*(1.0-s.z) - 0.17*s.z;
 float rough = mix(0.93, 0.6, wet);
 rough = mix(rough, 0.09, film);
 float pool = smoothstep(0.7,1.0,s.z)*(1.0-film);
 rough = mix(rough, 0.42, pool*0.6);
 rough = mix(rough, max(rough,0.38), s.z*(1.0-film));
 ALBEDO=col; ROUGHNESS=rough; SPECULAR=0.35;
 NORMAL=normalize((VIEW_MATRIX*vec4(nw,0.0)).xyz);
}
