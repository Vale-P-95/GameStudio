// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
// Reference: the same maps as whole textures.
//VARIANT

#include "res://virtual_texture.gdshaderinc"

uniform sampler2D full_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D full_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 uv_scale = vec2(1.0);

vec4 read(sampler2D map, vec2 uv, vec2 dx, vec2 dy) {
#ifdef VT_SHADER_PROBES
	vec2 along, across;
	vt_axes(dx, dy, along, across);
	int count = vt_probe_count(along, across);
	float level = log2(max(length(across) * float(textureSize(map, 0).x), 1e-6));
	vec4 sum = vec4(0.0);
	for (int i = 0; i < count; i++) {
		sum += textureLod(map, uv + along * ((float(i) + 0.5) / float(count) - 0.5), max(level, 0.0));
	}
	return sum / float(count);
#elif defined(EXPLICIT_GRAD)
	return textureGrad(map, uv, dx, dy);
#else
	return texture(map, uv);
#endif
}

void fragment() {
	vec2 uv = UV * uv_scale;
	vec4 surface = read(full_albedo, uv, dFdx(uv), dFdy(uv));
	ALBEDO = surface.rgb;
	ROUGHNESS = surface.a;
	NORMAL_MAP = vec3(read(full_normal, uv, dFdx(uv), dFdy(uv)).xy, 1.0);
}
