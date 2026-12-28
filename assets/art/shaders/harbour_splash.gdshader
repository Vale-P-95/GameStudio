shader_type spatial;
// Where a drop hits: a crown of water that opens and falls back in a tenth of a second. Each one has
// its own time and, at every beat, a new place in the square around the eye, on whatever stands
// highest there: ground, roof, barrel or stair, never under an arch.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;

#include "res://assets/art/shaders/harbour_roofs.gdshaderinc"

uniform float rain : hint_range(0.0, 1.0) = 1.0;
// Side of the square (m), centre ahead of the eye, seconds between a splash and the next.
uniform float around = 18.0;
uniform float every = 0.42;
uniform float sea_level = -0.3;

global uniform vec3 sky_farside;

varying flat float age;
varying flat float kind;
varying flat float seen;

float dice(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	float who = float(INSTANCE_ID);
	float beat = TIME / every + dice(vec2(who, 1.0));
	float turn = mod(floor(beat), 997.0);
	kind = dice(vec2(who, turn + 5.0));
	// A crown lives for a third of its beat.
	age = fract(beat) * 3.0;
	vec2 middle = CAMERA_POSITION_WORLD.xz + CAMERA_DIRECTION_WORLD.xz * around * 0.4;
	vec2 cast = vec2(dice(vec2(who + 0.5, turn)), dice(vec2(turn, who + 0.7))) * around;
	// The square slides with the eye without dragging the places along.
	vec2 at = cast + around * floor((middle - cast) / around + 0.5);
	float ground = highest_over(at);
	vec3 foot = vec3(at.x, ground + 0.012, at.y);
	float far = length(CAMERA_POSITION_WORLD - foot);
	seen = step(age, 1.0) * step(dice(vec2(who, 9.0)), rain) * step(sea_level, ground);
	seen *= smoothstep(0.5, 1.5, far) * (1.0 - smoothstep(around * 0.6, around * 0.85, far));
	float tall = mix(0.05, 0.11, kind) * mix(0.6, 1.0, rain);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), CAMERA_POSITION_WORLD - foot));
	vec3 world = foot + (side * VERTEX.x * 1.5 + vec3(0.0, VERTEX.y + 0.5, 0.0)) * tall * step(0.001, seen);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	vec2 at = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float up = 4.0 * age * (1.0 - age);
	// The rim of the crown, low and wide, and the beads that leave it on their own arcs.
	float reach = 0.12 + 0.35 * age;
	float rim = smoothstep(0.1, 0.0, abs(length(at * vec2(1.0, 2.2)) - reach)) * (1.0 - age) * 0.7;
	float beads = 0.0;
	for (int i = 0; i < 6; i++) {
		float a = dice(vec2(kind * 91.0, float(i)));
		float way = (float(i) + a) / 3.0 - 1.0;
		vec2 bead = vec2(way * (0.15 + 0.75 * age), up * mix(0.4, 0.92, a) * (1.0 - 0.45 * abs(way)));
		beads = max(beads, smoothstep(0.1, 0.03, length((at - bead) * vec2(1.4, 1.0))));
	}
	ALBEDO = sky_farside * 1.5;
	ALPHA = clamp(rim + beads * 0.8, 0.0, 1.0) * seen * 0.75;
}
