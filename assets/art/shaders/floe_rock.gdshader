// Slate of the Floe (concept 172): the shared 4K mountain rock turned navy, laid from three
// sides, with snow where the mesh says so and on every ledge that looks up.
// Vertex colour of the pieces: R = light and dark of the block, G = snow.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"
#include "res://assets/art/shaders/floe_triplanar.gdshaderinc"

uniform sampler2D rock_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rock_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D snow_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 6.0;
uniform vec3 slate : source_color = vec3(0.58, 0.63, 0.78);
uniform vec3 snow_light : source_color = vec3(0.90, 0.93, 0.97);
uniform vec3 snow_shade : source_color = vec3(0.66, 0.76, 0.92);

varying vec3 at;
varying vec3 facing;

void vertex() {
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 normal = normalize(facing);
	vec3 share = pow(abs(normal), vec3(6.0));
	share /= share.x + share.y + share.z;
	// The beds dip and wander, or the painted blocks would stand in rows like a wall.
	vec3 p = -at / metres;
	p.y += dot(p.xz, vec2(0.42, 0.30)) + 0.16 * sin(p.x * 3.1 + p.z * 2.3);
	p.xz += 0.12 * sin(p.y * 2.7 + vec2(0.0, 1.9)) + p.y * vec2(0.22, -0.18);
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 rock = three_ways(rock_albedo, p, dx, dy, share).rgb;
	vec3 wide = three_ways(rock_albedo, p * 0.27 + 0.37, dx * 0.27, dy * 0.27, share).rgb;
	vec3 bump = three_bumps(rock_normal, p, dx, dy, share);
	// The painted rock as a value: no moss green on the ice coast, the colour is the slate's.
	float stone = dot(mix(wide, rock, 0.7), vec3(0.3, 0.55, 0.15));
	vec3 paint = slate * pow(stone, 1.15) * 1.25 * mix(0.55, 1.45, clamp((COLOR.r - 0.45) * 1.1, 0.0, 1.0));
	// Snow: what the mesh asks for, broken along the blocks, plus thin ledges.
	float height = clamp(stone * 3.0, 0.0, 1.0);
	float ledge = smoothstep(0.78, 0.95, normal.y + (height - 0.5) * 0.35);
	float snow = smoothstep(0.35, 0.65, COLOR.g + (height - 0.5) * 0.45 * step(0.02, COLOR.g) * step(COLOR.g, 0.98));
	snow = max(snow, ledge * 0.9);
	vec3 white = snow_shade;
	// The snow texture is read only where some snow lies.
	vec3 drift = at / 4.0;
	vec3 drift_dx = dFdx(drift);
	vec3 drift_dy = dFdy(drift);
	if (snow > 0.0) {
		float grain = dot(three_ways(snow_albedo, drift, drift_dx, drift_dy, share).rgb, vec3(0.33));
		white = mix(snow_shade, snow_light, clamp(normal.y * 0.8 + (grain - 0.7) * 0.8, 0.0, 1.0));
	}
	// Hoar frost in the clefts near the top faces.
	float hoar = (1.0 - smoothstep(0.05, 0.3, height)) * smoothstep(0.0, 0.5, normal.y) * 0.6;
	ALBEDO = mix(mix(paint, snow_shade, hoar), white, snow);
	vec3 bent = normalize(normal + bump * 2.2 * (1.0 - snow * 0.85));
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	ROUGHNESS = mix(0.72, 0.85, snow);
	SPECULAR = 0.3;
}
