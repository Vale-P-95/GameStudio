// Stones built by tools/blender/rocks/make_rock.py: painted washes, dry lichen on top, dust at
// the foot, a thin sepia line at the rim and the three-tone light of trees, grass and ground.
// Vertex colour (the instance colour of a scatter) tints the stone.
shader_type spatial;

#include "res://assets/art/shaders/far_fade.gdshaderinc"

uniform vec3 stone_color : source_color = vec3(0.62, 0.56, 0.50);
uniform vec3 deep_color : source_color = vec3(0.42, 0.35, 0.34);
uniform vec3 lichen_color : source_color = vec3(0.72, 0.66, 0.42);
uniform vec3 dust_color : source_color = vec3(0.66, 0.48, 0.34);
uniform vec3 ink_color : source_color = vec3(0.29, 0.188, 0.129);
uniform vec3 moss_color : source_color = vec3(0.33, 0.40, 0.14);
// 0 = bare stone, 1 = a full cushion on every face that looks up.
uniform float moss : hint_range(0.0, 1.0) = 0.0;
uniform float lichen : hint_range(0.0, 1.0) = 0.35;
uniform float ink_strength : hint_range(0.0, 1.0) = 0.55;

uniform vec3 shadow_tint : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.27, 1.10);

varying vec3 v_local;
varying vec3 v_up;

float hash3(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash3(i), hash3(i + vec3(1, 0, 0)), f.x), mix(hash3(i + vec3(0, 1, 0)), hash3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash3(i + vec3(0, 0, 1)), hash3(i + vec3(1, 0, 1)), f.x), mix(hash3(i + vec3(0, 1, 1)), hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	v_local = VERTEX + MODEL_MATRIX[3].xyz * 0.37;
	v_up = vec3(VERTEX.y, NORMAL.y, 0.0);
}

void fragment() {
	float wash = noise3(v_local * 2.1) * 0.6 + noise3(v_local * 6.3) * 0.4;
	float grain = noise3(v_local * 19.0);
	vec3 paint = mix(deep_color, stone_color, smoothstep(0.22, 0.62, wash + v_up.y * 0.18));
	// Hatching strokes that follow the stone, as in a pen drawing.
	float stroke = noise3(vec3(v_local.x * 3.0 + v_local.z * 3.0, v_local.y * 22.0, v_local.z * 2.0));
	paint *= 1.0 - 0.20 * smoothstep(0.62, 0.78, stroke);
	paint *= 0.92 + 0.16 * grain;
	float spots = smoothstep(0.56, 0.66, noise3(v_local * 4.7 + 9.0)) * smoothstep(0.1, 0.7, v_up.y);
	paint = mix(paint, lichen_color, spots * lichen);
	paint = mix(paint, dust_color, (1.0 - smoothstep(0.02, 0.38, v_up.x)) * 0.6);
	if (moss > 0.0) {
		// Cushions: a ragged edge that follows the hollows, dark where the tuft starts.
		float tufts = noise3(v_local * 3.1 + 4.0) * 0.55 + noise3(v_local * 11.0) * 0.45;
		float nap = noise3(v_local * 38.0) * 0.6 + noise3(v_local * 90.0) * 0.4;
		float cover = v_up.y * 0.72 + (tufts - 0.5) * 1.5 + (nap - 0.5) * 0.5;
		float cushion = smoothstep(0.30, 0.44, cover) * moss;
		float edge = smoothstep(0.28, 0.38, cover) - smoothstep(0.38, 0.62, cover);
		vec3 green = mix(moss_color * 0.42, moss_color * 1.55, tufts * 0.45 + nap * 0.55);
		green = mix(green, lichen_color * (0.6 + 0.5 * nap), 0.45 * smoothstep(0.55, 0.72, noise3(v_local * 2.3 + 17.0)));
		green *= 1.0 - 0.40 * edge;
		// Uneven light on the cushion, as on thousands of small tips.
		vec3 tip = vec3(nap, noise3(v_local * 38.0 + 31.0), tufts) - 0.5;
		NORMAL = normalize(NORMAL + tip * cushion * 0.9);
		paint = mix(paint, green, cushion);
	}
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float line = smoothstep(0.74, 0.90, rim) * (1.0 - smoothstep(14.0, 40.0, length(VERTEX)));
	ALBEDO = mix(paint * COLOR.rgb, ink_color, line * ink_strength);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * seen;
	vec3 tone = mix(mix(shadow_tint, mid_tint, smoothstep(0.10, 0.32, lit)), light_tint, smoothstep(0.48, 0.78, lit));
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
