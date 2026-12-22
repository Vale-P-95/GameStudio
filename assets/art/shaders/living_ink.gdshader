// Surface of a spring of living ink (D-042): black, glossy, stirred by slow currents with thin
// threads of gold. `alive` at 0 lays it to rest: still, matt, with no gold (after the binding).
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform float alive : hint_range(0.0, 1.0) = 1.0;
uniform vec4 ink : source_color = vec4(0.030, 0.026, 0.040, 1.0);
uniform vec4 sheen : source_color = vec4(0.110, 0.095, 0.170, 1.0);
uniform vec4 gold : source_color = vec4(0.851, 0.643, 0.255, 1.0);
uniform float gold_strength : hint_range(0.0, 3.0) = 0.9;
// Metres across one curl of the current.
uniform float curl_size = 1.6;
// Radius of the pool (m) and width of its ragged edge.
uniform float radius = 3.5;
uniform float ragged = 0.9;

varying vec2 at;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float low = mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x);
	float high = mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x);
	return mix(low, high, f.y);
}

float current(vec2 p, float time) {
	vec2 bend = vec2(noise2(p + time * 0.11), noise2(p + vec2(5.2, 1.3) - time * 0.09));
	vec2 turn = p + bend * 2.4;
	return noise2(turn + time * 0.05) * 0.65 + noise2(turn * 2.1 - time * 0.07) * 0.35;
}

void vertex() {
	at = VERTEX.xz;
}

void fragment() {
	float time = TIME * alive;
	vec2 p = at / curl_size;
	float here = current(p, time);
	float right = current(p + vec2(0.05, 0.0), time);
	float ahead = current(p + vec2(0.0, 0.05), time);
	vec3 tilt = normalize(vec3((here - right) * 1.6 * alive, 1.0, (here - ahead) * 1.6 * alive));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(tilt, 0.0)).xyz);
	// A thread runs where the current crosses one height, broken into short strokes.
	float steep = length(vec2(here - right, here - ahead)) / (0.05 * curl_size);
	float away = abs(here - 0.52) / max(steep, 0.03);
	float blur = length(fwidth(at));
	float thread = 1.0 - smoothstep(0.012, 0.026 + blur, away);
	thread *= smoothstep(0.50, 0.68, noise2(p * 0.9 - time * 0.13 + 11.0));
	ALBEDO = mix(ink.rgb, sheen.rgb, smoothstep(0.40, 0.75, here) * 0.7);
	ROUGHNESS = mix(0.50, 0.24, alive);
	SPECULAR = 0.22;
	float shore = radius - length(at) - noise2(at * 1.3 + time * 0.1) * ragged;
	ALPHA = smoothstep(0.0, 0.35, shore);
	EMISSION = gold.rgb * thread * gold_strength * alive;
}
