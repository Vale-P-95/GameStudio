// PROTOTYPE - NOT FOR PRODUCTION
// What the small things take from the ground around them (Minuteria): x sky, y sun, 1 = all of it.
uniform sampler2D open_sky : filter_linear, repeat_disable, hint_default_white;
uniform sampler2D open_sky_sharp : filter_nearest, repeat_disable, hint_default_white; // the same
uniform vec2 sun_fall; // where the shadow of a point a metre high falls (m)
uniform vec3 contact_window; // x and z of its corner, 1 / side; all zero: off

vec2 small_light_at(vec2 place) {
	vec2 at = (place - contact_window.xy) * contact_window.z;
	vec2 rim = min(at, 1.0 - at);
	return mix(vec2(1.0), texture(open_sky, at).rg, smoothstep(0.0, 0.10, min(rim.x, rim.y)));
}

// The sun on a point of a thing `high` metres over the ground. Down along the light the point meets
// the ground at a texel that knows its darkest shadow: whose it is, and how far up the light that
// one stands. It counts if it is another, and stands before the point and not after it.
float small_sun_on(vec2 place, float high, float who) {
	vec2 down = place + sun_fall * high;
	vec2 at = (down - contact_window.xy) * contact_window.z;
	vec2 rim = min(at, 1.0 - at);
	if (min(rim.x, rim.y) <= 0.0) {
		return 1.0;
	}
	vec4 found = textureLod(open_sky_sharp, at, 0.0);
	bool other = abs(found.b - floor(who * 255.0) / 255.0) > 0.002;
	bool before = found.a * 0.7 > length(sun_fall) * high + 0.012;
	return other && before ? mix(1.0, textureLod(open_sky, at, 0.0).g, smoothstep(0.0, 0.10, min(rim.x, rim.y))) : 1.0;
}
