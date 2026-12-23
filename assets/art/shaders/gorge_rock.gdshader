// Sculpted walls of a damp gorge (design/levels/cedar-deep/gen_gorge_rock.py): upright slate with
// light edges, dark clefts and thick moss on the ledges and the rim.
// Vertex colour: R = tone of the slab, G = clefts, B = moss.
shader_type spatial;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

// Rock: colour with the height in alpha, normal with the roughness in alpha. Moss: the same.
uniform sampler2D rock_albedo : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D rock_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D moss_albedo : source_color, repeat_enable, filter_linear_mipmap;
uniform float rock_metres = 3.0;
uniform float moss_metres = 1.5;
uniform vec3 rock_tint = vec3(1.0);
uniform vec3 moss_light : source_color = vec3(0.50, 0.55, 0.22);
uniform vec3 moss_deep : source_color = vec3(0.16, 0.24, 0.14);
uniform vec3 ink_color : source_color = vec3(0.20, 0.14, 0.14);
uniform float relief = 1.0;
// More or less moss than the sculpted mesh asks for.
uniform float moss_gain : hint_range(-0.5, 0.5) = 0.0;
// 1 where the alpha of the vertex colour fades the rock to black (the depth of a cave).
uniform float depth_fade : hint_range(0.0, 1.0) = 0.0;

varying vec3 v_world;
varying vec3 v_normal;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

vec4 three_ways(sampler2D map, vec3 at, vec3 share) {
	return texture(map, at.zy) * share.x + texture(map, at.xz) * share.y + texture(map, at.xy) * share.z;
}

void fragment() {
	vec3 normal = normalize(v_normal);
	vec3 share = pow(abs(normal), vec3(5.0));
	share /= share.x + share.y + share.z;
	float eye = length(VERTEX);
	float near = 1.0 - smoothstep(25.0, 70.0, eye);
	vec3 at = -v_world / rock_metres;
	vec4 rock = three_ways(rock_albedo, at, share);
	vec4 coarse = three_ways(rock_albedo, at * 0.23 + 0.31, share);
	float side = v_world.x * 0.8 + v_world.z * 0.6;
	float fold = patch_wash(vec2(side * 1.7, v_world.y * 0.14)) * 0.6;
	fold += patch_wash(vec2(side * 4.9, v_world.y * 0.33 + 4.0)) * 0.4;
	// Close by the drawing of the texture, from afar the one of the big folds.
	vec3 paint = mix(coarse.rgb, rock.rgb, 0.45 + 0.30 * near) * rock_tint;
	float value = COLOR.r * 0.5 + (0.5 - fold) * 0.9;
	paint *= mix(0.62, 1.45, smoothstep(-0.05, 0.60, value));
	float cleft = smoothstep(0.15, 0.85, COLOR.g);
	paint = mix(paint, ink_color * 0.8, cleft * 0.78);
	// Moss: thick on what looks up, in tongues that hang down the wall.
	vec4 cushion = three_ways(moss_albedo, v_world / moss_metres, share);
	float tuft = dot(cushion.rgb, vec3(0.33));
	float wash = patch_wash(v_world.xz * 0.7 + v_world.y * 0.23);
	float tongue = patch_wash(vec2(side * 2.3, v_world.y * 0.35 + 21.0));
	float grown = COLOR.b + moss_gain + (tongue - 0.5) * 0.55 + (cushion.a - 0.5) * 0.45 - cleft * 0.15;
	float moss = smoothstep(0.42, 0.56, grown);
	vec3 green = mix(moss_deep, moss_light, clamp(tuft * 1.3 + (wash - 0.5) * 0.5 + (normal.y - 0.4) * 0.35, 0.0, 1.0));
	green = mix(green, cushion.rgb, 0.6);
	paint = mix(paint, green, moss);
	paint *= 1.0 - 0.45 * smoothstep(0.30, 0.42, grown) * (1.0 - moss);
	ALBEDO = ground_pigment(paint) * mix(1.0, COLOR.a, depth_fade);
	// Relief of the texture, laid on the normal of the mesh.
	vec2 bump_x = texture(rock_normal, at.zy).rg * 2.0 - 1.0;
	vec2 bump_z = texture(rock_normal, at.xy).rg * 2.0 - 1.0;
	vec3 bump = vec3(0.0, bump_x.y, bump_x.x) * share.x + vec3(bump_z.x, bump_z.y, 0.0) * share.z;
	vec3 bent = normalize(normal + bump * relief * near * (1.0 - moss * 0.7));
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	AO = 1.0 - cleft * 0.6;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
