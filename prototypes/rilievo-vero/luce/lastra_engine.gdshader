// PROTOTYPE - NOT FOR PRODUCTION
// Same slab lit by the engine: what the relief looks like without our light().
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "relief_light.gdshaderinc"
#include "lastra_common.gdshaderinc"
void fragment() {
	vec2 uv = slab_uv(UV);
	vec3 n = normalize(macro_n);
	vec3 tx, ty;
	relief_frame(VERTEX, uv, n, tx, ty);
	vec4 bump = texture(nr, uv);
	vec3 slope = bump.xyz * 2.0 - 1.0;
	NORMAL = normalize(tx * slope.x - ty * slope.y + n * slope.z);
	ALBEDO = texture(col, uv).rgb;
	ROUGHNESS = bump.a;
}
