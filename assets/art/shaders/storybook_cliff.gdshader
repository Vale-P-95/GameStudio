// Rock faces and debris built by tools/blender/rocks/make_cliff.py. The colour of the beds
// follows the height in the world, so the same layers run through all the pieces of a wall.
// Vertex colour: R = tone of the block, G = cavity (cracks, joints), B = random per bed.
shader_type spatial;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"
#include "res://assets/art/shaders/library_rock.gdshaderinc"

uniform vec3 light_color : source_color = vec3(0.82, 0.67, 0.50);
uniform vec3 mid_color : source_color = vec3(0.69, 0.52, 0.39);
uniform vec3 dark_color : source_color = vec3(0.49, 0.35, 0.31);
uniform vec3 top_color : source_color = vec3(0.72, 0.62, 0.36);
uniform vec3 ink_color : source_color = vec3(0.29, 0.188, 0.129);
uniform float bed_metres = 1.6;
// 0 = beds of a dry plateau, 1 = the upright folds and hanging moss of a damp forest gorge.
uniform float folds : hint_range(0.0, 1.0) = 0.0;
uniform float ink_strength : hint_range(0.0, 1.0) = 0.5;

varying vec3 v_world;
varying vec3 v_up;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_up = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	float side = v_world.x * 0.8 + v_world.z * 0.6;
	float eye = length(VERTEX);
	float bed = v_world.y / bed_metres + patch_wash(v_world.xz * 0.05) * 1.6;
	float layer = floor(bed);
	float ease = smoothstep(0.0, 0.18, fract(bed));
	float tone = mix(patch_hash(vec2(layer - 1.0, 7.0)), patch_hash(vec2(layer, 7.0)), ease);
	vec3 paint = mix(mid_color, light_color, smoothstep(0.25, 0.85, tone));
	paint = mix(paint, dark_color, smoothstep(0.55, 1.0, COLOR.r) * 0.45);
	paint = mix(paint, light_color, smoothstep(0.35, 0.0, COLOR.r) * 0.30);
	// Washes of pigment, then pen strokes along the beds and stains that run down.
	float wash = patch_wash(vec2(side * 0.9, v_world.y * 1.3)) * 0.6;
	wash += patch_wash(vec2(side * 3.1, v_world.y * 3.7)) * 0.4;
	paint *= 0.80 + 0.40 * wash;
	float near = 1.0 - smoothstep(18.0, 60.0, eye);
	// The strokes of the pen give way to the breaks of a rock of the library.
	near *= 1.0 - library_share;
	float stroke = patch_wash(vec2(side * 1.6, v_world.y * 13.0));
	paint *= 1.0 - 0.22 * smoothstep(0.62, 0.78, stroke) * near * (1.0 - folds);
	float stain = patch_wash(vec2(side * 2.4, v_world.y * 0.25 + 9.0));
	float upright = 1.0 - smoothstep(0.15, 0.55, v_up.y);
	paint = mix(paint, dark_color, smoothstep(0.62, 0.86, stain) * upright * 0.45);
	if (folds > 0.0) {
		float fold = patch_wash(vec2(side * 1.9, v_world.y * 0.16)) * 0.65;
		fold += patch_wash(vec2(side * 5.3, v_world.y * 0.4 + 4.0)) * 0.35;
		paint = mix(paint, dark_color, smoothstep(0.48, 0.70, fold) * upright * folds * 0.75);
		paint = mix(paint, light_color * 1.12, smoothstep(0.42, 0.26, fold) * upright * folds * 0.45);
		float moss = patch_wash(vec2(side * 2.7, v_world.y * 0.55 + 21.0));
		paint = mix(paint, top_color * (0.7 + 0.4 * wash), smoothstep(0.62, 0.74, moss) * folds * 0.6);
	}
	// One drawing in world space for all the pieces of a wall.
	vec3 bump = vec3(0.0);
	float sunlit = 1.0;
	float height = 0.5;
	if (library_share > 0.0) {
		vec3 sight = -VIEW * mat3(VIEW_MATRIX);
		vec4 rock = library_rock(v_world, v_up, sight, sun_glint.xyz, eye, bump, sunlit);
		paint = rock_paint(paint, rock);
		height = mix(0.5, rock.a, library_share);
	}
	// Dust and dry grass rest on the ledges.
	float ledge = smoothstep(0.55, 0.85, v_up.y + (wash - 0.5) * 0.35 + (0.5 - height) * 0.25);
	paint = mix(paint, top_color * (0.85 + 0.3 * wash), ledge * 0.75);
	float cavity = smoothstep(0.25, 0.95, COLOR.g);
	paint = mix(paint, ink_color, cavity * 0.62);
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float line = smoothstep(0.76, 0.92, rim) * (1.0 - smoothstep(14.0, 45.0, eye));
	ALBEDO = mix(ground_pigment(paint), ink_color, line * ink_strength);
	if (library_share > 0.0) {
		NORMAL = rock_normal(NORMAL, mat3(1.0), VIEW_MATRIX, bump * (1.0 - ledge * 0.5));
	}
	AO = (1.0 - cavity * 0.5) * rock_shade(sunlit);
	AO_LIGHT_AFFECT = 0.8 * library_share;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
