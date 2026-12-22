// The Tarantasio's throat sacs: a thin wet membrane, veined, lit from inside,
// that swells and empties with its breathing.
shader_type spatial;
render_mode blend_mix, depth_prepass_alpha, cull_back;

uniform vec4 skin : source_color = vec4(0.5, 0.43, 0.24, 1.0);
uniform vec4 glow : source_color = vec4(0.93, 0.66, 0.2, 1.0);
uniform vec4 vein : source_color = vec4(0.23, 0.14, 0.07, 1.0);
// The hide of the throat: the sac grows out of it, so its upper part keeps this colour.
uniform vec4 hide : source_color = vec4(0.52, 0.45, 0.31, 1.0);
uniform float breaths_per_second = 0.45;
uniform float swell = 0.1;

varying vec3 local;

float hash(vec3 p) {
	return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453);
}

float grain(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	vec3 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), u.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), u.x), u.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), u.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), u.x), u.y), u.z);
}

void vertex() {
	local = VERTEX * 3.0;
	float breath = 0.5 + 0.5 * sin(TIME * breaths_per_second * TAU);
	// Slack skin: folds that fill out as the sac fills with air.
	float folds = grain(local * 1.7) - 0.5;
	float low = clamp(-NORMAL.y, 0.0, 1.0);
	VERTEX += NORMAL * (folds * 0.14 * (1.0 - breath * 0.6) + swell * breath * (0.6 + low));
}

void fragment() {
	float breath = 0.5 + 0.5 * sin(TIME * breaths_per_second * TAU);
	// Veins: the thin ridges where the warped noise crosses its middle.
	vec3 warp = local + vec3(grain(local * 2.1), grain(local * 2.1 + 17.0), grain(local * 2.1 + 41.0)) * 1.1;
	float veins = (1.0 - smoothstep(0.0, 0.045, abs(grain(warp * 3.1) - 0.5))) * smoothstep(0.3, 0.7, grain(local * 1.6));
	float mottle = grain(local * 6.0);
	float thin = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	vec3 colour = mix(skin.rgb, glow.rgb, thin * (0.35 + 0.4 * breath)) * (0.85 + 0.3 * mottle);
	// Ragged edge where the hide thins out into membrane.
	float bare = 1.0 - smoothstep(-0.75, 0.55, local.y + (grain(local * 2.6) - 0.5) * 0.9);
	vec3 rough_hide = hide.rgb * (0.86 + 0.2 * grain(local * 9.0));
	ALBEDO = mix(rough_hide, mix(colour, vein.rgb, veins * 0.7), bare);
	ROUGHNESS = mix(0.7, 0.32, bare);
	SPECULAR = 0.45;
	EMISSION = glow.rgb * thin * (0.08 + 0.22 * breath) * (1.0 - veins) * bare;
	ALPHA = 0.96;
}
