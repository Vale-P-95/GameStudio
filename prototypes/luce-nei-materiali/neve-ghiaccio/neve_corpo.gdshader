// PROTOTYPE - NOT FOR PRODUCTION
// Snow as a body: drifts with an overhang, caps on rocks and roofs. The path of the light comes
// from the four bytes baked on every vertex (path_bake.gd), no texture read for it.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

#include "res://comune/light_path.gdshaderinc"
#include "res://inside.gdshaderinc"
#include "res://neve_luce.gdshaderinc"

uniform sampler2D snow_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 tint = vec3(0.80, 0.90, 1.10);
uniform float metres = 9.0;
// Metres of the full scale of the bytes.
uniform float span = 1.2;
// One byte of thickness (COLOR.a) in place of the field, to compare.
uniform bool cheap = false;

varying vec3 at;
varying vec3 facing_out;
varying vec4 field;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing_out = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	field = path_unpack(CUSTOM0, span);
	field.xyz = mat3(MODEL_MATRIX) * field.xyz;
}

void fragment() {
	vec3 normal = normalize(facing_out);
	vec3 share = abs(normal) * abs(normal);
	share /= share.x + share.y + share.z;
	vec3 p = at / metres;
	vec3 paint = texture(snow_albedo, p.xz).rgb * share.y + texture(snow_albedo, p.xy).rgb * share.z
			+ texture(snow_albedo, p.zy).rgb * share.x;
	ALBEDO = clamp(paint * tint, vec3(0.0), vec3(0.95));
	vec3 eye = normalize(CAMERA_POSITION_WORLD - at);
	vec3 endless = clamp(textureLod(snow_albedo, vec2(0.5), 12.0).rgb * tint, vec3(0.02), vec3(0.93));
	vec3 fall = fall_of(endless, turn_back);

	float facing = dot(normal, to_sun);
	float depth = path_depth(field, to_sun);
	if (cheap) {
		depth = facing < 0.0 ? COLOR.a * span / max(-facing, 0.2) : 0.0;
	}
	own_sun = smoothstep(-0.12, 0.05, facing);
	crossed = slab_through(endless, fall, depth) * (max(-facing, 0.0) * 0.85 + 0.15);
	crossed *= 1.0 - own_sun;
	LIGHT_VERTEX = VERTEX + (VIEW_MATRIX * vec4(to_sun * (depth + 0.15) * (1.0 - own_sun), 0.0)).xyz;

	// Sky: from above on what looks up, through the snow under a lip, and off the ground.
	float up = normal.y * 0.5 + 0.5;
	vec3 through_sky = slab_through(endless, fall, cheap ? COLOR.a * span : path_depth(field, vec3(0.0, 1.0, 0.0)));
	vec3 off_ground = endless * 0.8;
	vec3 sky = mix(off_ground * 0.75 + through_sky * 0.25, vec3(1.0), up);
	IRRADIANCE = vec4(sky_light * sky, 1.0);
	hollow_tone = sky;
	sun_bounce = vec3(0.0);
	crossed *= mix(1.0, min(snow_onward(-dot(to_sun, eye), 0.5), 1.6), onward_amount);
	onwards = mix(1.0, min(snow_onward(-dot(to_sun, eye), clamp(facing, 0.0, 1.0)), 1.9), onward_amount);
	sparkle = glint_field(at, normal, eye, distance(CAMERA_POSITION_WORLD, at));
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
