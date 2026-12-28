float dice(vec2 c){ return fract(sin(dot(c, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
 return mix(mix(dice(i),dice(i+vec2(1,0)),f.x), mix(dice(i+vec2(0,1)),dice(i+vec2(1,1)),f.x), f.y); }
// the edge of the wave along the beach: water lies at z beyond it
float edge(float x, float front){ return front + (noise(vec2(x*1.3, front*0.7))-0.5)*0.45 + (noise(vec2(x*5.0, front*2.0))-0.5)*0.09; }
