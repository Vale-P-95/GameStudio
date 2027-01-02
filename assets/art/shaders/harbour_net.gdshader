shader_type spatial;
// The yarn of a fishing net: diamonds of tarred hemp, as thick as they are near by, and as much of
// the picture as they cover far away.
render_mode cull_disabled;

#include "res://assets/art/shaders/harbour_net.gdshaderinc"

uniform vec3 yarn : source_color = vec3(0.17, 0.115, 0.07);
// From knot to knot across a diamond, thickness of the yarn and of its knots (m).
uniform float opening = 0.085;
uniform float thick = 0.0042;
uniform float knotted = 0.0075;

const float STEP = 0.02;

void vertex() {
	vec3 along = net_at(UV + vec2(STEP, 0.0)) - net_at(UV - vec2(STEP, 0.0));
	vec3 down = net_at(UV + vec2(0.0, STEP)) - net_at(UV - vec2(0.0, STEP));
	vec3 faces = cross(along, down);
	NORMAL = length(faces) > 1e-6 ? normalize(faces) : vec3(0.0, 0.0, 1.0);
	VERTEX = net_at(UV);
}

void fragment() {
	vec2 at = UV * size / opening;
	vec2 slant = vec2(at.x + at.y, at.x - at.y);
	vec2 off = abs(fract(slant) - 0.5);
	vec2 wide = max(fwidth(slant), 1e-5);
	float half_yarn = thick / opening * 0.7;
	// Never thinner than what a pixel can show: thinner, it covers less of it.
	vec2 cover = clamp((max(half_yarn, 0.0) - off) / wide + 0.5, 0.0, 1.0);
	cover = mix(cover, vec2(half_yarn * 2.0), smoothstep(0.35, 0.8, wide));
	float knot = clamp((knotted / opening - length(off)) / max(wide.x, wide.y) + 0.5, 0.0, 1.0);
	float all = max(1.0 - (1.0 - cover.x) * (1.0 - cover.y), knot);
	float twist = 0.5 + 0.5 * sin((at.x - at.y) * 90.0);
	ALBEDO = yarn * mix(1.0, mix(0.7, 1.25, twist), 1.0 - smoothstep(0.02, 0.1, wide.x));
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
	BACKLIGHT = yarn * 0.3;
	ALPHA = all;
	ALPHA_HASH_SCALE = 1.0;
}
