// PROTOTYPE - NOT FOR PRODUCTION
// A candle: light walks inside the wax. The flame is the light source, not a glow map: its light
// enters the molten pool and comes out of the side, weaker and warmer the lower one looks, because
// blue is taken first. The numbers were fitted on a photon walk (tools/test_math.py).
// The model stands on its foot, axis along local Y.
shader_type spatial;
render_mode specular_schlick_ggx;

#include "res://comune/light_path.gdshaderinc"
#include "res://shaders/wax.gdshaderinc"

global uniform vec4 sun_glint;
uniform vec3 wax_colour : source_color = vec3(0.965, 0.906, 0.76);
// Mean free path of light in the wax (m).
uniform float wax_path = 0.004;
uniform float radius = 0.032;
// Height of the molten pool and of the middle of the flame over it (m).
uniform float pool_height = 0.15;
uniform float flame_over_pool = 0.03;
// The OmniLight3D of the flame: its attenuation exponent, and whether it burns.
uniform float flame_decay = 1.0;
// The lamps of the game are stronger than a flame, to light a room: share that the wax receives.
uniform float flame_share : hint_range(0.0, 1.0) = 0.25;
instance uniform float burning : hint_range(0.0, 1.0) = 1.0;

varying vec3 wax_at;
varying vec3 flame_dir;
varying float flame_distance;
varying vec3 stand_dir;
varying vec3 axis_view;
varying vec3 side_view;

void vertex() {
	wax_at = VERTEX;
}

void fragment() {
	ALBEDO = wax_colour;
	ROUGHNESS = 0.42;
	SPECULAR = 0.4;
	mat3 to_view = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX);
	axis_view = normalize(to_view[1]);
	side_view = normalize(to_view * vec3(wax_at.xz + vec2(1e-5), 0.0).xzy);
	vec3 flame = (VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, pool_height + flame_over_pool, 0.0, 1.0)).xyz;
	vec3 to_flame = flame - VERTEX;
	flame_distance = length(to_flame);
	flame_dir = to_flame / flame_distance;
	// The candle shades itself in the shadow maps, but that light is computed here. So the maps are
	// read from a point outside the wax: as far from the flame as this one, on the sunny side.
	vec3 sun = mat3(VIEW_MATRIX) * sun_glint.xyz;
	vec3 level = normalize(sun - axis_view * dot(sun, axis_view) + vec3(1e-4));
	stand_dir = -level;
	LIGHT_VERTEX = burning > 0.0
			? flame + level * max(flame_distance, radius * 1.3)
			: VERTEX + level * radius * 2.2 * smoothstep(-0.1, 0.3, -dot(NORMAL, sun));
}

void light() {
	float below = pool_height - wax_at.y;
	vec3 here = LIGHT_COLOR * (ATTENUATION / PI);
	// Seen from the point above, the flame of this candle is exactly along `stand_dir`.
	if (!LIGHT_IS_DIRECTIONAL && burning > 0.0 && dot(LIGHT, stand_dir) > 0.9999) {
		// Back to the strength of the flame itself: undo the fall over the way to the lookup point.
		float reach = max(flame_distance, radius * 1.3);
		vec3 flame_power = here * pow(reach, flame_decay) * flame_share;
		float pool = wax_pool_light(radius, flame_over_pool, flame_decay);
		vec3 seen = wax_from_flame(wax_colour, wax_path, pool, max(below, 0.0));
		// The pool and the inner side of the rim see the flame itself.
		if (wax_at.y > pool_height - 0.002) {
			seen += wax_front(wax_colour, dot(NORMAL, flame_dir)) * pow(flame_distance, -flame_decay);
		}
		DIFFUSE_LIGHT += per_albedo(seen, ALBEDO) * flame_power;
	} else {
		// Two ways in: the far side of the cylinder and, for light from above, the top.
		float up = max(dot(axis_view, LIGHT), 0.0);
		float chord = wax_chord(radius, -dot(side_view, LIGHT), up);
		vec3 seen = wax_front(wax_colour, dot(NORMAL, LIGHT));
		seen += wax_through(wax_colour, wax_path, chord) * max(-dot(NORMAL, LIGHT), 0.0);
		seen += wax_from_flame(wax_colour, wax_path, up, max(below, 0.0)) * (1.0 - max(dot(axis_view, NORMAL), 0.0));
		DIFFUSE_LIGHT += per_albedo(seen, ALBEDO) * here;
		vec3 half_way = normalize(LIGHT + VIEW);
		float shine = pow(max(dot(NORMAL, half_way), 0.0), 40.0);
		SPECULAR_LIGHT += here * shine * 0.18 * max(dot(NORMAL, LIGHT), 0.0);
	}
}
