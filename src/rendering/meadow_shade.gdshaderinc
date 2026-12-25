// Reads the shade field of a meadow (MeadowShade): the shape of the tufts and the sun left at
// four heights inside the grass. Layer 0 is fine and near, layer 1 coarse and far.
uniform sampler2DArray ms_field : filter_linear, repeat_enable;
uniform sampler2DArray ms_light : filter_linear, repeat_enable;
// Mean and spread of the sun on the heads of the grass, a few metres around.
uniform sampler2DArray ms_even : filter_linear, repeat_enable;
// Metres across each layer; 0 means no field.
uniform vec2 ms_span = vec2(0.0);
// Distances from the eye where the near layer gives way to the far one, and the far one ends (m).
uniform vec4 ms_fade = vec4(18.0, 25.0, 88.0, 112.0);
uniform float ms_blade_shade : hint_range(0.0, 1.0) = 0.0;
uniform float ms_ground_shade : hint_range(0.0, 1.0) = 0.0;
uniform float ms_shape : hint_range(0.0, 1.0) = 1.0;
// How far the light, and the blades themselves, follow the side of a tuft.
uniform float ms_turn : hint_range(0.0, 3.0) = 2.2;
// How much the blades of a tuft share one light.
uniform float ms_together : hint_range(0.0, 1.0) = 1.0;
// What the light of the sun is multiplied by on the tops and in the hollows of the meadow, and what
// brings the mean back to that of the meadow without the field.
uniform vec3 ms_top = vec3(1.42, 1.18, 0.60);
uniform vec3 ms_hollow = vec3(0.52, 0.36, 0.68);
uniform float ms_level = 1.0;
// How far the pigment of the deepest blades turns to violet (0-1).
uniform float ms_violet : hint_range(0.0, 1.0) = 0.0;
// How much of the difference from one blade to the next is smoothed away (0-1).
uniform float ms_calm : hint_range(0.0, 1.0) = 1.0;
// How much the seed heads, and every blade far away, take the colour of their tuft (0-1).
uniform float ms_ears : hint_range(0.0, 1.0) = 0.7;
uniform float ms_far : hint_range(0.0, 1.0) = 0.6;
// How far down its own height a blade follows the shade (0 = all of it as its tip).
uniform float ms_depth : hint_range(0.0, 1.0) = 0.0;
// Least width of a blade on the screen (pixels) and against its own width, however it is turned:
// seen from the side it would be thinner than a pixel and flicker.
uniform float ms_pixel : hint_range(0.0, 3.0) = 1.5;
uniform float ms_side : hint_range(0.0, 1.0) = 0.4;
// What stands behind a blade, against its own colour: a blade drawn wider than it is takes a part of
// it, or the meadow would close its hollows and turn paler as it goes away.
uniform vec3 ms_behind = vec3(0.72, 0.63, 0.65);
uniform float ms_splay : hint_range(0.0, 1.5) = 0.6;

float ms_shown(float away) {
	return ms_span.x > 0.0 ? 1.0 - smoothstep(ms_fade.z, ms_fade.w, away) : 0.0;
}

// On the ground the shade thins out slowly, or its end would draw a ring around the viewer.
float ms_ground_shown(float away) {
	return ms_span.x > 0.0 ? 1.0 - smoothstep(ms_fade.y, ms_fade.w, away) : 0.0;
}

// Slope of the tufts (xy) and growth of the blades (z) at a point of the world.
vec3 ms_tuft(vec2 at, float away) {
	float far = smoothstep(ms_fade.x, ms_fade.y, away);
	vec3 found = vec3(0.0);
	if (far < 1.0) {
		found += textureLod(ms_field, vec3(at / ms_span.x, 0.0), 0.0).gba * (1.0 - far);
	}
	if (far > 0.0) {
		found += textureLod(ms_field, vec3(at / ms_span.y, 1.0), 0.0).gba * far;
	}
	return mix(vec3(0.0, 0.0, 1.0), found, ms_shown(away) * ms_shape);
}

// Sun left (0-1) `up` metres over the ground.
float ms_sun(vec2 at, float up, float away) {
	float far = smoothstep(ms_fade.x, ms_fade.y, away);
	vec4 t = vec4(0.0);
	if (far < 1.0) {
		t += textureLod(ms_light, vec3(at / ms_span.x, 0.0), 0.0) * (1.0 - far);
	}
	if (far > 0.0) {
		t += textureLod(ms_light, vec3(at / ms_span.y, 1.0), 0.0) * far;
	}
	float left = mix(t.x, t.y, clamp(up / 0.25, 0.0, 1.0));
	left = mix(left, t.z, clamp((up - 0.25) / 0.4, 0.0, 1.0));
	return mix(left, t.w, clamp((up - 0.65) / 0.75, 0.0, 1.0));
}

// The same sun measured against the grass around: 0 = as bright as the mean, 1 = one spread more.
float ms_relief(vec2 at, float up, float away) {
	float far = smoothstep(ms_fade.x, ms_fade.y, away);
	vec2 even = mix(textureLod(ms_even, vec3(at / ms_span.x, 0.0), 0.0).rg,
		textureLod(ms_even, vec3(at / ms_span.y, 1.0), 0.0).rg, far);
	return clamp((ms_sun(at, up, away) - even.x) / max(even.y, 0.10), -2.4, 1.6);
}

float ms_hollowness(float ms_high) {
	return smoothstep(0.0, 1.9, -ms_high);
}

// Light moved from the hollows to the tops: gold there, violet here.
vec3 ms_moved(float ms_high) {
	vec3 tops = mix(vec3(1.0), ms_top, max(ms_high, 0.0));
	return tops * mix(vec3(1.0), ms_hollow, ms_hollowness(ms_high));
}

// Metres to add to an edge of a blade, across the line of sight, so that it never gets thinner than
// it should: `edge` = the way from the middle of the blade to that edge in the world, as long as the
// blade is wide there, `sight` = the way from the eye, `pixel` = metres of a pixel at that distance.
vec2 ms_widened(vec2 edge, vec2 sight, float pixel) {
	vec2 across = normalize(vec2(-sight.y, sight.x) + vec2(1e-5, 0.0));
	float wide = dot(edge, across);
	float least = max(ms_pixel * pixel * 0.5, ms_side * length(edge));
	return across * (wide < 0.0 ? -1.0 : 1.0) * max(least - abs(wide), 0.0);
}

// Which share of the blades so drawn is really there. The same for all those at one distance: told
// blade by blade, or along a blade, it would flicker. The patches have wider blades farther off.
float ms_there(float away, float pixel) {
	return min(1.0, (0.005 + 0.00045 * away) / max(ms_pixel * pixel * 0.5, 1e-6));
}
