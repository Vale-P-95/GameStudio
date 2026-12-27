// Bone and driftwood of the Floe (concept 173): the grain of the shared surfaces from three sides
// over the colour painted in the vertex colours, with their relief.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/ground_foot.gdshaderinc"
#include "res://assets/art/shaders/floe_triplanar.gdshaderinc"
#ifdef KIT_SWAY
#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/kit_sway.gdshaderinc"
#endif

uniform sampler2D grain_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grain_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 2.0;
// Linear luminance of the albedo texture: the vertex colour keeps its value.
uniform float mean = 0.3;
uniform float strength = 0.7;
uniform float gain = 0.86;
uniform float relief = 1.2;
uniform float roughness = 0.82;
// Trunks and roots: the kit UVs follow the limb (U along it over the 0.4 wide wood strip of the
// atlas, V around it over its 0.0625 height), so the bark runs with the wood.
uniform bool along_uv = false;

varying vec3 at;
varying vec3 facing;
varying float over_ground;

void vertex() {
#ifdef KIT_SWAY
	kit_sway(VERTEX, NORMAL, MODEL_MATRIX, TIME);
#endif
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	over_ground = foot_over(at, -1000.0);
}

void fragment() {
	vec3 normal = normalize(facing);
	vec3 share = pow(abs(normal), vec3(6.0));
	share /= share.x + share.y + share.z;
	vec3 p = -at / metres;
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	// Bark reads along the limb alone, bone from the three sides: never both.
	vec3 tex;
	if (along_uv) {
		tex = texture(grain_albedo, vec2(UV.y * 16.0, UV.x * 4.0 / metres)).rgb;
	} else {
		tex = three_ways(grain_albedo, p, dx, dy, share).rgb;
	}
	float detail = clamp(dot(tex, vec3(0.2126, 0.7152, 0.0722)) / mean, 0.35, 2.2);
	if (along_uv) {
		// The furrows of the bark as relief, from the slope of its own shade on screen.
		vec3 across = dFdx(VERTEX);
		vec3 down = dFdy(VERTEX);
		vec3 r1 = cross(down, NORMAL);
		vec3 r2 = cross(NORMAL, across);
		float area = dot(across, r1);
		float deep = detail * 0.004 * relief;
		vec3 slope = sign(area) * (dFdx(deep) * r1 + dFdy(deep) * r2);
		NORMAL = normalize(abs(area) * NORMAL - slope);
	} else {
		vec3 bump = three_bumps(grain_normal, p, dx, dy, share);
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(normal + bump * relief), 0.0)).xyz);
	}
	ALBEDO = COLOR.rgb * mix(1.0, detail, strength) * gain;
	ROUGHNESS = roughness;
	vec2 foot = foot_touch(at, -1000.0, over_ground, facing, 0.4, length(VERTEX));
	if (foot.x + foot.y > 0.0) {
		ALBEDO = mix(ALBEDO, foot_heaped, foot.x) * mix(vec3(1.0), foot_line, foot.y);
		ROUGHNESS = mix(ROUGHNESS, 0.9, foot.x);
		NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, foot.x * foot_land.w));
	}
}
