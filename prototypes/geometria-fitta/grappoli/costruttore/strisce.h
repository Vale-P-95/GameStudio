// PROTOTYPE - NOT FOR PRODUCTION
// Turns the triangles of a cluster into one strip: the engine draws every cluster with the same
// indexed mesh, (i, i+1, i+2) with odd triangles turned, so a corner runs the vertex shader about
// once a slot instead of three times a triangle.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

// Beam search: triangles are covered one at a time, and at every step only the most promising
// `width` ways of having covered that many survive. A way is worse the more slots it has used and
// the more lonely triangles it leaves behind, since each of those will cost a restart.
class Stripper {
	struct Way {
		uint64_t free[2];
		float cost; // slots plus what the leftovers are expected to cost
		float lonely;
		uint16_t slots;
		uint8_t p, q;
		uint8_t odd;
		uint8_t added;
		uint8_t add[5];
		int parent;
	};
	struct Step {
		int parent;
		uint8_t added;
		uint8_t add[5];
	};

	const uint8_t *corners = nullptr;
	int faces = 0;
	std::vector<int16_t> across = std::vector<int16_t>(256 * 256, -1); // directed edge -> triangle
	std::vector<std::array<int16_t, 3>> beside;
	std::vector<Way> now, then;
	std::vector<std::vector<Step>> story;

	static bool is_free(const Way &w, int t) { return t >= 0 && (w.free[t >> 6] >> (t & 63) & 1); }
	int free_beside(const Way &w, int t) const {
		return is_free(w, beside[t][0]) + is_free(w, beside[t][1]) + is_free(w, beside[t][2]);
	}
	// What a free triangle with this many free neighbours is likely to cost beyond its own slot.
	static float worry(int neighbours) {
		static const float cost[4] = {3.2f, 0.75f, 0.12f, 0.0f};
		return cost[neighbours];
	}
	// Free triangle that goes on from the slots p, q; the winding turns at every slot.
	int next(const Way &w) const {
		int t = w.odd ? across[w.q * 256 + w.p] : across[w.p * 256 + w.q];
		return is_free(w, t) ? t : -1;
	}
	void add(const Way &from, int parent, int t, std::initializer_list<int> slots, int p, int q, bool odd) {
		Way w = from;
		w.parent = parent;
		w.added = 0;
		for (int s : slots) {
			w.add[w.added++] = uint8_t(s);
		}
		w.slots = uint16_t(w.slots + w.added);
		w.p = uint8_t(p), w.q = uint8_t(q), w.odd = odd;
		w.lonely -= worry(free_beside(w, t));
		w.free[t >> 6] &= ~(uint64_t(1) << (t & 63));
		for (int o : beside[t]) {
			if (is_free(w, o)) {
				int n = free_beside(w, o);
				w.lonely += worry(n) - worry(std::min(n + 1, 3));
			}
		}
		w.cost = float(w.slots) + w.lonely;
		then.push_back(w);
	}
	void grow(const Way &w, int parent) {
		int t = w.slots ? next(w) : -1;
		if (t >= 0) {
			const uint8_t *c = corners + t * 3;
			int v = c[0] != w.p && c[0] != w.q ? c[0] : (c[1] != w.p && c[1] != w.q ? c[1] : c[2]);
			add(w, parent, t, {v}, w.q, v, !w.odd);
			add(w, parent, t, {w.p, v}, w.p, v, w.odd);
			return;
		}
		// Dead end: hop to a triangle that touches the last corners, or to the loneliest.
		int far[3] = {-1, -1, -1}, far_count[3] = {9, 9, 9};
		bool near = false;
		for (int f = 0; f < faces; f++) {
			if (!is_free(w, f)) {
				continue;
			}
			const uint8_t *c = corners + f * 3;
			if (w.slots) {
				for (int k = 0; k < 3; k++) {
					int x = c[(k + 1) % 3], y = c[(k + 2) % 3];
					if (c[k] == w.q) {
						if (w.odd) {
							std::swap(x, y);
						}
						add(w, parent, f, {w.q, x, y}, x, y, !w.odd);
						near = true;
					} else if (c[k] == w.p) {
						if (!w.odd) {
							std::swap(x, y);
						}
						add(w, parent, f, {w.p, w.p, x, y}, x, y, w.odd);
						near = true;
					}
				}
			}
			int n = free_beside(w, f);
			for (int i = 0; i < 3; i++) {
				if (n < far_count[i]) {
					for (int j = 2; j > i; j--) {
						far[j] = far[j - 1], far_count[j] = far_count[j - 1];
					}
					far[i] = f, far_count[i] = n;
					break;
				}
			}
		}
		for (int i = 0; i < (near ? 1 : 3) && far[i] >= 0; i++) {
			const uint8_t *c = corners + far[i] * 3;
			for (int k = 0; k < 3; k++) {
				int a = c[k], x = c[(k + 1) % 3], y = c[(k + 2) % 3];
				if (w.odd) {
					std::swap(x, y);
				}
				if (w.slots) {
					add(w, parent, far[i], {w.q, a, a, x, y}, x, y, !w.odd);
				} else {
					add(w, parent, far[i], {a, x, y}, x, y, !w.odd);
				}
			}
		}
	}

public:
	// Strip of at most 128 triangles.
	std::vector<uint8_t> make(const uint8_t *triangles, size_t count, size_t width) {
		corners = triangles;
		faces = int(count);
		for (int t = 0; t < faces; t++) {
			for (int k = 0; k < 3; k++) {
				across[corners[t * 3 + k] * 256 + corners[t * 3 + (k + 1) % 3]] = int16_t(t);
			}
		}
		beside.resize(count);
		for (int t = 0; t < faces; t++) {
			for (int k = 0; k < 3; k++) {
				beside[t][k] = across[corners[t * 3 + (k + 1) % 3] * 256 + corners[t * 3 + k]];
			}
		}
		Way start = {};
		for (int t = 0; t < faces; t++) {
			start.free[t >> 6] |= uint64_t(1) << (t & 63);
		}
		for (int t = 0; t < faces; t++) {
			start.lonely += worry(free_beside(start, t));
		}
		now.assign(1, start);
		story.resize(count);
		std::vector<uint64_t> seen;
		for (int step = 0; step < faces; step++) {
			then.clear();
			for (size_t i = 0; i < now.size(); i++) {
				grow(now[i], int(i));
			}
			std::stable_sort(then.begin(), then.end(), [](const Way &a, const Way &b) { return a.cost < b.cost; });
			now.clear();
			story[step].clear();
			seen.clear();
			for (const Way &w : then) {
				uint64_t mark = (w.free[0] * 0x9e3779b97f4a7c15u ^ w.free[1]) * 0xbf58476d1ce4e5b9u ^ uint64_t(w.p << 9 | w.q << 1 | w.odd);
				if (std::find(seen.begin(), seen.end(), mark) != seen.end()) {
					continue;
				}
				seen.push_back(mark);
				now.push_back(w);
				Step s = {w.parent, w.added, {}};
				std::copy(w.add, w.add + 5, s.add);
				story[step].push_back(s);
				if (now.size() >= width) {
					break;
				}
			}
		}
		std::vector<uint8_t> slots;
		int at = 0;
		for (int step = faces - 1; step >= 0; step--) {
			const Step &s = story[step][at];
			for (int i = s.added - 1; i >= 0; i--) {
				slots.push_back(s.add[i]);
			}
			at = s.parent;
		}
		std::reverse(slots.begin(), slots.end());
		for (int t = 0; t < faces; t++) {
			for (int k = 0; k < 3; k++) {
				across[corners[t * 3 + k] * 256 + corners[t * 3 + (k + 1) % 3]] = -1;
			}
		}
		return slots;
	}
};

// The triangle that starts at slot `at`; false when it is one of those that draw nothing.
inline bool strip_triangle(const uint8_t *slots, size_t at, uint32_t out[3]) {
	uint32_t a = slots[at], b = slots[at + 1], c = slots[at + 2];
	if (at & 1) {
		std::swap(a, b);
	}
	out[0] = a, out[1] = b, out[2] = c;
	return a != b && b != c && a != c;
}

// Vertex shader runs of an index list in batches of 32 different vertices and 96 indices, the model
// measured on NVIDIA cards by Kerbl et al. 2018. Nothing is shared between batches.
inline size_t batched_runs(const uint32_t *indices, size_t count) {
	uint32_t held[32];
	size_t runs = 0, used = 0, room = 0;
	for (size_t i = 0; i < count; i += 3) {
		uint32_t fresh[3];
		size_t news = 0;
		for (int k = 0; k < 3; k++) {
			uint32_t v = indices[i + k];
			if (std::find(held, held + used, v) == held + used && std::find(fresh, fresh + news, v) == fresh + news) {
				fresh[news++] = v;
			}
		}
		if (used + news > 32 || room == 32) {
			runs += used;
			used = 0, room = 0, news = 0;
			for (int k = 0; k < 3; k++) {
				uint32_t v = indices[i + k];
				if (std::find(fresh, fresh + news, v) == fresh + news) {
					fresh[news++] = v;
				}
			}
		}
		std::copy(fresh, fresh + news, held + used);
		used += news;
		room++;
	}
	return runs + used;
}
