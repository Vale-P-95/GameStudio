// Slate of the Floe (concept 172): the lichen rock of the 3D library turned navy, laid from three
// sides with the depth of its breaks, with snow where the mesh says so and on every ledge that looks up.
// Vertex colour of the pieces: R = light and dark of the block, G = snow.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/ground_foot.gdshaderinc"
#include "res://assets/art/shaders/floe_triplanar.gdshaderinc"
#include "res://assets/art/shaders/library_rock.gdshaderinc"

uniform sampler2D snow_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
// Value of the rock (linear) that the slate colour was tuned on.
uniform float rock_value = 0.157;
// Grey slate, warm in the sun: the sky and the shade make it blue, as on the board of the camp.
uniform vec3 slate : source_color = vec3(0.72, 0.69, 0.71);
uniform float slate_gain = 2.0;
uniform vec3 snow_light : source_color = vec3(0.90, 0.93, 0.97);
uniform vec3 snow_shade : source_color = vec3(0.66, 0.76, 0.92);

varying vec3 at;
varying vec3 facing;
varying float over_ground;

void vertex() {
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	over_ground = foot_over(at, -1000.0);
}

void fragment() {
	vec3 normal = normalize(facing);
	vec3 share = pow(abs(normal), vec3(6.0));
	share /= share.x + share.y + share.z;
	vec3 sight = -VIEW * mat3(VIEW_MATRIX);
	vec3 bump;
	float sunlit;
	vec4 near = library_rock(at, normal, sight, sun_glint.xyz, length(VERTEX), bump, sunlit);
	// The same rock four times wider breaks the repeat.
	vec3 p = -at / library_metres * 0.27 + 0.37;
	vec3 wide = three_ways(library_albedo, p, dFdx(p), dFdy(p), share).rgb;
	const vec3 GREY = vec3(0.3, 0.55, 0.15);
	float mean = dot(textureLod(library_albedo, vec2(0.5), ROCK_MEAN).rgb, GREY);
	// The rock as a value: the colour is the slate's, with a little of its lichen.
	float stone = dot(mix(wide, near.rgb, 0.7), GREY) * rock_value / max(mean, 0.01);
	vec3 hue = near.rgb / max(dot(near.rgb, GREY), 0.02);
	vec3 paint = slate * mix(vec3(1.0), hue, library_hue) * pow(stone, 1.15) * slate_gain
		* mix(0.60, 1.35, clamp((COLOR.r - 0.45) * 1.1, 0.0, 1.0));
	// Snow: what the mesh asks for, broken along the blocks, plus thin ledges.
	float height = near.a;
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
	vec3 bent = normalize(normal + bump * (1.0 - snow * 0.6));
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	ROUGHNESS = mix(0.72, 0.85, snow);
	SPECULAR = 0.3;
	AO = rock_shade(mix(sunlit, 1.0, snow * 0.5));
	AO_LIGHT_AFFECT = 0.8;
	vec2 foot = foot_touch(at, -1000.0, over_ground, facing, 1.0, length(VERTEX));
	if (foot.x + foot.y > 0.0) {
		ALBEDO = mix(ALBEDO, foot_heaped, foot.x) * mix(vec3(1.0), foot_line, foot.y);
		ROUGHNESS = mix(ROUGHNESS, 0.9, foot.x);
		NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, foot.x * foot_land.w));
	}
}
