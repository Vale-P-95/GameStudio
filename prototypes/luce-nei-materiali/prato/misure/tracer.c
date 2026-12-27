// PROTOTYPE - NOT FOR PRODUCTION
// Slow truth for meadow.gdshaderinc: rays through the real triangles of the meadow, repeated for
// ever in x and z. Usage: tracer <tile.bin> <bow in metres> <canopy height> [no hotspot] > numbers
// Lines: L leaf area | G sun azimuth facing | P sun azimuth h beam | D h sky | B sun kept h bounced |
// S sun view azimuth h sunlit_among_seen count; h = share of the height of the meadow
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TILE 6.0f
#define CELL 0.05f
#define NX 120
#define NY 48
typedef struct { float x, y, z; } V;
static V a(V p, V q) { return (V){p.x + q.x, p.y + q.y, p.z + q.z}; }
static V s(V p, V q) { return (V){p.x - q.x, p.y - q.y, p.z - q.z}; }
static V m(V p, float k) { return (V){p.x * k, p.y * k, p.z * k}; }
static float d(V p, V q) { return p.x * q.x + p.y * q.y + p.z * q.z; }
static V c(V p, V q) { return (V){p.y * q.z - p.z * q.y, p.z * q.x - p.x * q.z, p.x * q.y - p.y * q.x}; }
static V n1(V p) { return m(p, 1.0f / sqrtf(d(p, p) + 1e-20f)); }
typedef struct { V p, e1, e2, n; float area, ear, r[3]; } T;
static T *tri; static int nt; static int *head, *next, *item; static int used, cap;
static uint64_t seed = 88172645463325252ull;
static float rnd(void) { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; return (seed >> 40) / 16777216.0f; }
static int wrap(int i) { i %= NX; return i < 0 ? i + NX : i; }

static void build(void) {
	head = malloc(sizeof(int) * NX * NX * NY); memset(head, -1, sizeof(int) * NX * NX * NY);
	cap = nt * 40; next = malloc(cap * sizeof(int)); item = malloc(cap * sizeof(int));
	for (int i = 0; i < nt; i++) {
		V q[3] = {tri[i].p, a(tri[i].p, tri[i].e1), a(tri[i].p, tri[i].e2)};
		float lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9};
		for (int k = 0; k < 3; k++) { float v[3] = {q[k].x, q[k].y, q[k].z};
			for (int j = 0; j < 3; j++) { lo[j] = fminf(lo[j], v[j]); hi[j] = fmaxf(hi[j], v[j]); } }
		for (int x = floorf(lo[0] / CELL); x <= floorf(hi[0] / CELL); x++)
		for (int y = fmaxf(0, floorf(lo[1] / CELL)); y <= fminf(NY - 1, floorf(hi[1] / CELL)); y++)
		for (int z = floorf(lo[2] / CELL); z <= floorf(hi[2] / CELL); z++) {
			if (used == cap) { cap *= 2; next = realloc(next, cap * sizeof(int)); item = realloc(item, cap * sizeof(int)); }
			int g = (wrap(x) * NY + y) * NX + wrap(z);
			item[used] = i; next[used] = head[g]; head[g] = used++; } }
}

// Nearest hit, or -1 when the ray leaves (*floor = 1 through the ground).
static int cast(V o, V w, int skip, int any, float *dist, int *ground) {
	int g[3] = {floorf(o.x / CELL), floorf(o.y / CELL), floorf(o.z / CELL)};
	float ov[3] = {o.x, o.y, o.z}, wv[3] = {w.x, w.y, w.z}, tm[3], td[3]; int st[3];
	for (int k = 0; k < 3; k++) { st[k] = wv[k] > 0 ? 1 : -1; float iv = fabsf(wv[k]) > 1e-9f ? 1.0f / wv[k] : 1e9f;
		td[k] = fabsf(iv) * CELL; tm[k] = ((g[k] + (st[k] > 0)) * CELL - ov[k]) * iv; if (tm[k] < 0) tm[k] = fabsf(tm[k]); }
	float best = 1e9f; int hit = -1; *ground = 0;
	for (int step = 0; step < 6000; step++) {
		if (g[1] < 0) { *ground = 1; break; }
		if (g[1] >= NY && st[1] > 0) break;
		if (g[1] < NY)
			for (int l = head[(wrap(g[0]) * NY + g[1]) * NX + wrap(g[2])]; l >= 0; l = next[l]) {
				int i = item[l]; if (i == skip) continue; T *t = &tri[i];
				// Bring the ray near the copy of the triangle that lives in this cell.
				float sx = roundf(((g[0] + 0.5f) * CELL - t->p.x) / TILE) * TILE, sz = roundf(((g[2] + 0.5f) * CELL - t->p.z) / TILE) * TILE;
				V ro = {o.x - sx, o.y, o.z - sz}; V h = c(w, t->e2); float det = d(t->e1, h); if (fabsf(det) < 1e-12f) continue;
				float f = 1.0f / det; V q0 = s(ro, t->p); float u = f * d(q0, h); if (u < 0 || u > 1) continue;
				V q = c(q0, t->e1); float v = f * d(w, q); if (v < 0 || u + v > 1) continue;
				float tt = f * d(t->e2, q); if (tt > 1e-4f && tt < best) { best = tt; hit = i; if (any) return hit; } }
		int k = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2);
		if (hit >= 0 && best <= tm[k]) break;
		tm[k] += td[k]; g[k] += st[k]; }
	*dist = best; if (hit >= 0) *ground = 0; return hit;
}
static V sun(float el, float az) { el *= M_PI / 180; return (V){cosf(el) * cosf(az), sinf(el), cosf(el) * sinf(az)}; }
static V lambert(V n) { float u = rnd(), f = 6.2831853f * rnd(), r = sqrtf(u); V t = n1(fabsf(n.y) < 0.9f ? c(n, (V){0, 1, 0}) : c(n, (V){1, 0, 0})); V b = c(n, t);
	return a(a(m(t, r * cosf(f)), m(b, r * sinf(f))), m(n, sqrtf(1 - u))); }
static float *cdf; static float total;
static int pick(void) { float u = rnd() * total; int lo = 0, hi = nt - 1; while (lo < hi) { int k = (lo + hi) / 2; if (cdf[k] < u) lo = k + 1; else hi = k; } return lo; }
static V on(int i) { float u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; } return a(tri[i].p, a(m(tri[i].e1, u), m(tri[i].e2, v))); }

int main(int argc, char **argv) {
	FILE *f = fopen(argv[1], "rb"); float bow = atof(argv[2]), H = atof(argv[3]); int32_t cnt; if (fread(&cnt, 4, 1, f) != 1) return 1;
	float *raw = malloc(cnt * 60); if (fread(raw, 60, cnt, f) != (size_t)cnt) return 1;
	tri = malloc(cnt * sizeof(T)); cdf = malloc(cnt * 4);
	for (int i = 0; i < cnt; i++) { V q[3];
		// The gust bows the tips toward +x, as in the shader: `bow` metres times height squared.
		for (int k = 0; k < 3; k++) { float *p = raw + i * 15 + k * 5; float r = p[3] * p[3]; q[k] = (V){p[0] + bow * r, p[1] - 0.4f * bow * r, p[2]}; }
		T t; t.p = q[0]; t.e1 = s(q[1], q[0]); t.e2 = s(q[2], q[0]); V k = c(t.e1, t.e2); t.area = 0.5f * sqrtf(d(k, k)); t.n = n1(k); t.ear = raw[i * 15 + 4];
		if (t.area < 1e-9f) continue; total += t.area; cdf[nt] = total; tri[nt++] = t; }
	build(); float far; int gr;
	printf("L %g\n", total / (TILE * TILE));
	float els[4] = {12, 25, 40, 62};
	for (int e = 0; e < 4; e++) for (int way = 0; way < 3; way++) { // azimuth 0, 90, 180 from the bow
		V w = sun(els[e], way * M_PI / 2); double g = 0; for (int i = 0; i < nt; i++) g += tri[i].area * fabsf(d(tri[i].n, w)); printf("G %g %d %g\n", els[e], way * 90, g / total); }
	#define BINS 8
	for (int e = 0; e < 4; e++) for (int way = 0; way < 3; way++) { double got[BINS] = {0}, all[BINS] = {0};
		for (int k = 0; k < 60000; k++) { int i = pick(); if (tri[i].ear > 0.5f) continue; V p = on(i); int b = p.y / H * BINS; if (b >= BINS) continue; all[b]++;
			got[b] += cast(p, sun(els[e], way * M_PI / 2), i, 1, &far, &gr) < 0; }
		for (int b = 0; b < BINS; b++) if (all[b] > 100) printf("P %g %d %g %g\n", els[e], way * 90, (b + 0.5) / BINS, got[b] / all[b]); }
	// Sky of even brightness: mean irradiance of the two sides against that of an open floor... both
	// sides of a blade in the open field would get 1/2 from the sky and 1/2 from the ground.
	{ double got[BINS] = {0}, all[BINS] = {0};
		for (int k = 0; k < 200000; k++) { int i = pick(); V p = on(i); int b = p.y / H * BINS; if (b >= BINS || tri[i].ear > 0.5f) continue; V w = lambert(rnd() < 0.5f ? tri[i].n : m(tri[i].n, -1)); all[b]++;
			if (w.y > 0) got[b] += cast(p, w, i, 1, &far, &gr) < 0; }
		for (int b = 0; b < BINS; b++) if (all[b] > 100) printf("D %g %g\n", (b + 0.5) / BINS, 2 * got[b] / all[b]); }
	// Scattered sun: mean irradiance of the two sides of a blade by light that has bounced. The
	// ground sends back what a deep meadow would (reflectance omega / 2).
	float oms[3] = {0.3, 0.6, 0.85};
	for (int e = 0; e < 4; e += 1) for (int o = 0; o < 3; o++) { double got[BINS] = {0}, all[BINS] = {0};
		for (int k = 0; k < 40000; k++) { int i = pick(); V p = on(i); int b = p.y / H * BINS; if (b >= BINS || tri[i].ear > 0.5f) continue; all[b]++; float az = 6.2831853f * rnd(); V L = sun(els[e], az);
			V w = lambert(rnd() < 0.5f ? tri[i].n : m(tri[i].n, -1)); float thr = 1; int from = i;
			for (int j = 0; j < 14; j++) { int h = cast(p, w, from, 0, &far, &gr); if (h < 0 && !gr) break;
				V n; if (h < 0) { p = a(p, m(w, -p.y / w.y * 0.9999f)); n = (V){0, 1, 0}; thr *= oms[o] * 0.5f; from = -1;
					got[b] += thr * L.y * (cast(p, L, -1, 1, &far, &gr) < 0); w = lambert(n); continue; }
				p = a(p, m(w, far)); n = tri[h].n; from = h; thr *= oms[o];
				// Half comes back, half goes through, and the sun is on one side only: mean of the two.
				got[b] += thr * 0.5f * fabsf(d(n, L)) * (cast(p, L, h, 1, &far, &gr) < 0); w = lambert(rnd() < 0.5f ? n : m(n, -1)); } }
		for (int b = 0; b < BINS; b++) if (all[b] > 100) printf("B %g %g %g %g\n", els[e], oms[o], (b + 0.5) / BINS, got[b] / all[b]); }
	if (argc > 4) return 0;
	// Hotspot: share of the blade points SEEN from outside that are in the sun, by view azimuth from it.
	float vel[2] = {15, 35}, saz[6] = {0, 5, 15, 40, 90, 180};
	for (int e = 0; e < 4; e++) for (int v = 0; v < 2; v++) for (int z = 0; z < 6; z++) { double got[BINS] = {0}, all[BINS] = {0};
		for (int k = 0; k < 40000; k++) { V to = sun(vel[v], saz[z] * M_PI / 180); V p = {rnd() * TILE, NY * CELL - 0.01f, rnd() * TILE}; V w = m(to, -1); int h = cast(p, w, -1, 0, &far, &gr); if (h < 0 || tri[h].ear > 0.5f) continue;
			p = a(p, m(w, far)); int b = p.y / H * BINS; if (b >= BINS) continue; all[b]++; got[b] += cast(p, sun(els[e], 0), h, 1, &far, &gr) < 0; }
		for (int b = 0; b < BINS; b++) if (all[b] > 150) printf("S %g %g %g %g %g %g\n", els[e], vel[v], saz[z], (b + 0.5) / BINS, got[b] / all[b], all[b]); }
	return 0;
}
