// Ploughed soil of FieldRows. Vertex colour: R = height on the ridge (0 furrow, 1 crest),
// G = random clod, B = fades to 0 at the border of the field.
shader_type spatial;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

uniform vec3 crest_color : source_color = vec3(0.66, 0.44, 0.28);
uniform vec3 furrow_color : source_color = vec3(0.33, 0.22, 0.19);
uniform vec3 straw_color : source_color = vec3(0.80, 0.64, 0.36);

varying vec3 v_world;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float eye = length(VERTEX);
	float near = 1.0 - smoothstep(20.0, 60.0, eye);
	float broad = patch_wash(v_world.xz * 0.09);
	float crumb = patch_noise(v_world.xz * 5.0) * 0.6 + patch_noise(v_world.xz * 14.0) * 0.4;
	vec3 paint = mix(furrow_color, crest_color, smoothstep(0.10, 0.80, COLOR.r + (crumb - 0.5) * 0.35));
	paint *= 0.78 + 0.34 * broad + 0.20 * COLOR.g;
	paint *= mix(1.0, 0.72 + 0.56 * crumb, near);
	// Straw of the last harvest, left in short strokes.
	float straw = smoothstep(0.76, 0.84, patch_wash(vec2(v_world.x * 7.0 + v_world.z * 3.0, v_world.z * 34.0 - v_world.x * 15.0)));
	paint = mix(paint, straw_color, straw * 0.6 * near * smoothstep(0.25, 0.7, broad));
	paint = mix(straw_color * (0.7 + 0.4 * crumb), paint, smoothstep(0.0, 0.35, COLOR.b + (crumb - 0.5) * 0.4));
	// Crumbs catch the light: a small relief from the screen derivatives.
	float bump = (crumb * 0.05 + patch_noise(v_world.xz * 2.1) * 0.05) * near;
	vec3 along_x = dFdx(VERTEX);
	vec3 along_y = dFdy(VERTEX);
	vec3 cross_x = cross(along_y, NORMAL);
	vec3 cross_y = cross(NORMAL, along_x);
	float area = dot(along_x, cross_x);
	NORMAL = normalize(abs(area) * NORMAL - sign(area) * (dFdx(bump) * cross_x + dFdy(bump) * cross_y));
	ALBEDO = ground_pigment(paint);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	AO = mix(0.6, 1.0, COLOR.r);
}
