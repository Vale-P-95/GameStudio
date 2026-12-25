// PROTOTYPE - NOT FOR PRODUCTION
// Slab of the proofs: the same maps on a flat plane or on real dense geometry (rise > 0).
uniform sampler2D col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D height_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D or0 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D or1 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 repeat_uv = vec2(1.0);
uniform float turn = 0.0; // turn of the UV, radians
uniform float mirror = 1.0;
uniform float rise = 0.0; // metres of real displacement
uniform float use_relief = 1.0;
uniform float mip_softness = 1.0;
uniform float near_softness = 0.03;
uniform vec2 frame_sign = vec2(1.0); // deliberately wrong axes, to prove the test can fail

vec2 slab_uv(vec2 uv) {
	uv = (uv - 0.5) * repeat_uv;
	uv.x *= mirror;
	return mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * uv + 0.5;
}

varying vec3 macro_n;

void vertex() {
	macro_n = (MODELVIEW_NORMAL_MATRIX * NORMAL);
	if (rise > 0.0) {
		VERTEX += NORMAL * (textureLod(height_map, slab_uv(UV), 0.0).r - 1.0) * rise;
	}
}
