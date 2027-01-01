// A column of smoke filmed from a small fluid simulation, for SmokeColumn
// (src/vfx/smoke_column.gd). One ribbon follows the path the wind gives to the smoke and turns
// about it to face the eye. Two stacks of moments hold how much light crosses the smoke from the
// right, above, the front (sheet_a, with the opacity) and from the left, below, behind (sheet_b);
// a third one tells how far each bit of smoke moves before the next moment (sheet_m), so that the
// two nearest moments are slid over one another instead of showing double.
// Cost per fragment: one depth read and five reads of the stacks; ten if looked at from below.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, skip_vertex_transform;

#include "res://assets/art/shaders/wind.gdshaderinc"

// Light values, not colours: no source_color. Made by tools/vfx/make_smoke_column.py.
uniform sampler2DArray sheet_a : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray sheet_b : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray sheet_m : filter_linear, repeat_disable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
// The widest move between two moments, as a share of the picture: printed by the tool.
uniform vec2 reach = vec2(0.02, 0.03);
// Moments a second. Moments / rate must divide an hour, where TIME starts again.
uniform float rate = 16.0;
// How much smoke there is: at 2 it hides as two columns one behind the other.
uniform float density : hint_range(0.0, 8.0) = 1.0;
// Width and height of the picture (m).
uniform vec2 extent = vec2(2.0, 6.4);

// The part of the film that is shown, from its foot: a low roof sees only some of it.
uniform vec2 span = vec2(0.0, 1.0);

group_uniforms shape;
// Width kept at the top, where the air is drawn into a hole, and the heights it narrows between.
uniform float throat = 1.0;
uniform vec2 narrows = vec2(0.5, 0.95);
// Shares of the height in which the smoke appears and in which it is lost in the air.
uniform vec2 appears = vec2(0.0, 0.3);
uniform vec2 vanishes = vec2(0.5, 1.0);
// Metres the foot of the ribbon stands nearer to the eye than its path: in front of a hood.
uniform float in_front = 0.0;

group_uniforms motion;
// How fast the smoke climbs (m/s): with the wind it gives the lean.
uniform float climb = 2.0;
// Speed the wind gives to the smoke per unit of strength (m/s).
uniform float wind_carry = 0.8;
// How far the top wanders (m).
uniform float curl = 0.3;

group_uniforms light;
uniform vec3 smoke_color : source_color = vec3(0.60, 0.60, 0.60);
// Smoke scatters blue: thin veils lean to the first tint, thick ones to the second.
uniform vec3 thin_tint = vec3(0.88, 0.97, 1.10);
uniform vec3 thick_tint = vec3(1.04, 1.0, 0.95);
// Share of the light of the sky that gets here: less under a roof.
uniform float open_sky : hint_range(0.0, 1.0) = 1.0;
// How sharply the shadow of things falls on it: out in the open a flat ribbon would cut the
// shadow of a tree like paper, while in a real column it is lost inside.
uniform float shadows : hint_range(0.0, 1.0) = 1.0;
// How much brighter the smoke is against the light than with it.
uniform float against_light : hint_range(0.0, 4.0) = 0.9;
// Metres over which it fades where it meets something solid, and near the eye.
uniform float soft_distance = 0.4;
uniform float near_fade = 0.6;

varying flat float v_now;
varying flat float v_next;
varying flat float v_part;
varying float v_height;
varying float v_thick;
// The axes of the picture as the eye sees them.
varying vec3 v_side;
varying vec3 v_up;
varying vec3 v_front;
// Light let through from right, above, front and from left, below, behind.
varying vec3 v_plus;
varying vec3 v_minus;

// Where the smoke is after climbing `height` metres from its source.
vec3 path(float height) {
	float age = height / climb;
	// It leaves straight up and takes the speed of the wind little by little.
	float carried = wind_field.z * (1.0 + 0.35 * wind_field.w) * wind_carry * (age - 1.2 * (1.0 - exp(-age / 1.2)));
	vec2 along = wind_field.xy;
	vec2 across = vec2(-along.y, along.x);
	float top = height / extent.y;
	// The bends climb with the smoke, or the column would swing like a rope.
	float bend = age * 1.1 - TIME * 1.1;
	vec2 wander = across * sin(bend) + along * 0.7 * sin(bend * 0.618 + 1.3);
	vec2 flat_way = along * carried + wander * curl * top;
	return vec3(flat_way.x, height, flat_way.y);
}

void vertex() {
	float share = VERTEX.y;
	float height = share * extent.y;
	vec3 foot = MODEL_MATRIX[3].xyz;
	vec3 centre = foot + path(height);
	vec3 up = normalize(path(height + 0.2) - path(height - 0.2));
	vec3 look = centre - CAMERA_POSITION_WORLD;
	// Seen from right below there is no side: lean on the one of the eye.
	vec3 side = cross(normalize(look), up);
	side += INV_VIEW_MATRIX[0].xyz * 0.15 * (1.0 - smoothstep(0.0, 0.3, length(side)));
	side = normalize(side);
	vec3 front = cross(side, up);
	float wide = extent.x * mix(1.0, throat, smoothstep(narrows.x, narrows.y, share));
	vec3 nearer = -normalize(vec3(look.x, 0.0, look.z) + vec3(0.0001));
	centre += nearer * in_front * (1.0 - smoothstep(0.0, 0.3, share));
	VERTEX = (VIEW_MATRIX * vec4(centre + side * VERTEX.x * wide, 1.0)).xyz;
	v_side = mat3(VIEW_MATRIX) * side;
	v_up = mat3(VIEW_MATRIX) * up;
	v_front = mat3(VIEW_MATRIX) * front;
	NORMAL = v_front;

	float moments = float(textureSize(sheet_a, 0).z);
	float film = TIME * rate;
	v_part = fract(film);
	v_now = mod(floor(film), moments);
	v_next = mod(v_now + 1.0, moments);
	v_height = share;
	// The fire does not always smoke alike. Two slow beats that never meet hide that the film
	// starts again, and travel up with the smoke.
	float then = TIME - height / climb;
	v_thick = density * (0.82 + 0.16 * sin(then * 0.731) + 0.14 * sin(then * 1.913 + 2.0));
}

float let_through(vec3 to_light, vec3 plus, vec3 minus) {
	vec3 share = to_light * to_light;
	return dot(share, mix(minus, plus, step(0.0, to_light)));
}

// The smoke at a place of the picture, between the two nearest moments: lights and opacity.
void film(vec2 at, out vec4 plus, out vec3 minus) {
	vec2 move = (texture(sheet_m, vec3(at, v_now)).rg * 2.0 - 1.0) * reach * vec2(1.0, -1.0);
	vec2 before = at - move * v_part;
	vec2 after = at + move * (1.0 - v_part);
	plus = mix(texture(sheet_a, vec3(before, v_now)), texture(sheet_a, vec3(after, v_next)), v_part);
	// Half of the picture is clean air: no light to look for there.
	minus = vec3(0.0);
	if (plus.a > 0.004) {
		minus = mix(texture(sheet_b, vec3(before, v_now)).rgb, texture(sheet_b, vec3(after, v_next)).rgb, v_part);
	}
}

void fragment() {
	float seen = v_thick * smoothstep(appears.x, appears.y, v_height) * (1.0 - smoothstep(vanishes.x, vanishes.y, v_height));
	seen *= smoothstep(0.0, 0.16, UV.x) * smoothstep(1.0, 0.84, UV.x);
	// From here on the height is that of the film.
	vec2 place = vec2(UV.x, 1.0 - mix(span.x, span.y, 1.0 - UV.y));
	vec4 plus = vec4(0.0);
	vec3 minus = vec3(0.0);
	float clear;
	// Looked at from below, the eye crosses the column aslant: it meets the near side lower than the
	// far one, and more smoke in all.
	float aslant = abs(dot(VIEW, normalize(v_up)));
	aslant = min(aslant / sqrt(max(1.0 - aslant * aslant, 0.01)), 1.6);
	float below = smoothstep(0.25, 0.6, aslant);
	clear = 1.0;
	if (below < 1.0) {
		film(place, plus, minus);
		clear = 1.0 - min(plus.a, 0.99);
	}
	if (below > 0.0) {
		float stretched = sqrt(1.0 + aslant * aslant);
		// Rolls are as deep as they are wide: on a flat ribbon they would look squashed.
		vec2 at = vec2(place.x, 1.0 - mix(span.x, 1.0 - place.y, mix(1.0, 1.0 / stretched, 0.5 * below)));
		float step_up = aslant * extent.x * 0.16 / extent.y * (span.y - span.x);
		vec4 near_plus;
		vec4 far_plus;
		vec3 near_minus;
		vec3 far_minus;
		film(at + vec2(0.0, step_up), near_plus, near_minus);
		film(vec2(1.0 - at.x, at.y - step_up), far_plus, far_minus);
		// The far side is the same film seen in a mirror: left and right change place.
		float mirrored = far_plus.r;
		far_plus.r = far_minus.r;
		far_minus.r = mirrored;
		float share = near_plus.a / (near_plus.a + far_plus.a + 0.001);
		float both = (1.0 - min(near_plus.a, 0.99)) * (1.0 - min(far_plus.a, 0.99));
		clear = mix(clear, pow(both, 0.5 * stretched), below);
		plus = mix(plus, mix(far_plus, near_plus, share), below);
		minus = mix(minus, mix(far_minus, near_minus, share), below);
	}
	float alpha = 1.0 - pow(clear, seen);

	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	alpha *= clamp((VERTEX.z - behind.z / behind.w) / soft_distance, 0.0, 1.0);
	alpha *= smoothstep(near_fade * 0.4, near_fade * 1.6, -VERTEX.z);

	ALBEDO = smoke_color * mix(thin_tint, thick_tint, smoothstep(0.08, 0.5, alpha));
	ALPHA = alpha;
	ROUGHNESS = 1.0;
	NORMAL = normalize(v_front);
	v_plus = plus.rgb;
	v_minus = minus;
	// The light of the sky has no direction of its own here, so the smoke shades it.
	AO = clamp(0.35 + 0.6 * plus.g + 0.1 * minus.g, 0.0, 1.0) * open_sky;
}

void light() {
	vec3 to_light = vec3(dot(LIGHT, v_side), dot(LIGHT, v_up), dot(LIGHT, v_front));
	float crossed = let_through(to_light, v_plus, v_minus);
	float strength = LIGHT_IS_DIRECTIONAL ? mix(1.0, ATTENUATION, shadows) : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	// Grains as small as those of smoke throw most of the light forward.
	float against = clamp(dot(-LIGHT, VIEW), 0.0, 1.0);
	against *= against;
	DIFFUSE_LIGHT += LIGHT_COLOR * crossed * (0.75 + against_light * against * against) * strength / PI;
}
