// Surface of the modular weapon parts (assets/art/3d/weapons/parts). The GLB brings UVs in
// metres, V along the weapon, and four masks in the vertex colour: R exposed edge, G open air,
// B grime, A ground steel. The shared tileable surfaces (assets/art/3d/weapons/surfaces) bring
// the grain: detail R tone, G roughness, B height, plus a normal map. Edges are rubbed bare
// where the grain stands out, dirt stays where pieces meet, and the bevel ground by the smith
// is bright steel whatever the metal behind it.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D detail_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
// Tiles per metre across and along the grain.
uniform vec2 tiles = vec2(4.0, 4.0);
uniform vec3 colour : source_color = vec3(0.5);
// Colour the grain leans to where it is light and where it is dark.
uniform vec3 light_colour : source_color = vec3(0.6);
uniform vec3 dark_colour : source_color = vec3(0.3);
uniform float contrast : hint_range(0.0, 3.0) = 1.0;
uniform float roughness : hint_range(0.0, 1.0) = 0.6;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform float relief : hint_range(0.0, 3.0) = 1.0;

group_uniforms wear;
uniform vec3 worn_colour : source_color = vec3(0.7);
uniform float worn_roughness : hint_range(0.0, 1.0) = 0.4;
uniform float wear : hint_range(0.0, 1.0) = 0.6;
uniform vec3 grime_colour : source_color = vec3(0.12, 0.09, 0.06);
uniform float grime : hint_range(0.0, 1.0) = 0.6;

group_uniforms ground_steel;
uniform vec3 ground_colour : source_color = vec3(0.88, 0.89, 0.89);
uniform float ground_roughness : hint_range(0.0, 1.0) = 0.26;

group_uniforms glow;
// Light held inside resin, wax and warden traces.
uniform vec3 inner_colour : source_color = vec3(0.0);
uniform float inner_energy = 0.0;

void fragment() {
	vec2 uv = UV * tiles;
	vec3 detail = texture(detail_map, uv).rgb;
	// A second, larger reading breaks the repetition on long shafts.
	float broad = texture(detail_map, uv * vec2(0.37, 0.23) + 0.31).r - 0.5;
	float tone = clamp((detail.r - 0.5) * contrast + broad * contrast * 0.45, -0.5, 0.5);
	vec3 base = mix(colour, light_colour, clamp(tone * 2.0, 0.0, 1.0));
	base = mix(base, dark_colour, clamp(-tone * 2.0, 0.0, 1.0));
	float rough = roughness + (detail.g - 0.5) * 0.9;

	float edge = smoothstep(0.17, 0.42, COLOR.r + (detail.b - 0.5) * 0.35 + broad * 0.25) * wear;
	base = mix(base, worn_colour * (1.0 + tone * 0.5), edge);
	rough = mix(rough, worn_roughness, edge * 0.8);

	float closed = clamp((1.0 - COLOR.g) * 1.25 - 0.12 + (0.5 - detail.b) * 0.25, 0.0, 1.0);
	float dirt = clamp(closed * grime + COLOR.b * (0.75 - tone), 0.0, 1.0);
	base = mix(base, grime_colour, dirt * 0.85);
	rough = mix(rough, 0.92, dirt * 0.7);

	float ground = smoothstep(0.35, 0.65, COLOR.a + (detail.r - 0.5) * 0.25);
	base = mix(base, ground_colour * (1.0 + tone * 0.45), ground);
	rough = mix(rough, ground_roughness + (detail.g - 0.5) * 0.7, ground);

	ALBEDO = base;
	ROUGHNESS = clamp(rough, 0.08, 1.0);
	METALLIC = max(metallic * (1.0 - dirt * 0.8), ground * 0.55);
	NORMAL_MAP = texture(relief_map, uv).rgb;
	NORMAL_MAP_DEPTH = relief * (1.0 - ground * 0.5);
	AO = mix(1.0, COLOR.g, 0.85);
	AO_LIGHT_AFFECT = 0.35;
	EMISSION = inner_colour * inner_energy * (0.45 + detail.b) * (0.5 + COLOR.g * 0.5);
}
