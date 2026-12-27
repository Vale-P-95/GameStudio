// PROTOTYPE - NOT FOR PRODUCTION
// The look of the test stone, shared by the clusters and by the dense mesh they are compared with.
// COLOR.r: how open the place is; COLOR.g: tint of the stone, 0 = mortar.

uniform int debug_view = 0; // 1: flat white, 2: a colour a cluster

float grain_hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

float grain(vec2 p) {
	vec2 cell = floor(p);
	vec2 t = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(grain_hash(cell), grain_hash(cell + vec2(1, 0)), t.x),
			mix(grain_hash(cell + vec2(0, 1)), grain_hash(cell + vec2(1, 1)), t.x), t.y);
}
