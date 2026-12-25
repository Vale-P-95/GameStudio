shader_type spatial;
// PROTOTYPE - NOT FOR PRODUCTION
// Material of a carved piece. The mesh holds the big forms; vertex normals are those of the SMOOTH
// surface, so the full normal map applies once; the horizon maps add the fine shadows.

#include "res://luce/relief_light.gdshaderinc"

uniform sampler2D col_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nr_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D or0 : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D or1 : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float relief = 1.0; // 0 = as today: colour and normal map only
uniform float clay = 0.0; // 1 = one grey, to judge the forms

varying float carved; // 1 on the relief, 0 on the skirts
varying float open_sky; // light that reaches the inside of an open tile
varying vec4 horizon_lo;
varying vec4 horizon_hi;
varying vec3 axis_u;
varying vec3 axis_v;
varying vec3 axis_n;

void vertex() {
	carved = COLOR.r;
	open_sky = COLOR.g;
}

void fragment() {
	vec4 nr = texture(nr_map, UV);
	vec3 t = normalize(TANGENT);
	vec3 b = normalize(BINORMAL);
	vec3 n = normalize(NORMAL);
	vec3 m = nr.xyz * 2.0 - 1.0;
	m.xy *= carved;
	ALBEDO = mix(texture(col_map, UV).rgb, vec3(0.45), clay) * mix(0.3, 1.0, open_sky);
	ROUGHNESS = nr.a;
	SPECULAR = 0.35;
	NORMAL = normalize(t * m.x + b * m.y + n * max(m.z, 0.05));
	vec4 lo;
	vec4 hi;
	relief_horizon(or0, or1, UV, dFdx(UV), dFdy(UV), lo, hi);
	float k = relief * carved;
	horizon_lo = lo * k;
	horizon_hi = hi * k;
	axis_u = t;
	axis_v = -b;
	axis_n = n;
	AO = mix(1.0, relief_sky(lo, hi), k) * open_sky;
	AO_LIGHT_AFFECT = 0.0;
}


void light() {
	float shade = ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		// Two views of the same shadow: the darker one wins, they are never multiplied.
		shade = min(shade, relief_sun(horizon_lo, horizon_hi, relief_to_texture(LIGHT, axis_u, axis_v, axis_n), RELIEF_SOFT));
	}
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * nl * shade / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float a = max(ROUGHNESS * ROUGHNESS, 0.01);
	float nh = max(dot(NORMAL, h), 0.0);
	float d = nh * nh * (a * a - 1.0) + 1.0;
	float nv = max(dot(NORMAL, VIEW), 0.05);
	float g = 0.25 / mix(nl * nv, 1.0, a);
	float f = 0.028 + 0.972 * pow(1.0 - max(dot(LIGHT, h), 0.0), 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * nl * shade * SPECULAR_AMOUNT * f * g * a * a / (PI * d * d);
}
