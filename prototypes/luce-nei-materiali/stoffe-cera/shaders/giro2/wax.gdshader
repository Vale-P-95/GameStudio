// PROTOTYPE - NOT FOR PRODUCTION
// Candle of the kit (surface M_SHEET made by tools/bake_sheets.py): light walks inside the wax. The
// flame is the source, not a glow map: it enters by the molten pool and comes out of the side,
// weaker and warmer the lower one looks. The table sends its warm light up to the foot.
// Column along local Y; all lengths in metres of the mesh.
shader_type spatial;
render_mode specular_schlick_ggx;

#include "res://comune/light_path_v2.gdshaderinc"
#include "res://shaders/giro2/wax.gdshaderinc"

global uniform vec4 sun_glint;
// Paint of today for what the surface sends back; colour of the wax for what goes through it.
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 wax_colour : source_color = vec3(0.965, 0.906, 0.76);
// Free path of light in the wax (m) and radius of the column.
uniform float wax_path = 0.006;
uniform float radius = 0.032;
// Heights over the table: molten pool, middle of the flame.
uniform float pool_height = 0.115;
uniform float flame_height = 0.158;
uniform vec3 table_colour : source_color = vec3(0.48, 0.35, 0.26);
uniform float flame_decay = 1.0;
// The lamps of the game are stronger than a flame: share that the wax receives.
uniform float flame_share : hint_range(0.0, 1.0) = 0.3;
instance uniform float burning : hint_range(0.0, 1.0), instance_index(11) = 0.0;

varying vec3 wax_at;
varying vec3 axis_seen;
varying vec3 side_seen;
varying vec3 flame_seen;
// Direction and distance of the flame.
varying vec4 flame_way;

void vertex() {
	wax_at = VERTEX;
	// Here, and not in fragment(): only here MODEL_MATRIX holds the place of a MultiMesh copy.
	mat4 to_view = VIEW_MATRIX * MODEL_MATRIX;
	axis_seen = normalize(to_view[1].xyz);
	side_seen = normalize((to_view * vec4(VERTEX.x + 1e-5, 0.0, VERTEX.z, 0.0)).xyz);
	flame_seen = (to_view * vec4(0.0, flame_height, 0.0, 1.0)).xyz;
}

void fragment() {
	ALBEDO = texture(paint, UV).rgb * max(COLOR.rgb, vec3(0.005));
	ROUGHNESS = 0.42;
	SPECULAR = 0.4;
	vec3 way = flame_seen - VERTEX;
	flame_way = vec4(normalize(way), length(way));
	// The candle shades itself, but that light is computed here: the sun is read outside the wax.
	// With the flame on nothing moves, or its place would be wrong.
	vec3 sun = mat3(VIEW_MATRIX) * sun_glint.xyz;
	LIGHT_VERTEX = VERTEX + sun * (burning > 0.0 ? 0.0 : radius * 2.2 * smoothstep(-0.1, 0.3, -dot(NORMAL, sun)));
}

void light() {
	float below = max(pool_height - wax_at.y, 0.0);
	vec3 here = LIGHT_COLOR * (ATTENUATION / LP_PI);
	float upright = max(dot(axis_seen, NORMAL), 0.0);
	if (!LIGHT_IS_DIRECTIONAL && burning > 0.0 && dot(LIGHT, flame_way.xyz) > 0.9995) {
		// Back to the strength of the flame itself: undo the fall over the way to this point.
		vec3 flame = here * pow(flame_way.w, flame_decay) * flame_share * burning;
		vec3 seen = wax_from_pool(wax_colour, wax_path, radius, below)
				* wax_pool_light(radius, flame_height - pool_height, flame_decay) * (1.0 - upright);
		seen += wax_front(ALBEDO, wax_path, radius, dot(NORMAL, LIGHT))
				* pow(flame_way.w, -flame_decay) * smoothstep(0.0, 0.5, upright);
		// The table has the whole lamp, not the share of a flame.
		seen += ALBEDO * table_colour * wax_from_table(flame_height, wax_at.y, radius, flame_decay)
				* (0.5 - 0.5 * dot(axis_seen, NORMAL)) * 2.0 / flame_share;
		DIFFUSE_LIGHT += per_albedo(seen, ALBEDO) * flame;
	} else {
		float up = max(dot(axis_seen, LIGHT), 0.0);
		float chord = wax_chord(radius, -dot(side_seen, LIGHT), up);
		vec3 seen = wax_front(ALBEDO, wax_path, radius, dot(NORMAL, LIGHT));
		seen += body_transmittance(wax_colour, vec3(wax_path), chord, radius) * max(-dot(NORMAL, LIGHT), 0.0);
		seen += wax_from_pool(wax_colour, wax_path, radius, below) * up * (1.0 - upright);
		DIFFUSE_LIGHT += per_albedo(seen, ALBEDO) * here;
		vec3 half_way = normalize(LIGHT + VIEW);
		SPECULAR_LIGHT += here * pow(max(dot(NORMAL, half_way), 0.0), 40.0) * 0.18 * max(dot(NORMAL, LIGHT), 0.0);
	}
}
