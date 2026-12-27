// Loose leaves and petals of the building kit (surface M_HP_HouseLeaf: bamboo, irises, ferns).
// The colour is in the vertices. The leaves take the light by masses, as a crown does, let the
// sun through when they stand against it, and tremble in the shared wind.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#ifdef PLANT_LEVELS
#include "res://assets/art/shaders/gradual.gdshaderinc"
#endif

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform sampler2D paint_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform vec3 deep_tint = vec3(0.50, 0.66, 0.62);
uniform vec3 sunny_tint = vec3(1.25, 1.16, 0.72);
uniform vec3 through_color : source_color = vec3(0.62, 0.78, 0.20);
uniform float through_strength : hint_range(0.0, 2.0) = 0.7;
// Height where the plant is fully in the open air, and sway of its top (m).
uniform float tall = 9.0;
uniform float sway_amplitude = 0.10;
uniform float flutter = 0.018;

varying float v_open;
varying float v_tone;

void vertex() {
#ifdef PLANT_LEVELS
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
#endif
	vec3 origin = MODEL_MATRIX[3].xyz;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float up = clamp(VERTEX.y / tall, 0.0, 1.0);
	vec3 offset = wind_offset(origin, world, up, sway_amplitude, TIME);
	float shake = sin(TIME * 5.1 + dot(world, vec3(2.7, 3.9, 2.1)));
	offset += vec3(shake, shake * 0.7, -shake) * flutter * wind_field.z;
	VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;
	// Normals lean out of the clump, so sun and shade read its masses.
	vec3 out_way = normalize(vec3(VERTEX.x, 0.35 * tall * (up - 0.35), VERTEX.z) + vec3(0.0, 0.001, 0.0));
	NORMAL = normalize(mix(NORMAL * sign(dot(NORMAL, out_way) + 0.0001), out_way, 0.62));
	v_open = clamp(up * 0.7 + 0.18 * length(VERTEX.xz), 0.0, 1.0);
	v_tone = wind_hash(floor(world.xz * 1.6) + floor(world.y * 1.3)) * 0.6 + wind_hash(floor(origin.xz * 2.0)) * 0.4;
	VERTEX *= far_shown(origin, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	vec3 paint = texture(paint_tex, UV).rgb * COLOR.rgb * tint;
	paint *= mix(deep_tint, vec3(1.0), smoothstep(0.10, 0.75, v_open));
	paint *= mix(vec3(1.0), sunny_tint, smoothstep(0.55, 1.0, v_open) * smoothstep(0.35, 0.9, v_tone));
	paint *= 0.84 + 0.34 * v_tone;
	ALBEDO = paint;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	BACKLIGHT = paint * through_color * through_strength * 2.0;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
