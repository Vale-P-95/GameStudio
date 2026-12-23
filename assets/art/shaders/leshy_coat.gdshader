// The body of the leshy: skin, coat and leaves painted under the same three-tone light as the
// trees around him (storybook_bark.gdshader). With the plain material he was a black shape as soon
// as he stood in the shade of the cedars, where the trees keep their colour and he lives.
shader_type spatial;

uniform sampler2D skin_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D skin_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
// R = occlusion, G = roughness.
uniform sampler2D skin_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_depth : hint_range(0.0, 2.0) = 1.0;
// Strength of the wet point of light: only the eyes have it.
uniform float glint : hint_range(0.0, 4.0) = 0.0;

group_uniforms ramp;
// Warmer than on the trees: a violet shade turns his moss and wool to grey.
uniform vec3 shadow_tint : source_color = vec3(0.74, 0.70, 0.72);
uniform vec3 mid_tint : source_color = vec3(1.0, 0.96, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.25, 1.04);

void fragment() {
	vec3 orm = texture(skin_orm, UV).rgb;
	ALBEDO = texture(skin_tex, UV).rgb * mix(0.55, 1.0, orm.r);
	NORMAL_MAP = texture(skin_normal, UV).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = orm.g;
	SPECULAR = 0.0;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0);
	// In full shade the side turned to the sky still reads rounder than the other.
	vec3 shade = shadow_tint * mix(0.72, 1.12, lit);
	float sun = lit * ATTENUATION;
	vec3 tone = mix(shade, mid_tint, smoothstep(0.08, 0.36, sun));
	tone = mix(tone, light_tint, smoothstep(0.46, 0.82, sun));
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
	float shine = pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 120.0);
	SPECULAR_LIGHT += LIGHT_COLOR * shine * glint * mix(0.4, 1.0, ATTENUATION);
}
