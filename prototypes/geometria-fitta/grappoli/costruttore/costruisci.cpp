// PROTOTYPE - NOT FOR PRODUCTION
// Turns a dense mesh into clusters with a crack-free hierarchy of detail, packed for the GPU, and
// checks on the CPU that any cut of the hierarchy is closed.
//   costruisci build <in.src> <out.grap> [normal weight]
//   costruisci check <out.grap> <in.src>
//   costruisci dense <in.src> <out.dense>   the source as arrays the engine loads, to compare
#include "formato.h"
#include "strisce.h"
#include "meshoptimizer.h"
#define CLUSTERLOD_IMPLEMENTATION
#include "clusterlod.h"
#include <algorithm>
#include <atomic>
#include <map>
#include <thread>

const size_t MOST_TRIANGLES = 128; // of a cluster
const size_t STRIP_CARE = 64; // width of the search for short strips: twice as wide, 1% shorter
const int THREADS = 3;
const size_t NODE_WIDTH = 8;
// How much a turned normal counts against a moved surface. Measured on the gateway: with 1.5 the same
// triangles give a slightly smaller image error than with 0.5, and both beat 0.15 and 0.05.
const float NORMAL_WEIGHT = 1.5f;
const float ENDLESS = 1e18f; // error of a group that nothing replaces

struct Pack {
	Head head;
	std::vector<Node> nodes;
	std::vector<PackedCluster> clusters;
	std::vector<uint16_t> a, b; // 4 shorts each
	std::vector<uint8_t> slots;
};

static uint16_t unorm16(float v) { return uint16_t(std::lround(std::clamp(v, 0.0f, 1.0f) * 65535.0f)); }

// Octahedral direction, 12 bits a side.
static uint32_t pack_direction(V3 n) {
	float s = std::fabs(n.x) + std::fabs(n.y) + std::fabs(n.z);
	float x = n.x / s, y = n.y / s;
	if (n.z < 0) {
		float ox = (1 - std::fabs(y)) * (x >= 0 ? 1 : -1);
		y = (1 - std::fabs(x)) * (y >= 0 ? 1 : -1);
		x = ox;
	}
	return uint32_t(std::lround((x * 0.5f + 0.5f) * 4095)) | uint32_t(std::lround((y * 0.5f + 0.5f) * 4095)) << 12;
}
static V3 unpack_direction(uint32_t p) {
	float x = float(p & 4095) / 4095 * 2 - 1, y = float(p >> 12 & 4095) / 4095 * 2 - 1;
	V3 n = {x, y, 1 - std::fabs(x) - std::fabs(y)};
	float t = std::max(-n.z, 0.0f);
	n.x += n.x >= 0 ? -t : t;
	n.y += n.y >= 0 ? -t : t;
	return unit(n);
}
// Tangent as an angle around the normal in the frame of Duff et al. 2017: 7 bits, and its side.
static uint32_t pack_tangent(V3 n, V3 t, float side) {
	float s = n.z >= 0 ? 1.0f : -1.0f, a = -1.0f / (s + n.z), b = n.x * n.y * a;
	V3 x = {1 + s * n.x * n.x * a, s * b, -s * n.x}, y = {b, s + n.y * n.y * a, -n.y};
	float turn = std::atan2(dot(t, y), dot(t, x)) / 6.2831853f + 1.0f;
	return (uint32_t(std::lround(turn * 128)) & 127) | (side < 0 ? 128 : 0);
}

static void write(const std::string &path, const Pack &p) {
	FILE *f = fopen(path.c_str(), "wb");
	if (!f) {
		fail("cannot write the pack");
	}
	fwrite(&p.head, sizeof(Head), 1, f);
	fwrite(p.nodes.data(), sizeof(Node), p.nodes.size(), f);
	fwrite(p.clusters.data(), sizeof(PackedCluster), p.clusters.size(), f);
	fwrite(p.a.data(), 2, p.a.size(), f);
	fwrite(p.b.data(), 2, p.b.size(), f);
	fwrite(p.slots.data(), 1, p.slots.size(), f);
	fclose(f);
}

static Pack read(const std::string &path) {
	Pack p;
	FILE *f = fopen(path.c_str(), "rb");
	if (!f || fread(&p.head, sizeof(Head), 1, f) != 1 || p.head.magic != Head().magic || p.head.version != Head().version) {
		fail("cannot read the pack");
	}
	p.nodes.resize(p.head.nodes);
	p.clusters.resize(p.head.clusters);
	p.a.resize(size_t(p.head.vertices) * 4);
	p.b.resize(size_t(p.head.vertices) * 4);
	p.slots.resize(p.head.slots);
	size_t got = fread(p.nodes.data(), sizeof(Node), p.nodes.size(), f);
	got += fread(p.clusters.data(), sizeof(PackedCluster), p.clusters.size(), f);
	got += fread(p.a.data(), 2, p.a.size(), f);
	got += fread(p.b.data(), 2, p.b.size(), f);
	got += fread(p.slots.data(), 1, p.slots.size(), f);
	if (got != p.nodes.size() + p.clusters.size() + p.a.size() + p.b.size() + p.slots.size()) {
		fail("short pack");
	}
	fclose(f);
	return p;
}

// Strips of all clusters, and the lengths of the instanced mesh that waste the fewest slots.
static void make_strips(Pack &pack, const std::vector<std::vector<uint8_t>> &faces) {
	std::vector<std::vector<uint8_t>> strips(faces.size());
	std::atomic<size_t> next{0};
	std::vector<std::thread> crew;
	for (int t = 0; t < THREADS; t++) {
		crew.emplace_back([&] {
			Stripper stripper;
			for (size_t i; (i = next++) < faces.size();) {
				strips[i] = stripper.make(faces[i].data(), faces[i].size() / 3, STRIP_CARE);
			}
		});
	}
	for (auto &one : crew) {
		one.join();
	}
	std::vector<double> many(513);
	for (size_t i = 0; i < strips.size(); i++) {
		if (strips[i].size() & 1) {
			strips[i].push_back(strips[i].back());
		}
		size_t n = strips[i].size();
		if (n > 512 || pack.slots.size() + n > 0xffffff) {
			fail("a strip over 512 slots, or slots over 24 bits: split the asset");
		}
		pack.clusters[i].strip_first = uint32_t(pack.slots.size()) | uint32_t(n / 2 - 1) << 24;
		pack.slots.insert(pack.slots.end(), strips[i].begin(), strips[i].end());
		many[n]++;
	}
	int longest = 512;
	while (!many[longest]) {
		longest--;
	}
	// cost[k][n]: slots spent on the strips up to n with k lengths, the last being n.
	std::vector<std::vector<double>> cost(LENGTHS + 1, std::vector<double>(513, 1e30));
	std::vector<std::vector<int>> from(LENGTHS + 1, std::vector<int>(513, 0));
	cost[0][0] = 0;
	for (int k = 1; k <= LENGTHS; k++) {
		for (int n = 3; n <= longest; n++) {
			double inside = 0;
			for (int m = n - 1; m >= 0; m--) {
				inside += many[m + 1];
				if (cost[k - 1][m] + inside * n < cost[k][n]) {
					cost[k][n] = cost[k - 1][m] + inside * n;
					from[k][n] = m;
				}
			}
		}
	}
	for (int k = LENGTHS, n = longest; k > 0; n = from[k][n], k--) {
		pack.head.lengths[k - 1] = uint32_t(n);
		for (int m = from[k][n] + 1; m <= n; m++) {
			pack.head.shares[k - 1] += uint32_t(many[m]);
		}
	}
}

static uint32_t length_for(const Head &head, uint32_t slots) {
	int k = 0;
	while (head.lengths[k] < slots) {
		k++;
	}
	return head.lengths[k];
}

static void build(const std::string &from, const std::string &to, float normal_weight) {
	SourceMesh mesh = load_source(from);
	Pack pack;
	Head &head = pack.head;
	V3 low = mesh.vertices[0].at, high = low;
	for (const SourceVertex &v : mesh.vertices) {
		low = {std::min(low.x, v.at.x), std::min(low.y, v.at.y), std::min(low.z, v.at.z)};
		high = {std::max(high.x, v.at.x), std::max(high.y, v.at.y), std::max(high.z, v.at.z)};
	}
	V3 span = high - low;
	head.step = std::max(span.x, std::max(span.y, span.z)) / 65535.0f;
	head.origin[0] = low.x, head.origin[1] = low.y, head.origin[2] = low.z;
	head.size[0] = span.x, head.size[1] = span.y, head.size[2] = span.z;
	// One grid for the whole asset: a corner shared by two clusters unpacks to the same bits.
	const size_t n = mesh.vertices.size();
	std::vector<uint16_t> grid(n * 3);
	std::vector<float> places(n * 3), attributes(n * 5);
	for (size_t i = 0; i < n; i++) {
		const SourceVertex &v = mesh.vertices[i];
		float at[3] = {v.at.x, v.at.y, v.at.z};
		for (int k = 0; k < 3; k++) {
			grid[i * 3 + k] = uint16_t(std::lround((at[k] - head.origin[k]) / head.step));
			places[i * 3 + k] = head.origin[k] + float(grid[i * 3 + k]) * head.step;
		}
		float extra[5] = {v.normal.x, v.normal.y, v.normal.z, v.u, v.v};
		std::copy(extra, extra + 5, &attributes[i * 5]);
	}
	const float weights[3] = {normal_weight, normal_weight, normal_weight};
	clodConfig config = clodDefaultConfig(MOST_TRIANGLES);
	// The sloppy fallback may open a few edges in the coarsest levels: a closed mesh stays closed without it.
	config.simplify_fallback_sloppy = false;
	clodMesh input = {};
	input.indices = mesh.indices.data();
	input.index_count = mesh.indices.size();
	input.vertex_count = n;
	input.vertex_positions = places.data();
	input.vertex_positions_stride = 12;
	input.vertex_attributes = attributes.data();
	input.vertex_attributes_stride = 20;
	input.attribute_weights = weights;
	input.attribute_count = 3;
	input.attribute_protect_mask = (1 << 3) | (1 << 4); // seams of the UV stay closed

	std::vector<clodGroup> groups;
	std::vector<std::pair<uint32_t, uint32_t>> range; // clusters of a group
	std::vector<uint32_t> locals(MOST_TRIANGLES * 3);
	std::vector<uint8_t> corners(MOST_TRIANGLES * 3);
	std::vector<std::vector<uint8_t>> all_faces;
	std::map<int, std::pair<size_t, size_t>> by_level;
	clodBuild(config, input, [&](clodGroup group, const clodCluster *clusters, size_t count) -> int {
		// Spheres grow a hair at every level: rounding can not make a parent smaller than a child.
		group.simplified.radius *= 1.0f + 4e-6f * float(group.depth + 1);
		group.simplified.error = std::min(group.simplified.error, ENDLESS);
		range.push_back({uint32_t(pack.clusters.size()), uint32_t(count)});
		for (size_t i = 0; i < count; i++) {
			const clodCluster &in = clusters[i];
			PackedCluster out = {};
			size_t used = clodLocalIndices(locals.data(), corners.data(), in.indices, in.index_count);
			size_t faces = in.index_count / 3;
			meshopt_Bounds bounds = meshopt_computeClusterBounds(in.indices, in.index_count, places.data(), n, 12);
			for (int k = 0; k < 3; k++) {
				out.cull[k] = bounds.center[k];
			}
			out.cull[3] = bounds.radius * 1.00001f;
			out.cone = uint32_t(uint8_t(bounds.cone_axis_s8[0])) | uint32_t(uint8_t(bounds.cone_axis_s8[1])) << 8 | uint32_t(uint8_t(bounds.cone_axis_s8[2])) << 16 | uint32_t(uint8_t(bounds.cone_cutoff_s8)) << 24;
			if (in.refined >= 0) {
				const clodBounds &finer = groups[in.refined].simplified;
				memcpy(out.finer, finer.center, 12);
				out.finer[3] = finer.radius;
				out.finer_error = finer.error;
			}
			uint32_t first = uint32_t(pack.a.size() / 4);
			if (first + used > 0xffffff) {
				fail("too many vertices for 24 bits: split the asset");
			}
			out.vertex_first = first | uint32_t(faces - 1) << 24;
			for (size_t v = 0; v < used; v++) {
				const SourceVertex &s = mesh.vertices[locals[v]];
				const uint16_t *g = &grid[locals[v] * 3];
				uint16_t matter = uint16_t(std::lround(s.cavity * 255)) | uint16_t(std::lround(s.tint * 255)) << 8;
				pack.a.insert(pack.a.end(), {g[0], g[1], g[2], matter});
				uint32_t direction = pack_direction(s.normal);
				// The angle is measured in the frame that the shader will rebuild.
				uint32_t frame = direction | pack_tangent(unpack_direction(direction), s.tangent, s.side) << 24;
				pack.b.insert(pack.b.end(), {uint16_t(frame), uint16_t(frame >> 16), unorm16(s.u), unorm16(s.v)});
			}
			all_faces.emplace_back(corners.begin(), corners.begin() + faces * 3);
			by_level[group.depth].first++;
			by_level[group.depth].second += faces;
			pack.clusters.push_back(out);
		}
		groups.push_back(group);
		return int(groups.size() - 1);
	});
	size_t levels = by_level.size();
	std::vector<clodNode> nodes(clodBuildHierarchyBound(groups.size(), NODE_WIDTH, levels));
	nodes.resize(clodBuildHierarchy(nodes.data(), groups.data(), groups.size(), NODE_WIDTH, levels));
	for (const clodNode &in : nodes) {
		Node out = {};
		memcpy(out.centre, in.bounds.center, 12);
		out.radius = in.bounds.radius;
		out.error = in.bounds.error;
		if (in.group >= 0) {
			out.first = range[in.group].first;
			out.count = range[in.group].second | LEAF;
		} else {
			out.radius *= 1.0001f;
			out.first = in.child_offset;
			out.count = in.child_count;
		}
		pack.nodes.push_back(out);
	}
	std::vector<uint32_t> row;
	for (uint32_t i = 0; i < levels; i++) {
		row.push_back(i);
	}
	while (!row.empty()) {
		head.depth++;
		std::vector<uint32_t> next;
		for (uint32_t i : row) {
			if (!(pack.nodes[i].count & LEAF)) {
				for (uint32_t k = 0; k < pack.nodes[i].count; k++) {
					next.push_back(pack.nodes[i].first + k);
				}
			}
		}
		row.swap(next);
	}
	make_strips(pack, all_faces);
	head.nodes = uint32_t(pack.nodes.size());
	head.clusters = uint32_t(pack.clusters.size());
	head.vertices = uint32_t(pack.a.size() / 4);
	head.slots = uint32_t(pack.slots.size());
	for (auto &level : by_level) {
		head.triangles += uint32_t(level.second.second);
	}
	head.roots = uint32_t(levels);
	head.source_triangles = uint32_t(mesh.indices.size() / 3);
	head.source_vertices = uint32_t(n);
	write(to, pack);

	size_t bytes = sizeof(Head) + pack.nodes.size() * 32 + pack.clusters.size() * 48 + pack.a.size() * 2 + pack.b.size() * 2 + pack.slots.size();
	printf("source: %u triangles, %u vertices\n", head.source_triangles, head.source_vertices);
	printf("packed: %u triangles, %u vertices, %u clusters, %zu groups, %u nodes, %u passes, step %.3f mm\n", head.triangles, head.vertices, head.clusters, groups.size(), head.nodes, head.depth, head.step * 1000);
	printf("bytes: %zu = %.1f a source triangle (same mesh as float arrays: %.1f)\n", bytes, double(bytes) / head.source_triangles, double(n * 40 + mesh.indices.size() * 4) / head.source_triangles);
	printf("strips: %.3f slots a triangle; lengths of the instanced mesh", double(head.slots) / head.triangles);
	for (int k = 0; k < LENGTHS; k++) {
		printf(" %u (%u)", head.lengths[k], head.shares[k]);
	}
	printf("\n");
	for (auto &level : by_level) {
		printf("  level %2d: %6zu clusters %8zu triangles, %.1f a cluster\n", level.first, level.second.first, level.second.second, double(level.second.second) / level.second.first);
	}
	size_t stuck = 0;
	for (const clodGroup &g : groups) {
		stuck += g.simplified.error >= ENDLESS;
	}
	printf("groups that nothing replaces: %zu\n", stuck);
}

// The very test of the shader.
static float seen(const float *sphere, float error, V3 eye, float reach) {
	V3 r = V3{sphere[0], sphere[1], sphere[2]} - eye;
	return error * reach / std::max(length(r) - sphere[3], 0.05f);
}

static void check(const std::string &path, const std::string &source) {
	Pack p = read(path);
	SourceMesh mesh = load_source(source);
	auto unbalanced = [](std::vector<std::pair<uint64_t, uint64_t>> &edges) {
		// (lower place, higher place) and direction: a closed surface has as many each way.
		std::sort(edges.begin(), edges.end());
		size_t open = 0;
		for (size_t i = 0; i < edges.size();) {
			size_t j = i;
			long sum = 0;
			uint64_t a = edges[i].first, b = edges[i].second >> 1;
			for (; j < edges.size() && edges[j].first == a && edges[j].second >> 1 == b; j++) {
				sum += edges[j].second & 1 ? 1 : -1;
			}
			open += std::labs(sum);
			i = j;
		}
		return open;
	};
	auto add = [](std::vector<std::pair<uint64_t, uint64_t>> &edges, const uint64_t *c) {
		for (int k = 0; k < 3; k++) {
			uint64_t from = c[k], to = c[(k + 1) % 3];
			if (from != to) {
				edges.push_back({std::min(from, to), std::max(from, to) << 1 | (from < to)});
			}
		}
	};
	V3 origin = {p.head.origin[0], p.head.origin[1], p.head.origin[2]};
	std::vector<std::pair<uint64_t, uint64_t>> edges;
	for (size_t t = 0; t < mesh.indices.size(); t += 3) {
		uint64_t c[3];
		for (int k = 0; k < 3; k++) {
			V3 q = (mesh.vertices[mesh.indices[t + k]].at - origin) * (1.0f / p.head.step);
			c[k] = uint64_t(std::lround(q.x)) | uint64_t(std::lround(q.y)) << 16 | uint64_t(std::lround(q.z)) << 32;
		}
		add(edges, c);
	}
	printf("source: open edges %zu\n", unbalanced(edges));
	// What the engine would run for the dense mesh, its indices sorted as its importer does.
	std::vector<uint32_t> sorted(mesh.indices.size());
	meshopt_optimizeVertexCache(sorted.data(), mesh.indices.data(), sorted.size(), mesh.vertices.size());
	printf("vertex runs a triangle, dense mesh: %.2f\n", double(batched_runs(sorted.data(), sorted.size())) * 3 / sorted.size());
	std::map<uint32_t, size_t> runs_of;
	for (uint32_t slots : p.head.lengths) {
		std::vector<uint32_t> shape;
		for (uint32_t i = 0; i + 2 < slots; i++) {
			shape.insert(shape.end(), {i, i + 1, i + 2});
		}
		runs_of[slots] = batched_runs(shape.data(), shape.size());
	}
	printf("runs: vertex shader runs a real triangle, in batches of 32. strips: ours; loose: three corners\n");
	printf("a triangle in a mesh of %zu; own: every cluster with its own indices, as a mesh shader would\n", MOST_TRIANGLES);
	printf("distance  threshold  triangles  clusters  open edges  no area  empty share  runs: strips  loose  own\n");
	const float reach = 1440.0f / 2 / std::tan(50.0f * 3.14159265f / 360);
	V3 middle = origin + V3{p.head.size[0], p.head.size[1], p.head.size[2]} * 0.5f;
	for (float threshold : {1.0f, 3.0f}) {
		for (float away : {1.0f, 1.7f, 3.0f, 5.0f, 8.0f, 15.0f, 30.0f, 60.0f, 120.0f, 250.0f}) {
			V3 eye = middle + unit(V3{std::sin(away * 3), 0.25f, 1.0f}) * away;
			edges.clear();
			size_t drawn = 0, faces = 0, empty = 0, room = 0, runs = 0, own = 0;
			std::vector<uint32_t> list;
			// Every leaf node is a group.
			for (const Node &node : p.nodes) {
				if (!(node.count & LEAF) || seen(node.centre, node.error, eye, reach) <= threshold) {
					continue;
				}
				for (uint32_t i = node.first; i < node.first + (node.count & ~LEAF); i++) {
					const PackedCluster &c = p.clusters[i];
					if (seen(c.finer, c.finer_error, eye, reach) > threshold) {
						continue;
					}
					drawn++;
					uint32_t first = c.vertex_first & 0xffffff, slots = ((c.strip_first >> 24) + 1) * 2;
					const uint8_t *strip = &p.slots[c.strip_first & 0xffffff];
					uint32_t length = length_for(p.head, slots);
					room += length - 2;
					runs += runs_of[length];
					list.clear();
					for (uint32_t s = 0; s + 2 < slots; s++) {
						uint32_t local[3];
						if (!strip_triangle(strip, s, local)) {
							continue;
						}
						list.insert(list.end(), local, local + 3);
						uint64_t corner[3];
						for (int k = 0; k < 3; k++) {
							const uint16_t *a = &p.a[size_t(first + local[k]) * 4];
							corner[k] = uint64_t(a[0]) | uint64_t(a[1]) << 16 | uint64_t(a[2]) << 32;
						}
						empty += corner[0] == corner[1] || corner[1] == corner[2] || corner[0] == corner[2];
						add(edges, corner);
					}
					if (list.size() / 3 != (c.vertex_first >> 24) + 1) {
						fail("a strip lost or repeated a triangle");
					}
					own += batched_runs(list.data(), list.size());
					faces += list.size() / 3;
				}
			}
			printf("%7.1f m  %6.1f px  %9zu  %8zu  %10zu  %7zu  %10.1f%%  %12.2f  %5.2f  %4.2f\n", away, threshold, faces, drawn, unbalanced(edges), empty, 100.0 * (room - faces) / room, double(runs) / faces, double(drawn * MOST_TRIANGLES * 3) / faces, double(own) / faces);
		}
	}
}

// Counts, then one block an attribute; triangles turned to the engine's clockwise front.
static void dense(const std::string &from, const std::string &to) {
	SourceMesh mesh = load_source(from);
	FILE *f = fopen(to.c_str(), "wb");
	if (!f) {
		fail("cannot write the dense mesh");
	}
	uint32_t n[2] = {uint32_t(mesh.vertices.size()), uint32_t(mesh.indices.size())};
	fwrite(n, 4, 2, f);
	std::vector<float> row;
	for (int block = 0; block < 5; block++) {
		row.clear();
		for (const SourceVertex &v : mesh.vertices) {
			switch (block) {
				case 0: row.insert(row.end(), {v.at.x, v.at.y, v.at.z}); break;
				case 1: row.insert(row.end(), {v.normal.x, v.normal.y, v.normal.z}); break;
				case 2: row.insert(row.end(), {v.tangent.x, v.tangent.y, v.tangent.z, v.side}); break;
				case 3: row.insert(row.end(), {v.u, v.v}); break;
				case 4: row.insert(row.end(), {v.cavity, v.tint, 0.0f, 1.0f}); break;
			}
		}
		fwrite(row.data(), 4, row.size(), f);
	}
	for (size_t i = 0; i < mesh.indices.size(); i += 3) {
		std::swap(mesh.indices[i + 1], mesh.indices[i + 2]);
	}
	fwrite(mesh.indices.data(), 4, mesh.indices.size(), f);
	fclose(f);
}

int main(int argc, char **argv) {
	if (argc >= 4 && std::string(argv[1]) == "build") {
		build(argv[2], argv[3], argc > 4 ? atof(argv[4]) : NORMAL_WEIGHT);
	} else if (argc >= 4 && std::string(argv[1]) == "check") {
		check(argv[2], argv[3]);
	} else if (argc >= 4 && std::string(argv[1]) == "dense") {
		dense(argv[2], argv[3]);
	} else {
		fail("costruisci build <in.src> <out.grap> [normal weight] | check <out.grap> <in.src>");
	}
}
