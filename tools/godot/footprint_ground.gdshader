// A test ground, snow on one side and mud on the other, that reads the footprints as the terrain
// would (tools/godot/footprint_shots.gd).
shader_type spatial;

#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"
#include "res://src/rendering/footprint_ground.gdshaderinc"

uniform sampler2D snow : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D mud : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D snow_bent : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D mud_bent : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 snow_tint : source_color = vec3(1.0);
uniform vec3 mud_tint : source_color = vec3(1.0);
// Off to measure what the prints cost.
uniform bool with_prints = true;

varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 at = place.xz / 3.0;
	float is_mud = smoothstep(-0.15, 0.15, place.x + sin(place.z * 1.7) * 0.2);
	ALBEDO = mix(texture(snow, at).rgb * snow_tint, texture(mud, at).rgb * mud_tint, is_mud);
	vec3 bent = mix(texture(snow_bent, at).rgb, texture(mud_bent, at).rgb, is_mud) * 2.0 - 1.0;
	float rough = mix(0.9, 0.7, is_mud);
	vec3 normal = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(bent.x, 0.0, -bent.y) * 0.5);
	if (with_prints) {
		footprints_on(place, CAMERA_POSITION_WORLD, VIEW_MATRIX, ALBEDO, normal, rough);
	}
	NORMAL = normal;
	ROUGHNESS = rough;
	SPECULAR = 0.25;
}
