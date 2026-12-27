// Birds that circle high over a place, moved wholly on the graphics card: each one follows the
// ring of its flock, wanders off it, banks in the turns and beats its wings in bouts. They are
// always there, far up, so none is ever seen to come out of nothing.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, shadows_disabled;

#include "res://src/levels/wildlife/critter_motion.gdshaderinc"

// Half axes of the ring (m) and its heading (radians).
uniform vec3 ring = vec3(40.0, 25.0, 0.0);
// Turns of the ring in the hour after which the shader clock starts again: a whole number.
uniform float laps = 120.0;
// How far the birds stray from the ring, sideways and in height (m).
uniform vec2 stray = vec2(8.0, 4.0);
// Share of the ring the flock is spread over, 1 = all around.
uniform float spread : hint_range(0.0, 1.0) = 1.0;
// Share of the time the wings beat; the rest is a glide.
uniform float beating : hint_range(0.0, 1.0) = 0.35;
// How far they are out, 0..1: they climb away and return one after the other.
uniform float out_now : hint_range(0.0, 1.0) = 1.0;
uniform float climb = 40.0;

const float HOUR = 3600.0;

vec3 place(float turn, vec4 own) {
	float a = turn * TAU;
	float b = own.y * TAU;
	// The wander repeats with the ring, or the loop of the clock would show.
	float wide = 1.0 + (sin(a * 2.0 + b) * 0.6 + sin(a * 3.0 + b * 2.0) * 0.4) * stray.x / max(ring.x, 1.0);
	vec2 p = vec2(cos(a) * ring.x, sin(a) * ring.y) * wide;
	p += vec2(cos(b * 3.0), sin(b * 5.0)) * stray.x * own.z;
	float c = cos(ring.z);
	float s = sin(ring.z);
	float up = (sin(a + b * 2.0) * 0.6 + sin(a * 4.0 + b) * 0.4) * stray.y * 0.6 + (own.z - 0.5) * stray.y;
	return vec3(p.x * c + p.y * s, up, -p.x * s + p.y * c);
}

void vertex() {
	vec4 own = INSTANCE_CUSTOM;
	float turn = TIME * laps / HOUR + own.x * spread;
	float ahead = 0.4 * laps / HOUR;
	vec3 at = place(turn, own);
	vec3 next = place(turn + ahead, own);
	vec3 last = place(turn - ahead, own);
	float shown = smoothstep(own.w * 0.7, own.w * 0.7 + 0.3, out_now);
	at.y += (1.0 - shown) * climb;

	// Bouts of wing beats that fade in and out, longer when the bird climbs.
	float bout = sin(TIME * TAU * floor(500.0 + own.y * 160.0) / HOUR + own.x * TAU);
	float want = beating * 2.0 - 1.0 + (next.y - last.y) * 0.25;
	float beat = smoothstep(-0.35, 0.35, bout + want);
	vec4 drive = vec4(beat, own.y * TAU, 0.0, 0.0);
	VERTEX = critter_move(VERTEX, UV, drive, TIME);

	vec3 forward = normalize(next - last);
	vec3 bend = (next + last) * 0.5 - at;
	bend.y = 0.0;
	vec3 right = normalize(cross(forward, vec3(0.0, 1.0, 0.0)));
	float bank = clamp(dot(bend, right) * 5.0, -0.7, 0.7) + sin(TIME * 0.9 + own.y * 40.0) * 0.06;
	vec3 up = cross(right, forward);
	vec3 tilted_right = right * cos(bank) - up * sin(bank);
	vec3 tilted_up = up * cos(bank) + right * sin(bank);
	mat3 pose = mat3(tilted_right, tilted_up, -forward);
	VERTEX = pose * VERTEX * shown + at;
	NORMAL = pose * NORMAL;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.9;
	SPECULAR = 0.1;
}
