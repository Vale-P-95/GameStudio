// PROTOTYPE - NOT FOR PRODUCTION
// Vertices of a cluster, read from textures: the instance says where the cluster starts, VERTEX_ID
// which slot of its strip this is.

uniform usampler2D cluster_places : filter_nearest, repeat_disable;
uniform usampler2D cluster_frames : filter_nearest, repeat_disable;
uniform sampler2D cluster_slots : filter_nearest, repeat_disable;
uniform vec3 cluster_origin;
uniform float cluster_step;

const int CLUSTER_ROW = 4096;

ivec2 cluster_texel(int at) {
	return ivec2(at % CLUSTER_ROW, at / CLUSTER_ROW);
}

// Texel of the vertex. The mesh is at least as long as the strip: the slots left over stand on the
// last one and draw nothing.
ivec2 cluster_vertex(int id, vec4 cluster) {
	int slot = int(cluster.y) + min(id, int(cluster.z) - 1);
	int local = int(texelFetch(cluster_slots, cluster_texel(slot), 0).r * 255.0 + 0.5);
	return cluster_texel(int(cluster.x) + local);
}

vec3 cluster_place(uvec4 parts) {
	return cluster_origin + vec3(parts.xyz) * cluster_step;
}

// Normal, and tangent with its side in w.
void cluster_frame(uvec4 parts, out vec3 normal, out vec4 tangent) {
	uint bits = parts.x | parts.y << 16u;
	vec2 oct = vec2(float(bits & 4095u), float(bits >> 12u & 4095u)) / 4095.0 * 2.0 - 1.0;
	vec3 n = vec3(oct, 1.0 - abs(oct.x) - abs(oct.y));
	float t = max(-n.z, 0.0);
	n.x += n.x >= 0.0 ? -t : t;
	n.y += n.y >= 0.0 ? -t : t;
	n = normalize(n);
	float s = n.z >= 0.0 ? 1.0 : -1.0;
	float a = -1.0 / (s + n.z);
	float b = n.x * n.y * a;
	float turn = float(bits >> 24u & 127u) / 128.0 * TAU;
	vec3 x = vec3(1.0 + s * n.x * n.x * a, s * b, -s * n.x);
	vec3 y = vec3(b, s + n.y * n.y * a, -n.y);
	normal = n;
	tangent = vec4(cos(turn) * x + sin(turn) * y, (bits >> 31u) == 1u ? -1.0 : 1.0);
}
