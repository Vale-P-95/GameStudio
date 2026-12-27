// PROTOTYPE - NOT FOR PRODUCTION
// Shows the bare shadow: horizon (rise 0) or shadow map on real geometry (rise > 0).
// view_frame 1: red/green = agreement of the derivative frame with TANGENT and -BINORMAL.
shader_type spatial;
render_mode ambient_light_disabled;
#include "light_setup.gdshaderinc"
#include "lastra_common.gdshaderinc"
uniform float view_frame = 0.0;
void fragment() {
	vec2 uv = slab_uv(UV);
	vec3 n = normalize(macro_n);
	vec3 tx, ty;
	relief_frame(VERTEX, uv, n, tx, ty);
	vec4 lo, hi;
	relief_horizon(or0, or1, uv, dFdx(uv), dFdy(uv), lo, hi);
	ALBEDO = vec3(1.0);
	NORMAL = n;
	RELIEF_SETUP(lo, hi, tx * frame_sign.x, ty * frame_sign.y, n, near_softness)
	ALBEDO = vec3(1.0);
	if (view_frame > 0.5) {
		ALBEDO = vec3(0.0);
		EMISSION = vec3(dot(tx, TANGENT) * 0.5 + 0.5, dot(ty, -BINORMAL) * 0.5 + 0.5, 0.0);
	}
}
void light() {
	float v = rise > 0.0 ? ATTENUATION : relief_attenuation(LIGHT, 1.0, true, 0.0,
			relief_lo, relief_hi, relief_tx, relief_ty, relief_n, relief_soft);
	DIFFUSE_LIGHT += vec3(v);
}
