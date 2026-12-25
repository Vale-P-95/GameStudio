// Vertices of a cluster, read from textures: the instance says where the cluster starts, VERTEX_ID
// which corner of which of its triangles this is.

uniform usampler2D cluster_places : filter_nearest, repeat_disable;
uniform usampler2D cluster_frames : filter_nearest, repeat_disable;
uniform usampler2D cluster_corners : filter_nearest, repeat_disable;
uniform vec3 cluster_origin;
uniform float cluster_step;

const int CLUSTER_ROW = 4096;

ivec2 cluster_texel(int at) {
	return ivec2(at % CLUSTER_ROW, at / CLUSTER_ROW);
}

// Texel of the vertex. The mesh has room for the largest cluster: what is left over folds on the
// last triangle, on one point, and draws nothing.
ivec2 cluster_vertex(int id, vec4 cluster) {
	int triangle = id / 3;
	int corner = id % 3;
	int count = int(cluster.z);
	if (triangle >= count) {
		triangle = count - 1;
		corner = 0;
	}
	uvec2 parts = texelFetch(cluster_corners, cluster_texel(int(cluster.y) + triangle), 0).rg;
	// The source winds counterclockwise, the engine clockwise: the last two change places.
	uint local = corner == 0 ? parts.r & 255u : (corner == 1 ? parts.g : parts.r >> 8u);
	return cluster_texel(int(cluster.x) + int(local));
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
