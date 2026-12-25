// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
// Writes the level that the card really reads: red with a plain filter, green with an anisotropic
// one, blue by the formula. 16 is added because a picture cannot hold negative numbers well.
render_mode unshaded, fog_disabled;

uniform sampler2D plain_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D sharp_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tiles = 1.0;

void fragment() {
	vec2 at = UV * tiles;
	vec2 texels = at * vec2(textureSize(plain_map, 0));
	vec2 step_x = dFdx(texels);
	vec2 step_y = dFdy(texels);
	float by_formula = 0.5 * log2(max(max(dot(step_x, step_x), dot(step_y, step_y)), 1e-12));
	vec3 level = vec3(
		textureQueryLod(plain_map, at).y, textureQueryLod(sharp_map, at).y, by_formula);
	// The two reads make the maps belong to the material; they weigh nothing.
	float nothing = (texture(plain_map, at).r + texture(sharp_map, at).r) * 1e-9;
	ALBEDO = max(level + 16.0 + nothing, vec3(0.01));
}
