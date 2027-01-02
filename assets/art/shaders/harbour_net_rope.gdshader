shader_type spatial;
// The two ropes of a fishing net, its corks and its leads: each point knows its place on the net
// (UV) and how far it stands from there (VERTEX: along the edge, and two ways out of it).

#include "res://assets/art/shaders/harbour_net.gdshaderinc"

const float STEP = 0.02;

varying vec3 tint;
varying float along_it;

void vertex() {
	vec3 on = net_at(UV + vec2(STEP, 0.0)) - net_at(UV - vec2(STEP, 0.0));
	on = length(on) > 1e-6 ? normalize(on) : vec3(1.0, 0.0, 0.0);
	vec3 side = cross(on, abs(on.y) < 0.95 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0));
	side = normalize(side);
	vec3 up = cross(side, on);
	along_it = UV.x * size.x + VERTEX.x;
	tint = COLOR.rgb;
	VERTEX = net_at(UV) + on * VERTEX.x + up * VERTEX.y + side * VERTEX.z;
	NORMAL = normalize(on * NORMAL.x + up * NORMAL.y + side * NORMAL.z);
}

void fragment() {
	float strands = 0.5 + 0.5 * sin(along_it * 420.0);
	ALBEDO = tint * mix(0.8, 1.1, strands);
	ROUGHNESS = 0.9;
	SPECULAR = 0.25;
}
