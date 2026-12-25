// PROTOTYPE - NOT FOR PRODUCTION
// The smallest complete fragment(): copy this to use the relief light elsewhere.
void fragment() {
	vec2 uv = slab_uv(UV);
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	vec3 n = normalize(macro_n);
	vec3 tx, ty;
	relief_frame(VERTEX, uv, n, tx, ty);
	vec4 bump = textureGrad(nr, uv, dx, dy);
	vec3 slope = bump.xyz * 2.0 - 1.0;
	NORMAL = normalize(tx * slope.x - ty * slope.y + n * slope.z); // +Y map: up the image
	ALBEDO = textureGrad(col, uv, dx, dy).rgb;
	ROUGHNESS = bump.a;
	SPECULAR = 0.5;
	vec4 lo, hi;
	relief_horizon(or0, or1, uv, dx, dy, lo, hi);
	relief_scale(lo, hi, use_relief);
	float soft = mix(near_softness, relief_softness(or0, lo, hi, dx, dy, near_softness), mip_softness);
	RELIEF_SETUP(lo, hi, tx * frame_sign.x, ty * frame_sign.y, n, soft)
}
