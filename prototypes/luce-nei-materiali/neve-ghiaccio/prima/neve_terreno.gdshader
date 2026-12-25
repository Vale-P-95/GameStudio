// PROTOTYPE - NOT FOR PRODUCTION
// Today's snow on the ground: the paint of Terrain3D and the ramp of terrain_quality.gd
// (STORYBOOK_LIGHT) with the tones of floe_dressing.json, without the layers of other lands.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

uniform sampler2D snow_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D snow_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 tint = vec3(0.80, 0.90, 1.10);
uniform float metres = 9.0;
uniform vec3 ground_shadow = vec3(0.38, 0.50, 0.82);
uniform vec3 ground_mid = vec3(0.76, 0.86, 1.0);
uniform vec3 ground_light = vec3(1.03, 1.01, 1.03);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 plain = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 share = abs(plain) * abs(plain);
	share /= share.x + share.y + share.z;
	vec3 p = at / metres;
	ALBEDO = tint * (texture(snow_albedo, p.xz).rgb * share.y + texture(snow_albedo, p.xy).rgb * share.z
			+ texture(snow_albedo, p.zy).rgb * share.x);
	vec2 bend = texture(snow_normal, p.xz).rg * 2.0 - 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(plain + vec3(bend.x, 0.0, bend.y) * 0.8 * share.y, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	float t1 = smoothstep(0.08, 0.34, lit);
	float t2 = smoothstep(0.46, 0.82, lit);
	vec3 tone = mix(mix(ground_shadow, ground_mid, t1), ground_light, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
