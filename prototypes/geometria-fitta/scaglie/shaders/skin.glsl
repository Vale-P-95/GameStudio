#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// Moves the vertices of a host with its bones, as the engine does for its own copy (the engine
// gives no access to that one). Rigid hosts pass here once.

layout(local_size_x = 64) in;

struct Vertex {
	float x, y, z;
	uint normal; // octahedron, 2 x 16 bits
	uint uv; // 2 x 16 bits, in the range given by the frame
	uint bones; // 4 x 8 bits
	uint weights_xy; // 4 x 16 bits
	uint weights_zw;
};

layout(set = 0, binding = 0, std430) restrict readonly buffer Vertices { Vertex v[]; } vertices;
layout(set = 0, binding = 1, std430) restrict writeonly buffer Skinned { vec4 v[]; } skinned;
layout(set = 0, binding = 2, std430) restrict readonly buffer Frame { vec4 row[]; } frame;
layout(push_constant, std430) uniform Push { uint count; uint first_bone; uint rigid; uint pad; } push;

vec3 unfold(uint packed) {
	vec2 f = unpackUnorm2x16(packed) * 2.0 - 1.0;
	vec3 n = vec3(f, 1.0 - abs(f.x) - abs(f.y));
	float t = clamp(-n.z, 0.0, 1.0);
	n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0.0)));
	return normalize(n);
}

void main() {
	uint id = gl_GlobalInvocationID.x;
	if (id >= push.count) {
		return;
	}
	Vertex v = vertices.v[id];
	vec4 place = vec4(v.x, v.y, v.z, 1.0);
	vec3 normal = unfold(v.normal);
	if (push.rigid == 0u) {
		vec4 weights = vec4(unpackUnorm2x16(v.weights_xy), unpackUnorm2x16(v.weights_zw));
		vec4 r0 = vec4(0.0);
		vec4 r1 = vec4(0.0);
		vec4 r2 = vec4(0.0);
		for (uint i = 0u; i < 4u; i++) {
			uint at = push.first_bone + ((v.bones >> (i * 8u)) & 255u) * 3u;
			r0 += frame.row[at] * weights[i];
			r1 += frame.row[at + 1u] * weights[i];
			r2 += frame.row[at + 2u] * weights[i];
		}
		place = vec4(dot(r0, place), dot(r1, place), dot(r2, place), 1.0);
		normal = normalize(vec3(dot(r0.xyz, normal), dot(r1.xyz, normal), dot(r2.xyz, normal)));
	}
	skinned.v[id * 2u] = place;
	skinned.v[id * 2u + 1u] = vec4(normal, 0.0);
}
