// Face of Wren: soft light in the skin, a moist lower lip, brows with their hairs, and the small
// movements that make the face alive (brows and the corners of the mouth).
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/wren_surface.gdshaderinc"
#include "res://assets/art/shaders/wren_light.gdshaderinc"

// Lift in metres, driven by WrenFace.
uniform float brow_lift = 0.0;
uniform float smile = 0.0;
// The painted lashes above the eyes fold into the lid as it comes down.
uniform float blink : hint_range(0.0, 1.0) = 0.0;

// The face is one island of the texture, projected from the front: these are places on it.
const vec2 BROW_A = vec2(0.20, 0.150);
const vec2 BROW_B = vec2(0.69, 0.140);
const vec2 BROW_HALF = vec2(0.17, 0.062);
const vec2 LIPS = vec2(0.465, 0.757);

float spot(vec2 uv, vec2 centre, vec2 half_size) {
	vec2 away = (uv - centre) / half_size;
	return 1.0 - smoothstep(0.55, 1.0, length(away));
}

float brows(vec2 uv) {
	return max(spot(uv, BROW_A, BROW_HALF * 1.2), spot(uv, BROW_B, BROW_HALF * 1.2));
}

void vertex() {
	float corners = max(spot(UV, vec2(0.315, 0.742), vec2(0.075, 0.05)),
			spot(UV, vec2(0.635, 0.737), vec2(0.075, 0.05)));
	VERTEX.y += brows(UV) * brow_lift + corners * smile;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

void fragment() {
	vec3 colour = texture(base_tex, UV).rgb * tint.rgb;
	float value = dot(colour, vec3(0.299, 0.587, 0.114));
	// Hairs in the brows: slanted strokes where the painted brow is dark.
	float brow = brows(UV) * (1.0 - smoothstep(0.045, 0.14, value));
	if (brow > 0.0) {
		float side = UV.x < 0.45 ? 1.0 : -1.0;
		vec2 slant = vec2(UV.x * side * 0.75 + UV.y * 0.66, UV.y - UV.x * side * 0.55);
		vec2 cell = vec2(slant.x * 150.0, slant.y * 34.0 + hash(vec2(floor(slant.x * 150.0), 3.0)) * 9.0);
		float hair = hash(floor(cell));
		colour *= mix(1.0, 0.55 + 1.15 * hair * hair, brow);
	}
	float above = max(spot(UV, vec2(0.235, 0.278), vec2(0.115, 0.045)),
			spot(UV, vec2(0.70, 0.268), vec2(0.115, 0.045)));
	float lash = above * (1.0 - smoothstep(0.05, 0.16, value));
	colour = mix(colour, vec3(0.20, 0.10, 0.07), lash * blink * 0.75);
	ALBEDO = colour;
	v_albedo = colour;
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	float lips = spot(UV, LIPS, vec2(0.17, 0.05));
	// Skin is never a mirror nor chalk; the lips and the tip of the nose catch a little light.
	float nose = spot(UV, vec2(0.465, 0.56), vec2(0.09, 0.07));
	ROUGHNESS = mix(clamp(texture(orm_tex, UV).g * roughness, 0.52, 0.72), 0.3, max(lips, nose * 0.25));
	SPECULAR = 0.35;
	v_occlusion = 1.0;
	v_hair = 0.0;
}
