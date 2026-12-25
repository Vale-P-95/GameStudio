// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;

// Texture2DRD gives the sRGB view only when source_color is asked for
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D surface_tex : filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
	vec2 surf = texture(surface_tex, UV).rg;  // r roughness, g openness, 0.8 = neutral
	ALBEDO = texture(albedo_tex, UV).rgb;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	ROUGHNESS = surf.r;
	SPECULAR = 0.5 * surf.g;
	AO = surf.g / 0.8;
}
