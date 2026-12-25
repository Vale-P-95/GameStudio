// PROTOTYPE - NOT FOR PRODUCTION
// Data shared by the generator, the builder and the checker. Little endian, no padding.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

struct V3 {
	float x = 0, y = 0, z = 0;
};
inline V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float length(V3 a) { return std::sqrt(dot(a, a)); }
inline V3 unit(V3 a) {
	float l = length(a);
	return l > 1e-20f ? a * (1.0f / l) : V3{0, 1, 0};
}

// Vertex of the source mesh (the "dense" truth), 56 bytes.
struct SourceVertex {
	V3 at;
	V3 normal;
	V3 tangent;
	float side; // sign of the bitangent
	float u, v;
	float cavity; // 0 deep in a joint, 1 open
	float tint; // 0..1, differs stone by stone
};

struct SourceMesh {
	std::vector<SourceVertex> vertices;
	std::vector<uint32_t> indices;
};

// The instanced mesh of the engine has one surface a length: a cluster goes to the shortest strip
// that holds it.
const int LENGTHS = 6;

// Head of the packed file; the sections follow in this order: nodes, clusters, vertex texels A,
// vertex texels B, strip slots (a byte each).
struct Head {
	uint32_t magic = 0x50415247; // "GRAP"
	uint32_t version = 2;
	uint32_t nodes = 0;
	uint32_t clusters = 0;
	uint32_t vertices = 0;
	uint32_t slots = 0;
	uint32_t triangles = 0;
	uint32_t roots = 0; // one per level of the hierarchy, at the start of the nodes
	uint32_t depth = 0; // passes needed to reach the deepest leaf
	uint32_t source_triangles = 0;
	uint32_t source_vertices = 0;
	float step = 0; // metres of one unit of a packed position
	float origin[3] = {};
	float size[3] = {};
	uint32_t lengths[LENGTHS] = {}; // slots, rising
	uint32_t shares[LENGTHS] = {}; // clusters of each
	uint32_t spare[2] = {};
};
static_assert(sizeof(Head) == 128, "head");

// Node of the hierarchy of groups. Leaf: `first`/`count` are clusters, else nodes.
struct Node {
	float centre[3];
	float radius;
	float error; // metres, worst of what is below
	uint32_t first;
	uint32_t count; // high bit: leaf
	uint32_t spare;
};
static_assert(sizeof(Node) == 32, "node");
const uint32_t LEAF = 0x80000000u;

struct PackedCluster {
	float cull[4]; // sphere around its own triangles
	float finer[4]; // sphere of the group it replaces, the same bytes that group's node has
	float finer_error; // metres; 0 for the source geometry
	uint32_t cone; // axis and cutoff, 4 x snorm8
	uint32_t vertex_first; // 24 bits first vertex, 8 bits triangles - 1
	uint32_t strip_first; // 24 bits first slot, 8 bits half the slots - 1
};
static_assert(sizeof(PackedCluster) == 48, "cluster");

inline void fail(const char *why) {
	fprintf(stderr, "error: %s\n", why);
	exit(1);
}

inline void save_source(const std::string &path, const SourceMesh &mesh) {
	FILE *f = fopen(path.c_str(), "wb");
	if (!f) {
		fail("cannot write the source mesh");
	}
	uint32_t n[2] = {uint32_t(mesh.vertices.size()), uint32_t(mesh.indices.size())};
	fwrite(n, 4, 2, f);
	fwrite(mesh.vertices.data(), sizeof(SourceVertex), n[0], f);
	fwrite(mesh.indices.data(), 4, n[1], f);
	fclose(f);
}

inline SourceMesh load_source(const std::string &path) {
	SourceMesh mesh;
	FILE *f = fopen(path.c_str(), "rb");
	uint32_t n[2] = {};
	if (!f || fread(n, 4, 2, f) != 2) {
		fail("cannot read the source mesh");
	}
	mesh.vertices.resize(n[0]);
	mesh.indices.resize(n[1]);
	if (fread(mesh.vertices.data(), sizeof(SourceVertex), n[0], f) != n[0] || fread(mesh.indices.data(), 4, n[1], f) != n[1]) {
		fail("short source mesh");
	}
	fclose(f);
	return mesh;
}
