// Bone and driftwood of the Floe (concept 173): the grain of the shared surfaces from three sides
// over the colour painted in the vertex colours, with their relief.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"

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

void vertex() {
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 normal = normalize(facing);
	vec3 share = pow(abs(normal), vec3(6.0));
	share /= share.x + share.y + share.z;
	vec3 p = -at / metres;
	vec2 limb = vec2(UV.y * 16.0, UV.x * 4.0 / metres);
	vec3 tex = texture(grain_albedo, p.zy).rgb * share.x
			+ texture(grain_albedo, p.xz).rgb * share.y
			+ texture(grain_albedo, p.xy).rgb * share.z;
	if (along_uv) {
		tex = texture(grain_albedo, limb).rgb;
	}
	float detail = clamp(dot(tex, vec3(0.2126, 0.7152, 0.0722)) / mean, 0.35, 2.2);
	vec2 map_x = texture(grain_normal, p.zy).rg - 0.5;
	vec2 map_z = texture(grain_normal, p.xy).rg - 0.5;
	vec2 map_y = texture(grain_normal, p.xz).rg - 0.5;
	vec3 bump = vec3(0.0, map_x.g, map_x.r) * share.x
			+ vec3(map_z.r, map_z.g, 0.0) * share.z
			+ vec3(map_y.r, 0.0, map_y.g) * share.y;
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
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(normal + bump * relief), 0.0)).xyz);
	}
	ALBEDO = COLOR.rgb * mix(1.0, detail, strength) * gain;
	ROUGHNESS = roughness;
}
