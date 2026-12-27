// The bark that grows over the leshy when he stops being a man, and the old broken trunk that is
// left (mesh: tools/creature_pipeline/examples/leshy/tronco.py). Every point starts just under
// his coat and swells outwards when the bark reaches it: nothing is scaled, nothing fades.
// CUSTOM0: xyz = way back to his skin (m), w = when the bark gets there (0 roots, 1 top).
// Vertex colour: R = openness, G = height (0 ground, 1 at 1.2 m), B = where moss settles.
// Paint, ink line and light are those of storybook_bark.gdshader, so he passes for a tree.
shader_type spatial;

group_uniforms growth;
// 0 = no bark at all, 1 = a trunk.
uniform float grown : hint_range(0.0, 1.0) = 1.0;
// Moss follows the bark.
uniform float moss_grown : hint_range(0.0, 1.0) = 1.0;
// Share of the whole growth that a single point takes to swell.
uniform float swell : hint_range(0.02, 0.5) = 0.24;
// How far the first tongues of bark run ahead of the last ones.
uniform float tongues : hint_range(0.0, 0.8) = 0.42;

group_uniforms surface;
uniform sampler2D bark_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bark_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_depth : hint_range(0.0, 2.0) = 1.1;
// Old dead wood: greyer than the living cedars, but of the same red.
uniform vec3 weathering = vec3(0.86, 0.92, 0.90);
uniform vec3 moss_color : source_color = vec3(0.34, 0.40, 0.17);
uniform vec3 lichen_color : source_color = vec3(0.55, 0.56, 0.40);
// Wood under the bark, seen along the edge that is still climbing.
uniform vec3 young_color : source_color = vec3(0.50, 0.33, 0.21);

group_uniforms ink;
uniform vec3 ink_color : source_color = vec3(0.29, 0.188, 0.129);
uniform float ink_width : hint_range(0.0, 0.6) = 0.2;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.56, 0.53, 0.76);
uniform vec3 mid_tint : source_color = vec3(1.0, 0.96, 0.90);
uniform vec3 light_tint = vec3(1.42, 1.28, 1.02);
uniform float band_low : hint_range(0.0, 1.0) = 0.16;
uniform float band_high : hint_range(0.0, 1.0) = 0.58;
uniform float band_softness : hint_range(0.001, 0.3) = 0.12;

varying float v_here;
varying vec3 v_at;
varying vec3 v_up;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float tufts(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	// It climbs in tongues, along the grain, as roots do on a wall: never as a level line.
	vec2 grain = vec2(VERTEX.x + VERTEX.z * 0.7, VERTEX.y);
	float late = tufts(grain * vec2(11.0, 1.1)) * 0.7 + tufts(grain * vec2(26.0, 2.6) + 9.0) * 0.3;
	late = smoothstep(0.15, 0.85, late) * tongues;
	v_here = (grown * (1.0 + swell + tongues) - CUSTOM0.w - late) / swell;
	float out_there = clamp(v_here, 0.0, 1.0);
	// Quick to burst out of the cloth, slow to settle, with a last push past its place.
	float eased = 1.0 - pow(1.0 - out_there, 2.2);
	eased += 0.06 * sin(out_there * PI) * out_there;
	VERTEX += CUSTOM0.xyz * (1.0 - eased);
	v_at = VERTEX;
	v_up = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec2 skin = vec2(v_at.x + v_at.z * 0.7, v_at.y * 0.8 + v_at.z * 0.35);
	float ragged = tufts(skin * vec2(38.0, 13.0)) * 0.6 + tufts(skin * vec2(90.0, 40.0)) * 0.4;
	if (v_here < ragged * 0.30) {
		discard;
	}
	vec3 paint = texture(bark_tex, UV).rgb * weathering;
	vec3 bump = texture(bark_normal, UV).rgb;
	float luma = dot(paint, vec3(0.3, 0.6, 0.1));
	float tuft = tufts(skin * 5.0) * 0.6 + tufts(skin * 14.0 + 7.0) * 0.4;
	float nap = tufts(skin * 46.0) * 0.55 + tufts(skin * 110.0 + 5.0) * 0.45;
	float crust = tufts(skin * vec2(13.0, 11.0) + 31.0) * 0.45 + tufts(skin.yx * 47.0 + 11.0) * 0.55;
	float lichen = smoothstep(0.64, 0.80, crust) * moss_grown;
	paint = mix(paint, lichen_color * (0.62 + luma * 0.9), lichen * 0.35);
	float cover = COLOR.b + (tuft - 0.5) * 1.1 + (nap - 0.5) * 0.35 - (1.0 - moss_grown) * 1.6;
	float moss = smoothstep(0.42, 0.56, cover);
	vec3 green = moss_color * (0.36 + luma * 0.6 + tuft * 0.45 + nap * 0.85);
	green *= 1.0 - 0.45 * (1.0 - smoothstep(0.35, 0.95, moss));
	paint = mix(paint, green, moss * 0.92);
	bump = mix(bump, vec3(vec2(nap, tufts(skin * 46.0 + 31.0)) * 0.9 + 0.05, 1.0), moss);
	// The edge that climbs is pale young wood with a dark lip.
	float edge = 1.0 - smoothstep(0.0, 0.75, v_here - ragged * 0.30);
	paint = mix(paint, young_color * (0.55 + luma), edge * 0.75);
	paint *= mix(1.0, 0.45, 1.0 - smoothstep(0.0, 0.10, v_here - ragged * 0.30));
	paint *= mix(0.42, 1.0, COLOR.r) * mix(0.60, 1.0, smoothstep(0.0, 0.16, COLOR.g));
	float rim = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float line_width = ink_width + clamp(fwidth(rim) * 1.2, 0.0, 0.35);
	paint = mix(ink_color, paint, smoothstep(line_width * 0.55, line_width, rim));
	ALBEDO = clamp(paint, 0.0, 1.0);
	NORMAL_MAP = bump;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.85 + 0.15, 0.0, 1.0) * seen;
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
