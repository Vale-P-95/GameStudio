// The woods on far rocks: portraits of the trees of the land (tools/art/far/bake_far_trees.py), one
// upright card each, turned to the eye. INSTANCE_CUSTOM: portrait (0-7), mirrored, shade of green,
// sky seen where the tree stands.
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;

#include "res://assets/art/shaders/far_light.gdshaderinc"

uniform sampler2D portraits : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D portraits_facing : filter_linear_mipmap, repeat_disable;
uniform vec3 young_tint = vec3(1.75, 1.55, 1.05);
uniform vec3 old_tint = vec3(1.10, 1.15, 1.10);

varying vec3 world;
varying flat vec3 right;
varying flat vec4 about;

void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	vec2 way = normalize(CAMERA_POSITION_WORLD.xz - foot.xz + vec2(0.0001));
	right = vec3(way.y, 0.0, -way.x);
	about = INSTANCE_CUSTOM;
	world = foot + right * VERTEX.x * length(MODEL_MATRIX[0].xyz)
			+ vec3(0.0, VERTEX.y * length(MODEL_MATRIX[1].xyz), 0.0);
	// A step towards the eye, so that the rock does not cut the lower boughs.
	world += vec3(way.x, 0.0, way.y) * length(MODEL_MATRIX[0].xyz) * 0.22;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(world, 1.0)).xyz;
	vec2 cell = vec2(mod(about.x, 4.0), floor(about.x / 4.0));
	UV = (cell + vec2(mix(UV.x, 1.0 - UV.x, about.y), UV.y)) * vec2(0.25, 0.5);
}

void fragment() {
	if (far_in_cloud(world.y, FRAGCOORD.xy)) {
		discard;
	}
	vec4 seen = texture(portraits, UV);
	// Smaller pictures thin the cover out: the cut follows, or far woods would melt away.
	vec2 texels = UV * vec2(textureSize(portraits, 0));
	float size = max(length(dFdx(texels)), length(dFdy(texels)));
	ALPHA = clamp((seen.a - 0.42 + 0.05 * log2(max(size, 1.0))) * 3.0 / max(size, 1.0) + 0.5, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	vec3 told = texture(portraits_facing, UV).xyz;
	vec2 flat_way = told.xy * 2.0 - 1.0;
	flat_way.x *= 1.0 - 2.0 * about.y;
	float out_way = sqrt(max(1.0 - dot(flat_way, flat_way), 0.0));
	vec3 n = normalize(right * flat_way.x + vec3(0.0, flat_way.y, 0.0) + cross(right, vec3(0.0, 1.0, 0.0)) * out_way);
	vec3 colour = seen.rgb * mix(old_tint, young_tint, about.z);
	// The foot of a tree stands in the shade of its neighbours.
	float sky = told.z * mix(0.55, 1.0, about.w);
	ALBEDO = far_light(colour, n, sky, world, CAMERA_POSITION_WORLD, 0.25, 0.0);
}
