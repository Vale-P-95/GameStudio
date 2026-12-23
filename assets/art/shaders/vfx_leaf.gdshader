// Falling leaf card for GPUParticles3D (src/vfx/falling_leaves.tscn).
// The leaf outline is drawn procedurally (no texture) and cut with alpha scissor, so the
// particles stay in the opaque pipeline and cast shadows. Each leaf tumbles around its own
// random axis in the vertex shader; colour is picked per particle between three tints.
// The flat card is shaded as a cupped, creased blade that shows a paler underside and lets a
// low sun through. With `wind_carry` above 0 it also zigzags down and rides the shared wind.
shader_type spatial;
render_mode cull_disabled;

uniform vec3 color_a : source_color = vec3(0.8, 0.46, 0.16);
uniform vec3 color_b : source_color = vec3(0.66, 0.24, 0.12);
uniform vec3 color_c : source_color = vec3(0.7, 0.64, 0.24);
uniform vec3 vein_color : source_color = vec3(0.4, 0.2, 0.08);
// Half width of the leaf relative to the card (0..0.5).
uniform float leaf_width : hint_range(0.1, 0.5) = 0.34;
uniform float vein_width : hint_range(0.0, 0.1) = 0.025;
// Tumble speed range (rad/s); each leaf picks a value in between.
uniform float tumble_min = 1.5;
uniform float tumble_max = 4.0;
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.5;
// Metres from the camera within which a leaf shrinks away: close up it fills the view like a
// flat disc. 0 leaves every leaf alone.
uniform float near_hide = 0.0;
// How far the blade bends away from flat, across and along (shading only).
uniform float cup : hint_range(0.0, 2.0) = 0.9;
// Sideways speed per unit of wind strength (m/s), applied here. Leave at 0 when the particle
// process already sends the leaves downwind (LeafDrift).
uniform float wind_carry = 0.0;
// Width of the zigzag of a falling leaf (m); 0 for none.
uniform float zigzag = 0.0;
// Particle lifetime in seconds, to turn the life fraction into an age.
uniform float life_time = 8.0;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.64, 0.62, 0.84);
uniform vec3 light_tint : source_color = vec3(1.12, 1.05, 0.92);
uniform float band_mid : hint_range(0.0, 1.0) = 0.3;
uniform float band_softness : hint_range(0.001, 0.5) = 0.15;

varying flat vec3 v_color;
varying flat float v_curl;
varying vec3 v_tangent;
varying vec3 v_bitangent;

#include "res://assets/art/shaders/wind.gdshaderinc"

float hash11(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

mat3 axis_rotation(vec3 axis, float angle) {
	float s = sin(angle);
	float c = cos(angle);
	float oc = 1.0 - c;
	return mat3(
		vec3(oc * axis.x * axis.x + c, oc * axis.x * axis.y + axis.z * s, oc * axis.z * axis.x - axis.y * s),
		vec3(oc * axis.x * axis.y - axis.z * s, oc * axis.y * axis.y + c, oc * axis.y * axis.z + axis.x * s),
		vec3(oc * axis.z * axis.x + axis.y * s, oc * axis.y * axis.z - axis.x * s, oc * axis.z * axis.z + c)
	);
}

void vertex() {
	float id = float(INSTANCE_ID) + 1.0;
	vec3 axis = normalize(vec3(hash11(id) - 0.5, hash11(id + 7.0) * 0.6, hash11(id + 13.0) - 0.5) + vec3(0.001));
	float speed = mix(tumble_min, tumble_max, hash11(id + 29.0));
	mat3 rot = axis_rotation(axis, TIME * speed + hash11(id + 41.0) * 6.283);
	VERTEX = rot * VERTEX;
	if (near_hide > 0.0) {
		VERTEX *= smoothstep(near_hide * 0.5, near_hide, distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD));
	}
	NORMAL = rot * NORMAL;
	v_tangent = MODELVIEW_NORMAL_MATRIX * (rot * vec3(1.0, 0.0, 0.0));
	v_bitangent = MODELVIEW_NORMAL_MATRIX * (rot * vec3(0.0, 1.0, 0.0));
	v_curl = hash11(id + 71.0) * 2.0 - 1.0;
	if (wind_carry > 0.0 || zigzag > 0.0) {
		float age = INSTANCE_CUSTOM.y * life_time;
		float swing = age * (2.0 + hash11(id + 83.0) * 1.4) + hash11(id + 89.0) * 6.283;
		float heading = hash11(id + 97.0) * 6.283;
		vec3 shift = vec3(cos(heading), 0.0, sin(heading)) * sin(swing) * zigzag;
		shift.y = abs(cos(swing)) * zigzag * 0.35;
		float push = wind_field.z * wind_carry * age * (1.0 + 0.5 * wind_field.w);
		shift += vec3(wind_field.x, 0.0, wind_field.y) * push;
		// World offset brought into the particle's space (its basis is a scaled rotation).
		float scale_sq = dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz);
		if (scale_sq > 0.0001) {
			VERTEX += (shift * mat3(MODEL_MATRIX)) / scale_sq;
		}
	}
	float pick = hash11(id + 57.0);
	v_color = pick < 0.4 ? color_a : (pick < 0.75 ? color_b : color_c);
}

void fragment() {
	// UV.y 0 = tip, 1 = stem. Pointed oval outline with a short, bent stem.
	vec2 p = UV - vec2(0.5, 0.0);
	float t = clamp(UV.y / 0.85, 0.0, 1.0);
	// The midrib is a little bent, a different way on each leaf.
	p.x -= v_curl * 0.07 * sin(UV.y * PI);
	float side = sign(p.x);
	float half_w = leaf_width * pow(sin(t * PI), 0.75);
	// Saw teeth along the rim, leaning toward the tip.
	half_w *= 0.9 + 0.1 * fract(UV.y * 8.0 + abs(p.x) * 3.0);
	float body = step(abs(p.x), half_w) * step(UV.y, 0.85);
	float stem = step(abs(p.x), 0.025) * step(0.85, UV.y);
	float vein = 1.0 - smoothstep(0.0, vein_width, abs(p.x));
	// Side veins, climbing from the midrib to the rim.
	float ribs = 1.0 - smoothstep(0.05, 0.2, abs(fract((UV.y + abs(p.x) * 0.75) * 6.0) - 0.5));
	vec3 col = mix(v_color, vein_color, max(vein * 0.6 * step(UV.y, 0.9), ribs * 0.22));
	// Painted: darker toward the stem, one half catching more colour, a browned rim.
	col *= 0.82 + 0.3 * (1.0 - t) + 0.08 * side;
	col = mix(col, vein_color, smoothstep(0.68, 1.0, abs(p.x) / max(half_w, 0.001)) * 0.45);
	// The underside is paler and duller.
	if (!FRONT_FACING) {
		col = mix(col, vec3(dot(col, vec3(0.3, 0.55, 0.15))) * vec3(1.15, 1.08, 0.85), 0.3);
	}
	ALBEDO = mix(col, vein_color, stem);
	ALPHA = max(body, stem);
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	// Cup across the blade, curl along it, and a crease at the midrib.
	float across = (p.x * 1.6 + side * 0.18) * cup;
	float along = (UV.y - 0.45) * v_curl * cup;
	NORMAL = normalize(NORMAL + normalize(v_tangent) * across + normalize(v_bitangent) * along);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float lit = clamp(abs(facing), 0.0, 1.0) * ATTENUATION;
	float t = smoothstep(band_mid - band_softness, band_mid + band_softness, lit);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	// A light behind the blade glows through it.
	float through = pow(clamp(dot(-LIGHT, VIEW), 0.0, 1.0), 3.0) * ATTENUATION;
	vec3 shade = mix(shadow_tint, light_tint, t) + vec3(1.3, 0.95, 0.45) * through;
	DIFFUSE_LIGHT += LIGHT_COLOR * shade * reach * (1.0 / PI);
}
