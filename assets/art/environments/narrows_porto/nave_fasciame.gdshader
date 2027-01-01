shader_type spatial;
// The planking of the wreck. Where the alpha of the vertex colour is 1 it is bare weathered oak in
// that tint; the lower it goes, the more of the plank still wears the colour: ochre, pitch, salt,
// weed. The coat comes off in flakes, first on the raised grain, so no texture is painted for it.

uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normali : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D macchie : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 legno_nudo : source_color = vec3(0.80, 0.765, 0.70);
uniform float rilievo = 1.1;
uniform float bordo = 0.07;

void fragment() {
	vec3 wood = texture(colore, UV).rgb;
	vec3 worn = texture(orm, UV).rgb;
	float covered = 1.0 - COLOR.a;
	float grain = dot(wood, vec3(0.3333));
	float flakes = texture(macchie, UV * vec2(0.9, 0.33)).r * 0.6 + texture(macchie, UV * vec2(3.1, 1.1)).g * 0.4;
	float holds = flakes * 0.75 + (0.45 - grain) * 0.9 + 0.12;
	float coat = smoothstep(1.0 - covered - bordo, 1.0 - covered + bordo, holds + 0.05) * step(0.02, covered);
	vec3 bare = wood * mix(COLOR.rgb, legno_nudo, smoothstep(0.0, 0.05, covered));
	vec3 painted = COLOR.rgb * mix(0.45, 1.25, smoothstep(0.1, 0.5, grain));
	ALBEDO = mix(bare, painted, coat);
	NORMAL_MAP = texture(normali, UV).xyz;
	NORMAL_MAP_DEPTH = rilievo * mix(1.0, 0.65, coat);
	ROUGHNESS = clamp(worn.g - coat * 0.10, 0.3, 1.0);
	AO = worn.r;
	AO_LIGHT_AFFECT = 0.3;
	SPECULAR = 0.4;
}
