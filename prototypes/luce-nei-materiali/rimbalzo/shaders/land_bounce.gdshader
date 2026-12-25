// PROTOTYPE - NOT FOR PRODUCTION
// Ground, plaster and stone of the test scene, under the light of the lands with the bounce.
shader_type spatial;

#include "res://shaders/ramp_bounce.gdshaderinc"

uniform vec3 paint;
uniform sampler2D map : filter_linear, hint_default_white;
uniform float grain = 0.16;

varying vec3 v_world;
varying float v_ground;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float cloudy(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), f.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), f.x), f.y);
	float b = mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), f.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), f.x), f.y);
	return mix(a, b, f.z);
}

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_ground = bounce_ground_at(v_world);
}

void fragment() {
	float wash = cloudy(v_world * 0.7) * 0.5 + cloudy(v_world * 2.6) * 0.3 + cloudy(v_world * 11.0) * 0.2;
	ALBEDO = paint * texture(map, UV).rgb * (1.0 + (wash - 0.5) * grain * 4.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	vec3 normal = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	v_bounce = bounce_light(v_world, normal, v_ground);
	v_bounce_share = bounce_share(normal) * bounce_trade;
	IRRADIANCE = bounce_ambient(v_bounce_share);
}
