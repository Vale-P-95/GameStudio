// PROTOTYPE - NOT FOR PRODUCTION
// Test asset: a ruined stone gateway, original design, sculpted by a signed distance field and
// meshed with surface nets. Usage: genera_arco <out.src> [voxel metres] [threads]
#include "formato.h"
#include <algorithm>
#include <atomic>
#include <functional>
#include <thread>
#include <unordered_map>

static uint32_t mix(uint32_t h) {
	h ^= h >> 16;
	h *= 0x7feb352du;
	h ^= h >> 15;
	h *= 0x846ca68bu;
	return h ^ (h >> 16);
}
static float lattice(int x, int y, int z) {
	return float(mix(uint32_t(x) * 73856093u ^ uint32_t(y) * 19349663u ^ uint32_t(z) * 83492791u) & 0xffffff) / float(0x7fffff) - 1.0f;
}
static float noise(V3 p) {
	int x = int(std::floor(p.x)), y = int(std::floor(p.y)), z = int(std::floor(p.z));
	float fx = p.x - x, fy = p.y - y, fz = p.z - z;
	auto s = [](float t) { return t * t * t * (t * (t * 6 - 15) + 10); };
	float a = s(fx), b = s(fy), c = s(fz);
	auto l = [](float p, float q, float t) { return p + (q - p) * t; };
	return l(l(l(lattice(x, y, z), lattice(x + 1, y, z), a), l(lattice(x, y + 1, z), lattice(x + 1, y + 1, z), a), b),
			l(l(lattice(x, y, z + 1), lattice(x + 1, y, z + 1), a), l(lattice(x, y + 1, z + 1), lattice(x + 1, y + 1, z + 1), a), b), c);
}
static float fbm(V3 p, int octaves) {
	float sum = 0, gain = 0.5f;
	for (int i = 0; i < octaves; i++) {
		sum += noise(p) * gain;
		p = V3{p.x * 2.03f + 17.1f, p.y * 2.01f - 5.3f, p.z * 1.99f + 9.7f};
		gain *= 0.5f;
	}
	return sum;
}
static float smax(float a, float b, float k) {
	float h = std::max(k - std::fabs(a - b), 0.0f) / k;
	return std::max(a, b) + h * h * k * 0.25f;
}

struct Dice {
	uint32_t state;
	float next() {
		state = state * 1664525u + 1013904223u;
		return float(mix(state) & 0xffffff) / float(0x1000000);
	}
	float in(float a, float b) { return a + (b - a) * next(); }
};

enum Carving { PLAIN, SPIRAL, CHEVRON };

struct Stone {
	V3 centre;
	V3 axis[3];
	V3 half;
	float round = 0.02f;
	V3 seed;
	float tint = 0.5f;
	int chips = 0;
	V3 chip_normal[7];
	float chip_at[7];
	bool cracked = false;
	V3 crack_normal;
	float crack_shift = 0;
	bool cut_by_arch = false;
	bool core = true;
	Carving carving = PLAIN;
	float reach = 0; // radius around the centre
};

const float ARCH_IN = 0.56f, ARCH_OUT = 0.90f, SPRING = 1.32f;

static float stone_distance(const Stone &s, V3 p, bool &mortar) {
	V3 r = p - s.centre;
	V3 q = {dot(r, s.axis[0]), dot(r, s.axis[1]), dot(r, s.axis[2])};
	auto box = [&](V3 h, float round) {
		V3 d = {std::fabs(q.x) - h.x + round, std::fabs(q.y) - h.y + round, std::fabs(q.z) - h.z + round};
		V3 o = {std::max(d.x, 0.0f), std::max(d.y, 0.0f), std::max(d.z, 0.0f)};
		return length(o) + std::min(std::max(d.x, std::max(d.y, d.z)), 0.0f) - round;
	};
	float d = box(s.half, s.round);
	mortar = false;
	if (d > 0.08f) {
		return d - 0.03f;
	}
	V3 w = q + s.seed;
	d += 0.016f * fbm(w * 5.0f, 3) + 0.0065f * fbm(w * 31.0f, 3);
	// Pits left by the weather.
	float pits = noise(w * 46.0f);
	d += 0.006f * std::max(pits - 0.45f, 0.0f);
	// Strokes of the point chisel, worn away in patches.
	float worn = std::clamp(noise(w * 4.0f + V3{3, 7, 1}) * 1.6f + 0.35f, 0.0f, 1.0f);
	d += 0.0022f * worn * std::sin((q.x * 0.55f + q.y * 0.83f + 0.02f * noise(w * 9.0f)) * 175.0f);
	if (s.carving != PLAIN && q.z > 0.0f) {
		float edge = std::min(s.half.x - std::fabs(q.x), s.half.y - std::fabs(q.y));
		float inside = std::clamp((edge - 0.025f) / 0.012f, 0.0f, 1.0f);
		float line = 0;
		if (s.carving == SPIRAL) {
			float radius = std::sqrt(q.x * q.x + q.y * q.y);
			line = std::sin(std::atan2(q.y, q.x) + radius * 118.0f);
		} else {
			line = std::sin((q.y - std::fabs(q.x) * 0.9f) * 105.0f);
		}
		d += inside * 0.011f * std::clamp(line * 2.0f, -1.0f, 1.0f) * std::clamp(worn + 0.35f, 0.0f, 1.0f);
	}
	for (int i = 0; i < s.chips; i++) {
		float facet = dot(q, s.chip_normal[i]) - s.chip_at[i] + 0.02f * fbm(w * 13.0f + V3{float(i) * 5, 0, 0}, 3);
		d = smax(d, facet, 0.004f);
	}
	if (s.cracked) {
		float line = std::fabs(dot(q, s.crack_normal) - s.crack_shift + 0.05f * fbm(w * 7.0f, 4));
		float width = 0.007f * std::clamp(0.7f + noise(w * 6.0f), 0.0f, 1.2f);
		d = smax(d, std::min(width - line, d + 0.045f), 0.003f);
	}
	if (s.core) {
		float bed = box({s.half.x + 0.012f, s.half.y + 0.012f, s.half.z - 0.03f}, 0.004f) + 0.012f * fbm(p * 14.0f, 4);
		if (bed < d) {
			d = bed;
			mortar = true;
		}
	}
	if (s.cut_by_arch) {
		float hole = p.y > SPRING ? ARCH_OUT + 0.006f - std::sqrt(p.x * p.x + (p.y - SPRING) * (p.y - SPRING)) : ARCH_IN - std::fabs(p.x);
		float ragged = hole + 0.006f * fbm(p * 20.0f, 3);
		if (ragged > d) {
			mortar = false;
		}
		d = smax(d, ragged, 0.012f);
	}
	return d;
}

static std::vector<Stone> stones;
static V3 low{-1.95f, -0.30f, -0.75f}, high{2.25f, 3.45f, 0.85f};
static const float BIN = 0.12f;
static int bins[3];
static std::vector<std::vector<uint16_t>> near_by;

static float field(V3 p, int *who = nullptr, bool *mortar = nullptr) {
	int b[3] = {int((p.x - low.x) / BIN), int((p.y - low.y) / BIN), int((p.z - low.z) / BIN)};
	for (int i = 0; i < 3; i++) {
		b[i] = std::clamp(b[i], 0, bins[i] - 1);
	}
	float best = 0.08f;
	for (uint16_t i : near_by[size_t(b[2]) * bins[1] * bins[0] + b[1] * bins[0] + b[0]]) {
		bool m;
		float d = stone_distance(stones[i], p, m);
		if (d < best) {
			best = d;
			if (who) {
				*who = i;
			}
			if (mortar) {
				*mortar = m;
			}
		}
	}
	return best;
}

static Stone make_stone(Dice &dice, V3 centre, V3 half, float tilt, float roll = 0) {
	Stone s;
	s.centre = centre;
	s.half = half;
	float a = dice.in(-tilt, tilt) + roll, b = dice.in(-tilt, tilt), c = dice.in(-tilt, tilt);
	V3 x = unit({std::cos(a), std::sin(a), b});
	V3 z = unit(cross(x, unit({-std::sin(a), std::cos(a), c})));
	s.axis[0] = x;
	s.axis[1] = cross(z, x);
	s.axis[2] = z;
	s.round = dice.in(0.012f, 0.028f);
	s.seed = {dice.in(-50, 50), dice.in(-50, 50), dice.in(-50, 50)};
	s.tint = dice.next();
	s.chips = 2 + int(dice.in(0, 5.99f));
	for (int i = 0; i < s.chips; i++) {
		V3 to = {dice.next() < 0.5f ? -1.0f : 1.0f, dice.next() < 0.5f ? -1.0f : 1.0f, dice.next() < 0.75f ? 1.0f : -1.0f};
		V3 n = unit({to.x * dice.in(0.05f, 1), to.y * dice.in(0.05f, 1), to.z * dice.in(0.3f, 1)});
		float corner = std::fabs(n.x) * half.x + std::fabs(n.y) * half.y + std::fabs(n.z) * half.z;
		s.chip_normal[i] = n;
		s.chip_at[i] = corner - dice.in(0.02f, 0.075f);
	}
	s.cracked = dice.next() < 0.3f;
	s.crack_normal = unit({dice.in(-1, 1), dice.in(-0.6f, 0.6f), dice.in(-0.2f, 0.2f)});
	s.crack_shift = dice.in(-0.05f, 0.05f);
	s.reach = length(half) + 0.05f;
	return s;
}

static void lay_stones() {
	Dice dice{20261225u};
	auto top_at = [](float x) { return 3.25f - 1.25f * std::clamp((x - 0.55f) / 1.0f, 0.0f, 1.0f) - 0.55f * std::clamp((-x - 1.0f) / 0.7f, 0.0f, 1.0f) + 0.16f * noise({x * 3.1f, 4.2f, 0}); };
	// Threshold and plinth.
	for (float x = -1.85f; x < 1.8f;) {
		float w = std::min(dice.in(0.42f, 0.72f), 1.85f - x);
		stones.push_back(make_stone(dice, {x + w / 2, 0.09f, 0}, {w / 2 - 0.007f, 0.085f, 0.42f}, 0.006f));
		x += w;
	}
	float y = 0.18f;
	int row = 0;
	while (y < 3.3f) {
		float h = row == 0 ? 0.30f : dice.in(0.19f, 0.30f);
		float depth = row == 0 ? 0.33f : 0.27f;
		float x = -1.70f - dice.in(0, 0.05f) + (row % 2) * 0.02f;
		while (x < 1.68f) {
			float w = dice.in(0.27f, 0.58f);
			if (1.72f - x - w < 0.18f) {
				w = 1.72f - x;
			}
			float cx = x + w / 2, cy = y + h / 2;
			x += w;
			if (cy > top_at(cx)) {
				continue;
			}
			// Stones that the arch would leave with less than a sliver.
			float out = cy > SPRING ? ARCH_OUT - std::sqrt(cx * cx + (cy - SPRING) * (cy - SPRING)) : ARCH_IN - std::fabs(cx);
			if (out > w * 0.42f) {
				continue;
			}
			Stone s = make_stone(dice, {cx, cy, dice.in(-0.018f, 0.018f)}, {w / 2 - 0.006f, h / 2 - 0.006f, depth + dice.in(-0.015f, 0.02f)}, 0.012f);
			s.cut_by_arch = true;
			stones.push_back(s);
		}
		y += h;
		row++;
	}
	// The ring of the arch.
	const int wedges = 13;
	for (int i = 0; i < wedges; i++) {
		float angle = 3.14159265f * (i + 0.5f) / wedges;
		float mid = (ARCH_IN + ARCH_OUT) / 2;
		bool key = i == wedges / 2;
		float wide = 3.14159265f / wedges * mid / 2;
		Stone s = make_stone(dice, {std::cos(angle) * mid, SPRING + std::sin(angle) * mid + (key ? 0.03f : 0.0f), 0.0f},
				{wide * (key ? 1.18f : 1.05f), (ARCH_OUT - ARCH_IN) / 2 + (key ? 0.05f : 0.0f), key ? 0.37f : 0.315f}, 0.01f, angle - 3.14159265f / 2);
		s.carving = key ? SPIRAL : CHEVRON;
		s.chips = std::min(s.chips, 3);
		stones.push_back(s);
	}
	// A buttress on the left, stepping back as it rises.
	for (int i = 0; i < 6; i++) {
		float h = 0.15f - i * 0.004f;
		Stone s = make_stone(dice, {-1.38f + dice.in(-0.02f, 0.02f), 0.18f + 0.15f + i * 0.293f, 0.42f - i * 0.035f}, {0.27f - i * 0.013f, h - 0.004f, 0.27f - i * 0.02f}, 0.02f);
		stones.push_back(s);
	}
	// Fallen from the broken side.
	const float fallen[5][4] = {{1.45f, 0.16f, 0.60f, 0.3f}, {1.92f, 0.14f, 0.35f, -0.5f}, {1.02f, 0.10f, 0.62f, 1.1f}, {1.98f, 0.12f, -0.25f, 0.2f}, {1.50f, 0.40f, 0.52f, 0.6f}};
	for (auto &f : fallen) {
		Stone s = make_stone(dice, {f[0], f[1], f[2]}, {dice.in(0.11f, 0.2f), dice.in(0.08f, 0.12f), dice.in(0.09f, 0.15f)}, 0.35f, f[3]);
		s.core = false;
		stones.push_back(s);
	}
}

static void in_parallel(int threads, int jobs, const std::function<void(int)> &work) {
	std::atomic<int> next{0};
	std::vector<std::thread> crew;
	for (int t = 0; t < threads; t++) {
		crew.emplace_back([&] {
			for (int j; (j = next++) < jobs;) {
				work(j);
			}
		});
	}
	for (auto &one : crew) {
		one.join();
	}
}

int main(int argc, char **argv) {
	if (argc < 2) {
		fail("genera_arco <out.src> [voxel] [threads]");
	}
	const float voxel = argc > 2 ? atof(argv[2]) : 0.0056f;
	const int threads = argc > 3 ? atoi(argv[3]) : 3;
	lay_stones();
	V3 span = high - low;
	bins[0] = int(span.x / BIN) + 1;
	bins[1] = int(span.y / BIN) + 1;
	bins[2] = int(span.z / BIN) + 1;
	near_by.resize(size_t(bins[0]) * bins[1] * bins[2]);
	for (int z = 0; z < bins[2]; z++) {
		for (int y = 0; y < bins[1]; y++) {
			for (int x = 0; x < bins[0]; x++) {
				V3 c = low + V3{(x + 0.5f) * BIN, (y + 0.5f) * BIN, (z + 0.5f) * BIN};
				for (size_t i = 0; i < stones.size(); i++) {
					const Stone &s = stones[i];
					V3 r = c - s.centre;
					V3 q = {std::fabs(dot(r, s.axis[0])) - s.half.x, std::fabs(dot(r, s.axis[1])) - s.half.y, std::fabs(dot(r, s.axis[2])) - s.half.z};
					V3 o = {std::max(q.x, 0.0f), std::max(q.y, 0.0f), std::max(q.z, 0.0f)};
					if (length(o) < BIN * 0.87f + 0.09f) {
						near_by[size_t(z) * bins[1] * bins[0] + y * bins[0] + x].push_back(uint16_t(i));
					}
				}
			}
		}
	}
	const int B = 8;
	const int nx = int(span.x / voxel / B) + 1, ny = int(span.y / voxel / B) + 1, nz = int(span.z / voxel / B) + 1;
	const uint64_t gx = uint64_t(nx) * B + 1, gy = uint64_t(ny) * B + 1;
	auto key = [&](int x, int y, int z) { return (uint64_t(z) * gy + y) * gx + x; };
	auto place = [&](float x, float y, float z) { return low + V3{x * voxel, y * voxel, z * voxel}; };
	struct Block {
		std::vector<uint64_t> cells;
		std::vector<V3> points;
		std::vector<uint64_t> quads; // 4 cells each
	};
	std::vector<Block> blocks(size_t(nx) * ny * nz);
	in_parallel(threads, int(blocks.size()), [&](int b) {
		int bx = b % nx * B, by = b / nx % ny * B, bz = b / nx / ny * B;
		float half = B * voxel * 0.5f;
		// The field stops at 0.08, so a coarse look is only allowed to skip on its own bound.
		V3 middle = place(bx + B * 0.5f, by + B * 0.5f, bz + B * 0.5f);
		float at_middle = field(middle);
		if (at_middle > std::min(half * 1.7321f * 1.6f, 0.079f)) {
			return;
		}
		if (at_middle < -half * 1.7321f * 4.0f) {
			return;
		}
		const int S = B + 1;
		std::vector<float> d(S * S * S);
		bool in = false, out = false;
		for (int z = 0; z < S; z++) {
			for (int y = 0; y < S; y++) {
				for (int x = 0; x < S; x++) {
					float v = field(place(bx + x, by + y, bz + z));
					d[(z * S + y) * S + x] = v;
					(v < 0 ? in : out) = true;
				}
			}
		}
		if (!in || !out) {
			return;
		}
		Block &block = blocks[b];
		auto value = [&](int x, int y, int z) { return d[(z * S + y) * S + x]; };
		for (int z = 0; z < B; z++) {
			for (int y = 0; y < B; y++) {
				for (int x = 0; x < B; x++) {
					V3 sum;
					int crossings = 0;
					for (int axis = 0; axis < 3; axis++) {
						for (int e = 0; e < 4; e++) {
							int c[3];
							c[axis] = 0;
							c[(axis + 1) % 3] = e & 1;
							c[(axis + 2) % 3] = e >> 1;
							float v0 = value(x + c[0], y + c[1], z + c[2]);
							c[axis] = 1;
							float v1 = value(x + c[0], y + c[1], z + c[2]);
							if ((v0 < 0) != (v1 < 0)) {
								float t = v0 / (v0 - v1);
								float at[3] = {float(c[0]), float(c[1]), float(c[2])};
								at[axis] = t;
								sum = sum + V3{at[0], at[1], at[2]};
								crossings++;
							}
						}
					}
					if (crossings) {
						V3 p = sum * (1.0f / crossings);
						block.cells.push_back(key(bx + x, by + y, bz + z));
						block.points.push_back(place(bx + x + p.x, by + y + p.y, bz + z + p.z));
					}
					// Grid edges starting at this corner: a quad between the four cells around.
					for (int axis = 0; axis < 3; axis++) {
						int step[3] = {axis == 0, axis == 1, axis == 2};
						float v0 = value(x, y, z), v1 = value(x + step[0], y + step[1], z + step[2]);
						if ((v0 < 0) == (v1 < 0)) {
							continue;
						}
						int u = (axis + 1) % 3, w = (axis + 2) % 3;
						uint64_t cell[4];
						for (int k = 0; k < 4; k++) {
							int c[3] = {bx + x, by + y, bz + z};
							int corner = v0 < 0 ? k : 3 - k;
							c[u] -= corner == 0 || corner == 3;
							c[w] -= corner < 2;
							cell[k] = key(std::max(c[0], 0), std::max(c[1], 0), std::max(c[2], 0));
						}
						block.quads.insert(block.quads.end(), cell, cell + 4);
					}
				}
			}
		}
	});
	std::unordered_map<uint64_t, uint32_t> index_of;
	std::vector<V3> points;
	for (Block &b : blocks) {
		for (size_t i = 0; i < b.cells.size(); i++) {
			index_of[b.cells[i]] = uint32_t(points.size());
			points.push_back(b.points[i]);
		}
	}
	std::vector<uint32_t> faces;
	size_t lost = 0;
	for (Block &b : blocks) {
		for (size_t i = 0; i < b.quads.size(); i += 4) {
			uint32_t q[4];
			bool good = true;
			for (int k = 0; k < 4; k++) {
				auto found = index_of.find(b.quads[i + k]);
				good = good && found != index_of.end();
				q[k] = good ? found->second : 0;
			}
			if (!good) {
				lost++;
				continue;
			}
			// The shorter diagonal keeps chipped edges crisp.
			if (length(points[q[0]] - points[q[2]]) < length(points[q[1]] - points[q[3]])) {
				faces.insert(faces.end(), {q[0], q[1], q[2], q[0], q[2], q[3]});
			} else {
				faces.insert(faces.end(), {q[0], q[1], q[3], q[1], q[2], q[3]});
			}
		}
	}
	// Everything a vertex needs that does not depend on its chart.
	const int count = int(points.size());
	std::vector<V3> normals(count);
	std::vector<float> cavity(count);
	std::vector<int> owner(count);
	std::vector<uint8_t> bed(count);
	auto slope = [&](V3 p, float e) {
		return V3{field(p + V3{e, 0, 0}) - field(p - V3{e, 0, 0}), field(p + V3{0, e, 0}) - field(p - V3{0, e, 0}), field(p + V3{0, 0, e}) - field(p - V3{0, 0, e})};
	};
	const int CHUNK = 4096;
	in_parallel(threads, (count + CHUNK - 1) / CHUNK, [&](int job) {
		for (int i = job * CHUNK; i < std::min(count, (job + 1) * CHUNK); i++) {
			V3 p = points[i], from = p;
			for (int step = 0; step < 2; step++) {
				V3 g = slope(p, voxel * 0.5f) * (1.0f / voxel);
				float g2 = std::max(dot(g, g), 0.2f);
				p = p - g * (field(p) / g2);
			}
			if (length(p - from) < voxel * 0.6f) {
				points[i] = p;
			}
			V3 n = unit(slope(points[i], voxel * 0.6f));
			normals[i] = n;
			float shut = 0;
			for (int k = 1; k <= 4; k++) {
				float h = 0.016f * k;
				shut += std::max(h - field(points[i] + n * h), 0.0f) / h;
			}
			cavity[i] = std::clamp(1.0f - shut * 0.32f, 0.0f, 1.0f);
			int who = 0;
			bool m = false;
			field(points[i], &who, &m);
			owner[i] = who;
			bed[i] = m;
		}
	});
	// Charts: the face of the box of the stone a triangle belongs to; seams follow stone edges.
	SourceMesh mesh;
	std::unordered_map<uint64_t, uint32_t> split;
	for (size_t t = 0; t < faces.size(); t += 3) {
		uint32_t *f = &faces[t];
		int who = owner[f[0]] == owner[f[1]] ? owner[f[0]] : owner[f[2]];
		const Stone &s = stones[who];
		V3 mid = (points[f[0]] + points[f[1]] + points[f[2]]) * (1.0f / 3.0f) - s.centre;
		float local[3];
		int face = 0;
		float most = -10;
		float half[3] = {s.half.x, s.half.y, s.half.z};
		for (int a = 0; a < 3; a++) {
			local[a] = dot(mid, s.axis[a]);
			float over = std::fabs(local[a]) - half[a];
			if (over > most) {
				most = over;
				face = a * 2 + (local[a] < 0);
			}
		}
		V3 along = s.axis[(face / 2 + 1) % 3], up = s.axis[(face / 2 + 2) % 3];
		for (int k = 0; k < 3; k++) {
			uint64_t id = uint64_t(f[k]) << 24 | uint64_t(who) << 3 | uint64_t(face);
			auto put = split.emplace(id, uint32_t(mesh.vertices.size()));
			if (put.second) {
				SourceVertex v;
				v.at = points[f[k]];
				v.normal = normals[f[k]];
				V3 r = v.at - s.centre;
				v.u = 0.5f + dot(r, along) * 0.5f;
				v.v = 0.5f + dot(r, up) * 0.5f;
				v.tangent = unit(along - v.normal * dot(along, v.normal));
				v.side = dot(cross(v.normal, v.tangent), up) < 0 ? -1.0f : 1.0f;
				v.cavity = cavity[f[k]];
				v.tint = bed[f[k]] ? 0.0f : 0.15f + 0.85f * s.tint;
				mesh.vertices.push_back(v);
			}
			mesh.indices.push_back(put.first->second);
		}
	}
	save_source(argv[1], mesh);
	printf("stones %zu, triangles %zu, vertices %zu (%d places), quads lost %zu\n", stones.size(), mesh.indices.size() / 3, mesh.vertices.size(), count, lost);
}
