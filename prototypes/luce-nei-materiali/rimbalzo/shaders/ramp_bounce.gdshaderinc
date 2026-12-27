// PROTOTYPE - NOT FOR PRODUCTION
// The three-tone light of the storybook lands, plus the light sent back by near things.
// As today (oggi/storybook_ramp.gdshaderinc) but for the lines marked BOUNCE. The shader that
// includes it fills v_bounce and v_bounce_share, in its fragment or in its vertex (land_bounce).
#include "res://shaders/bounce_light.gdshaderinc"
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.27, 1.10);

// How much of the flat shade gives way to the real light where a surface sees the ground.
uniform float bounce_trade : hint_range(0.0, 1.0) = 1.0;
varying vec3 v_bounce;
varying float v_bounce_share;

void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	vec3 tone = mix(shadow_tint, mid_tint, smoothstep(0.10, 0.32, lit));
	tone = mix(tone, light_tint, smoothstep(0.48, 0.78, lit));
	// BOUNCE: only for the sun or the moon the field was made for, never for lamps.
	if (LIGHT_IS_DIRECTIONAL) {
		tone -= shadow_tint * v_bounce_share * (1.0 - smoothstep(0.10, 0.32, lit));
		tone += v_bounce;
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
