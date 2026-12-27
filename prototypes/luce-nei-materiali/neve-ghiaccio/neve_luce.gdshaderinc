// PROTOTYPE - NOT FOR PRODUCTION
// The light of snow, shared by the ground (path marched in the height field) and by the bodies
// (path baked on the vertices). The including shader fills the varyings in fragment().
uniform vec3 to_sun = vec3(0.0, 1.0, 0.0);
// Colour of the sky light on open ground: the ambient colour times its energy, linear.
uniform vec3 sky_light = vec3(0.3);
// Tones of the Floe ground (floe_dressing.json).
uniform vec3 tone_shadow = vec3(0.38, 0.50, 0.82);
uniform vec3 tone_mid = vec3(0.76, 0.86, 1.0);
uniform vec3 tone_light = vec3(1.03, 1.01, 1.03);
// Kubelka-Munk scattering of the snow (1/m): density over 6.4 grains. fresh snow is
// 250 and glows only in the last centimetre of a lip; 12 is the same snow in a storybook, where
// ten centimetres stand for one or two metres (the ice has its own `metre_scale`).
uniform float turn_back = 12.0;
uniform float onward_amount : hint_range(0.0, 1.0) = 0.6;
uniform bool glints = true;
uniform float glint_strength = 3.0;

// Light of the sun that comes out here after crossing the snow, share of the light of the sun.
varying vec3 crossed;
// 1 where the snow itself does not stand between this point and the sun.
varying float own_sun;
varying vec3 hollow_tone;
varying vec3 sun_bounce;
varying float sparkle;
varying float onwards;

float glint_field(vec3 at, vec3 normal, vec3 eye, float away) {
	if (!glints || away > 14.0) {
		return 0.0;
	}
	vec3 half_way = normalize(to_sun + eye);
	float pixel = away * 0.0012;
	float shown = glint(at, half_way, pixel, 0.022) + glint(at + 5.7, half_way, pixel, 0.051);
	return shown * (1.0 - smoothstep(6.0, 14.0, away)) * step(0.0, dot(normal, to_sun));
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (!LIGHT_IS_DIRECTIONAL) {
		// Lamps keep the ramp of the game: a flame has no path of its own.
		float near = clamp(facing * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
		vec3 paint = mix(mix(tone_shadow, tone_mid, smoothstep(0.08, 0.34, near)), tone_light,
				smoothstep(0.46, 0.82, near));
		DIFFUSE_LIGHT += LIGHT_COLOR * paint * clamp(ATTENUATION * 4.0, 0.0, 1.0) * (1.0 / PI);
	} else {
		// ATTENUATION was read where the ray leaves the snow (LIGHT_VERTEX): it only knows of
		// other things in the way. The shade of the snow on itself is `own_sun`.
		float lit = clamp(facing * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION * own_sun;
		float t1 = smoothstep(0.08, 0.34, lit);
		float t2 = smoothstep(0.46, 0.82, lit);
		vec3 tone = mix(mix(tone_shadow * hollow_tone, tone_mid, t1), tone_light * onwards, t2);
		// What crosses the snow fills the shade towards the lit tone and never goes past it.
		vec3 fill = clamp((crossed + sun_bounce) * ATTENUATION, vec3(0.0), vec3(1.0));
		tone += max(tone_light - tone, vec3(0.0)) * fill;
		DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
		SPECULAR_LIGHT += LIGHT_COLOR * sparkle * glint_strength * ATTENUATION * own_sun * (1.0 / PI);
	}
}
