// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
// Test material: albedo + roughness in BC7, normal in BC5, all through the page cache.
//VARIANT

#include "res://virtual_texture.gdshaderinc"

uniform sampler2D vt_table : filter_nearest_mipmap, repeat_disable;
uniform sampler2DArray vt_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray vt_normal : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 uv_scale = vec2(1.0);
uniform int view_mode = 0; // 1 = pixels at page edges, 2 = missing levels.

void fragment() {
	vec2 uv = UV * uv_scale;
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
#ifdef TWO_READS
	vec4 surface = vt_sample_two(vt_table, vt_albedo, uv, dx, dy);
	vec2 normal = vt_sample_two(vt_table, vt_normal, uv, dx, dy).xy;
#else
	VtTile tile = vt_locate(vt_table, uv, dx, dy);
	vec4 surface = vt_read(vt_albedo, tile);
	vec2 normal = vt_read(vt_normal, tile).xy;
#endif
	ALBEDO = surface.rgb;
	ROUGHNESS = surface.a;
	NORMAL_MAP = vec3(normal, 1.0);
	if (view_mode > 0) {
		VtTile probe = vt_locate(vt_table, uv, dx, dy);
		vec2 pages = vec2(textureSize(vt_table, 0) >> int(probe.found));
		vec2 edge = abs(fract(uv * pages + 0.5) - 0.5) / max(fwidth(uv * pages), vec2(1e-6));
		float on_edge = step(min(edge.x, edge.y), 1.0);
		float missing = clamp((probe.found - max(floor(probe.wanted), 0.0)) / 4.0, 0.0, 1.0);
		ALBEDO = vec3(0.0);
		SPECULAR = 0.0;
		EMISSION = view_mode == 1 ? vec3(on_edge) : vec3(missing);
	}
}
