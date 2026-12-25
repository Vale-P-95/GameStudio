// Glacier ice of the Floe (concept 172): the shared glacier ice from three sides over the gradient
// painted in the vertex colours, a pale rim where the eye grazes it and snow on the flat tops.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/floe_triplanar.gdshaderinc"

uniform sampler2D ice_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ice_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 3.0;
// Linear mean of the albedo texture: the vertex colour keeps its value.
uniform vec3 mean = vec3(0.042, 0.22, 0.50);
uniform vec3 rim_colour : source_color = vec3(0.72, 0.90, 1.0);
uniform vec3 snow_colour : source_color = vec3(0.82, 0.89, 0.98);
uniform float inner_light = 0.16;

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
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	// The veins seen a little under the surface slide as the eye moves: depth inside the ice.
	vec3 eye = normalize(at - CAMERA_POSITION_WORLD);
	vec4 top = three_ways(ice_albedo, p, dx, dy, share);
	vec3 q = (-at - eye * 0.35) / (metres * 1.9) + 0.43;
	vec4 deep = three_ways(ice_albedo, q, dFdx(q), dFdy(q), share);
	vec3 bump = three_bumps(ice_normal, p, dx, dy, share);
	vec3 tex = mix(top.rgb, deep.rgb, 0.4);
	vec3 detail = clamp(tex / mean, vec3(0.3), vec3(2.6));
	vec3 base = COLOR.rgb * mix(vec3(1.0), detail, 0.55);
	base = mix(base, tex * 1.5, 0.3);
	vec3 bent = normalize(normal + bump * 1.4);
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	float grazing = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float snow = smoothstep(0.86, 0.97, normal.y + (dot(top.rgb, vec3(0.33)) - 0.35) * 0.3);
	ALBEDO = mix(mix(base, rim_colour, grazing * 0.55), snow_colour, snow * 0.85);
	ROUGHNESS = mix(0.16, 0.8, snow);
	SPECULAR = 0.6;
	EMISSION = base * inner_light * (1.0 - snow) + rim_colour * grazing * 0.06;
}
