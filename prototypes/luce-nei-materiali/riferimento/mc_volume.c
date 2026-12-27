// PROTOTYPE - NOT FOR PRODUCTION
// Offline truth for the light that travels inside matter: an analogue Monte Carlo volume tracer.
//
// Nothing here is meant to be fast in a game; everything is meant to be right. No diffusion
// approximation, no similarity trick: photons fly, collide, turn (Henyey-Greenstein, or a real
// two-sided leaf) and leave. Colour is carried as a weight per albedo, so one photon answers for
// many materials at once.
//
//   gcc -O3 -march=native -fopenmp mc_volume.c -o mc_volume -lm
//   ./mc_volume slab   <tau> <g> <mu0 | -1 = diffuse> <photons>
//   ./mc_volume sphere <radius in mean free paths> <g> <photons>
//   ./mc_volume poly   <points file> <lx> <lz> <g> <photons> <sigma_s> <sa_r> <sa_g> <sa_b>
//   ./mc_volume crown  <ax> <ay> <az> <leaf radius> <tau across> <falloff> <clump> <seed> <photons>
//                      <sun elevation deg>
// Output: comma separated lines on stdout, normalised to one unit of light falling on the body.
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

typedef struct { double x, y, z; } V;
typedef struct { uint64_t s[2]; } Rng;

static inline uint64_t splitmix(uint64_t *x) {
	uint64_t z = (*x += 0x9e3779b97f4a7c15ull);
	z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull;
	z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
	return z ^ (z >> 31);
}
static inline double rnd(Rng *r) { // xoroshiro128+, in [0, 1)
	uint64_t a = r->s[0], b = r->s[1], out = a + b;
	b ^= a;
	r->s[0] = ((a << 24) | (a >> 40)) ^ b ^ (b << 16);
	r->s[1] = (b << 37) | (b >> 27);
	return (out >> 11) * 0x1.0p-53;
}
static Rng rng_for(uint64_t seed, int thread) {
	uint64_t x = seed * 1000003ull + (uint64_t)thread;
	Rng r;
	r.s[0] = splitmix(&x);
	r.s[1] = splitmix(&x);
	return r;
}
static inline V add(V a, V b, double t) { return (V){a.x + b.x * t, a.y + b.y * t, a.z + b.z * t}; }
static inline double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

// Turns `d` by an angle whose cosine is `c`, around a random azimuth.
static V turn(V d, double c, Rng *r) {
	double s = sqrt(fmax(0.0, 1.0 - c * c)), p = 2.0 * M_PI * rnd(r);
	double sign = copysign(1.0, d.z), a = -1.0 / (sign + d.z), b = d.x * d.y * a;
	V t = {1.0 + sign * d.x * d.x * a, sign * b, -sign * d.x};
	V u = {b, sign + d.y * d.y * a, -d.y};
	double k1 = s * cos(p), k2 = s * sin(p);
	return (V){t.x * k1 + u.x * k2 + d.x * c, t.y * k1 + u.y * k2 + d.y * c, t.z * k1 + u.z * k2 + d.z * c};
}
static double hg(double g, Rng *r) {
	if (fabs(g) < 1e-4) return 2.0 * rnd(r) - 1.0;
	double q = (1.0 - g * g) / (1.0 - g + 2.0 * g * rnd(r));
	return (1.0 + g * g - q * q) / (2.0 * g);
}
static inline double flight(Rng *r) { return -log(1.0 - rnd(r)); }

// Albedos of single scattering followed together: s = sqrt(1 - albedo) spreads them evenly in look.
#define NA 12
static double alb[NA];
static void init_albedos(void) {
	static const double s[NA] = {0.0, 0.03, 0.06, 0.1, 0.15, 0.22, 0.3, 0.4, 0.5, 0.65, 0.8, 0.95};
	for (int i = 0; i < NA; i++) alb[i] = 1.0 - s[i] * s[i];
}

// --- Flat slab ----------------------------------------------------------------------------------

#define NZ 40
static int run_slab(double tau, double g, double mu0, long n) {
	double R[NA] = {0}, T[NA] = {0}, F[NZ][NA] = {{0}}, beam = 0.0;
#pragma omp parallel reduction(+ : R[:NA], T[:NA], F[:NZ][:NA], beam)
	{
		Rng r = rng_for(1234, omp_get_thread_num());
#pragma omp for
		for (long i = 0; i < n; i++) {
			double w[NA], z = 0.0;
			double mu = mu0 > 0.0 ? mu0 : sqrt(1.0 - rnd(&r)); // diffuse light: cosine weighted
			V d = {sqrt(1.0 - mu * mu), 0.0, mu};
			int hits = 0;
			for (int k = 0; k < NA; k++) w[k] = 1.0;
			for (;;) {
				z += d.z * flight(&r);
				if (z < 0.0) { for (int k = 0; k < NA; k++) R[k] += w[k]; break; }
				if (z >= tau) {
					for (int k = 0; k < NA; k++) T[k] += w[k];
					if (hits == 0) beam += 1.0;
					break;
				}
				// Collision density = light present at this depth (fluence, in mean free paths).
				int bin = (int)(z / tau * NZ);
				if (hits > 0) for (int k = 0; k < NA; k++) F[bin][k] += w[k];
				for (int k = 0; k < NA; k++) w[k] *= alb[k];
				hits++;
				d = turn(d, hg(g, &r), &r);
			}
		}
	}
	printf("albedo,R,T,beam");
	for (int b = 0; b < NZ; b++) printf(",f%d", b);
	printf("\n");
	for (int k = 0; k < NA; k++) {
		printf("%.6f,%.6f,%.6f,%.6f", alb[k], R[k] / n, T[k] / n, beam / n);
		for (int b = 0; b < NZ; b++) printf(",%.5f", F[b][k] / n / (tau / NZ));
		printf("\n");
	}
	return 0;
}

// --- Sphere in parallel light -------------------------------------------------------------------

#define NX 40
static int run_sphere(double rad, double g, long n) {
	double M[NX][NA] = {{0}}, B[NX] = {0};
#pragma omp parallel reduction(+ : M[:NX][:NA], B[:NX])
	{
		Rng r = rng_for(77, omp_get_thread_num());
#pragma omp for
		for (long i = 0; i < n; i++) {
			// Light travels along -z, so the cosine at the exit point is simply z / radius.
			double q = sqrt(rnd(&r)) * rad;
			V p = {q, 0.0, sqrt(rad * rad - q * q)}, d = {0.0, 0.0, -1.0};
			double w[NA];
			int hits = 0;
			for (int k = 0; k < NA; k++) w[k] = 1.0;
			for (;;) {
				double b = dot(p, d), c = dot(p, p) - rad * rad;
				double edge = -b + sqrt(fmax(0.0, b * b - c)), t = flight(&r);
				if (t >= edge) {
					p = add(p, d, edge);
					int bin = (int)((p.z / rad + 1.0) * 0.5 * NX);
					bin = bin < 0 ? 0 : bin >= NX ? NX - 1 : bin;
					if (hits == 0) B[bin] += 1.0;
					else for (int k = 0; k < NA; k++) M[bin][k] += w[k];
					break;
				}
				p = add(p, d, t);
				for (int k = 0; k < NA; k++) w[k] *= alb[k];
				hits++;
				d = turn(d, hg(g, &r), &r);
			}
		}
	}
	// Exitance over the irradiance of the light: bin area 2 pi R^2 dx against a disc pi R^2.
	double norm = 1.0 / (n * 2.0 * (2.0 / NX));
	printf("cosine,beam");
	for (int k = 0; k < NA; k++) printf(",a%.6f", alb[k]);
	printf("\n");
	for (int b = 0; b < NX; b++) {
		printf("%.4f,%.6f", -1.0 + (b + 0.5) * 2.0 / NX, B[b] * norm);
		for (int k = 0; k < NA; k++) printf(",%.6f", M[b][k] * norm);
		printf("\n");
	}
	return 0;
}

// --- Extruded outline: wedge, snow drift with a lip ---------------------------------------------

typedef struct { double x, z; } P2;
static P2 pts[2048];
static int np;

// Nearest crossing of the outline (extruded along y) from p along d, skipping edge `skip`.
static double cross_edge(V p, V d, int skip, int *edge) {
	double best = INFINITY;
	for (int i = 0; i < np; i++) {
		if (i == skip) continue;
		P2 a = pts[i], b = pts[(i + 1) % np];
		double ex = b.x - a.x, ez = b.z - a.z, den = d.x * ez - d.z * ex;
		if (fabs(den) < 1e-14) continue;
		double ax = a.x - p.x, az = a.z - p.z;
		double t = (ax * ez - az * ex) / den, u = (ax * d.z - az * d.x) / den;
		if (t > 1e-9 && u >= 0.0 && u <= 1.0 && t < best) { best = t; *edge = i; }
	}
	return best;
}

static int run_poly(const char *file, double lx, double lz, double g, long n, double ss, const double sa[3]) {
	FILE *f = fopen(file, "r");
	if (!f) return 1;
	while (np < 2048 && fscanf(f, "%lf %lf", &pts[np].x, &pts[np].z) == 2) np++;
	fclose(f);
	double len = hypot(lx, lz), lo = INFINITY, hi = -INFINITY, top = -INFINITY;
	V l = {-lx / len, 0.0, -lz / len}; // travel direction; (lx, lz) points to the light
	for (int i = 0; i < np; i++) {
		double s = pts[i].x * l.z - pts[i].z * l.x, h = -(pts[i].x * l.x + pts[i].z * l.z);
		lo = fmin(lo, s); hi = fmax(hi, s); top = fmax(top, h);
	}
	double (*E)[7] = calloc(np, sizeof *E);
	double *acc = (double *)E;
	int cells = np * 7;
#pragma omp parallel reduction(+ : acc[:cells])
	{
		Rng r = rng_for(4321, omp_get_thread_num());
#pragma omp for schedule(dynamic, 1000)
		for (long i = 0; i < n; i++) {
			double s = lo + (hi - lo) * rnd(&r), h = top + 1.0;
			V p = {s * l.z - h * l.x, 0.0, -s * l.x - h * l.z}, d = l;
			int e = -1, hits = 0;
			double t = cross_edge(p, d, -1, &e);
			if (!isfinite(t)) continue;
			p = add(p, d, t);
			acc[e * 7 + 6] += 1.0; // light received by this edge, once, from the sun
			double w = 1.0, path = 0.0;
			int outside_again = 0;
			for (;;) {
				t = cross_edge(p, d, e, &e);
				if (!isfinite(t)) break;
				double fl = flight(&r) / ss;
				if (outside_again) { p = add(p, d, t); outside_again = 0; continue; }
				if (fl < t) { p = add(p, d, fl); path += fl; e = -1; d = turn(d, hg(g, &r), &r); hits++; }
				else {
					p = add(p, d, t); path += t;
					for (int k = 0; k < 3; k++) acc[e * 7 + (hits ? 0 : 3) + k] += w * exp(-sa[k] * path);
					outside_again = 1; // may enter again through a hollow
				}
				if (path * sa[2] > 12.0 && path * sa[0] > 12.0) break;
				if (hits > 200000) break;
			}
		}
	}
	printf("x,z,length,r,g,b,beam_r,beam_g,beam_b,sun\n");
	for (int i = 0; i < np; i++) {
		P2 a = pts[i], b = pts[(i + 1) % np];
		double L = hypot(b.x - a.x, b.z - a.z), k = (hi - lo) / (n * L);
		printf("%.5f,%.5f,%.5f", 0.5 * (a.x + b.x), 0.5 * (a.z + b.z), L);
		for (int c = 0; c < 7; c++) printf(",%.6f", acc[i * 7 + c] * k);
		printf("\n");
	}
	return 0;
}

// --- Crown of real, separate leaves -------------------------------------------------------------

typedef struct { V p, n; double ld, tx, ty, tl; } Leaf;
static double ax[3], falloff;

static double density(V p) { // 1 in the middle, falling to 0 at the edge as 1 - u^falloff
	double u = sqrt(p.x * p.x / (ax[0] * ax[0]) + p.y * p.y / (ax[1] * ax[1]) + p.z * p.z / (ax[2] * ax[2]));
	return u >= 1.0 ? 0.0 : 1.0 - pow(u, falloff);
}
static double thickness(V p, V d) {
	double s = 0.0, step = fmax(ax[0], fmax(ax[1], ax[2])) / 100.0;
	for (int i = 0; i < 220; i++) s += density(add(p, d, (i + 0.5) * step));
	return s * step;
}
#define GN 48
#define NC 9
// Reflectance and transmittance of the three leaves, RGB each.
static const double LR[NC] = {.15, .22, .03, .06, .11, .03, .48, .31, .02};
static const double LT[NC] = {.20, .27, .01, .05, .10, .00, .41, .24, .00};

static V cosine_dir(V n, Rng *r) { return turn(n, sqrt(rnd(r)), r); }

static int run_crown(char **a) {
	for (int i = 0; i < 3; i++) ax[i] = atof(a[i]);
	double lr = atof(a[3]), across = atof(a[4]);
	falloff = atof(a[5]);
	int clump = atoi(a[6]);
	uint64_t seed = (uint64_t)atoll(a[7]);
	long n = atol(a[8]);
	double el = atof(a[9]) * M_PI / 180.0;
	V sun = {cos(el) * cos(0.3), cos(el) * sin(0.3), sin(el)}, l = {-sun.x, -sun.y, -sun.z};
	// Leaf area density so that the horizontal chord through the centre is worth `across`. Randomly
	// tilted leaves show half their area to any ray.
	double lad = across / (0.5 * 2.0 * thickness((V){0, 0, 0}, (V){1, 0, 0}));
	double vol = 0.0;
	Rng r0 = rng_for(seed, 999);
	int tries = 400000;
	for (int i = 0; i < tries; i++)
		vol += density((V){(2 * rnd(&r0) - 1) * ax[0], (2 * rnd(&r0) - 1) * ax[1], (2 * rnd(&r0) - 1) * ax[2]});
	vol *= 8.0 * ax[0] * ax[1] * ax[2] / tries;
	double area = M_PI * lr * lr;
	int nl = (int)(lad * vol / area);
	Leaf *L = malloc(nl * sizeof *L);
	for (int i = 0; i < nl;) {
		V c;
		do c = (V){(2 * rnd(&r0) - 1) * ax[0], (2 * rnd(&r0) - 1) * ax[1], (2 * rnd(&r0) - 1) * ax[2]};
		while (rnd(&r0) > density(c));
		// A clump is a tuft of leaves around one twig: same mean density, real gaps between tufts.
		for (int j = 0; j < (clump > 1 ? clump : 1) && i < nl; j++, i++) {
			double spread = clump > 1 ? 0.12 * ax[0] * cbrt(rnd(&r0)) : 0.0;
			V u = turn((V){0, 0, 1}, 2 * rnd(&r0) - 1, &r0);
			L[i].p = add(c, u, spread);
			L[i].n = turn((V){0, 0, 1}, 2 * rnd(&r0) - 1, &r0);
			L[i].ld = dot(L[i].n, sun);
			L[i].tx = 0.5 * lad * thickness(L[i].p, sun);
			L[i].ty = 0.5 * lad * thickness(L[i].p, l);
			// Mean optical depth over all directions, the number a baked field keeps as c0.
			double m = 0.0;
			for (int k = 0; k < 32; k++) {
				double cz = 1.0 - (2.0 * k + 1.0) / 32.0, ph = 2.399963 * k, sz = sqrt(1.0 - cz * cz);
				m += thickness(L[i].p, (V){sz * cos(ph), sz * sin(ph), cz});
			}
			L[i].tl = 0.5 * lad * m / 32.0;
		}
	}
	// Uniform grid.
	double half = fmax(ax[0], fmax(ax[1], ax[2])) * 1.15 + lr, cell = 2.0 * half / GN;
	int *start = calloc(GN * GN * GN + 1, sizeof(int)), *items = NULL;
	for (int pass = 0; pass < 2; pass++) {
		int *fill = NULL;
		if (pass) {
			for (int i = 0; i < GN * GN * GN; i++) start[i + 1] += start[i];
			items = malloc((start[GN * GN * GN] + 1) * sizeof(int));
			fill = calloc(GN * GN * GN, sizeof(int));
		}
		for (int i = 0; i < nl; i++) {
			int lo[3], hi[3];
			double c[3] = {L[i].p.x, L[i].p.y, L[i].p.z};
			for (int k = 0; k < 3; k++) {
				lo[k] = (int)fmax(0, floor((c[k] - lr + half) / cell));
				hi[k] = (int)fmin(GN - 1, floor((c[k] + lr + half) / cell));
			}
			for (int x = lo[0]; x <= hi[0]; x++) for (int y = lo[1]; y <= hi[1]; y++) for (int z = lo[2]; z <= hi[2]; z++) {
				int id = (x * GN + y) * GN + z;
				if (!pass) start[id + 1]++;
				else items[start[id] + fill[id]++] = i;
			}
		}
		free(fill);
	}
	// Per leaf: direct hits, then scattered flux on the sunny side and on the other side, NC colours.
	int stride = 1 + 2 * NC, cells = nl * stride;
	double *acc = calloc(cells, sizeof(double)), out = 0.0, in = 0.0;
	double disc = half * 1.0, beam_area = M_PI * disc * disc;
#pragma omp parallel
	{
		Rng r = rng_for(seed + 5, omp_get_thread_num());
		double *my = calloc(cells, sizeof(double)), myout = 0.0, myin = 0.0;
#pragma omp for
		for (long i = 0; i < n; i++) {
			double q = disc * sqrt(rnd(&r)), ph = 2.0 * M_PI * rnd(&r);
			V u = {-sin(el) * cos(0.3), -sin(el) * sin(0.3), cos(el)}, v = {-sin(0.3), cos(0.3), 0.0};
			V p = add(add(add((V){0, 0, 0}, u, q * cos(ph)), v, q * sin(ph)), sun, 2.0 * half), d = l;
			double w[NC], rr = 1.0;
			for (int k = 0; k < NC; k++) w[k] = 1.0;
			int last = -1, hits = 0;
			for (;;) {
				// Walk the grid (3D-DDA) to the nearest leaf.
				double t0 = 0.0, t1 = INFINITY, o[3] = {p.x, p.y, p.z}, dd[3] = {d.x, d.y, d.z};
				for (int k = 0; k < 3; k++) {
					double ia = (-half - o[k]) / dd[k], ib = (half - o[k]) / dd[k];
					t0 = fmax(t0, fmin(ia, ib)); t1 = fmin(t1, fmax(ia, ib));
				}
				int found = -1;
				if (t0 < t1) {
					int c[3], st[3];
					double tm[3], td[3], best = INFINITY;
					for (int k = 0; k < 3; k++) {
						double e = o[k] + dd[k] * (t0 + 1e-9) + half;
						c[k] = (int)fmin(GN - 1, fmax(0, floor(e / cell)));
						st[k] = dd[k] > 0 ? 1 : -1;
						td[k] = cell / fabs(dd[k]);
						tm[k] = ((c[k] + (dd[k] > 0)) * cell - half - o[k]) / dd[k];
					}
					for (;;) {
						int id = (c[0] * GN + c[1]) * GN + c[2];
						for (int j = start[id]; j < start[id + 1]; j++) {
							int f = items[j];
							if (f == last) continue;
							double den = dot(L[f].n, d);
							V rel = add(L[f].p, p, -1.0);
							double t = dot(rel, L[f].n) / den;
							if (t <= 0.0 || t >= best) continue;
							V m = add(rel, d, -t);
							if (dot(m, m) < lr * lr) { best = t; found = f; }
						}
						int k = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2);
						if (found >= 0 && best <= tm[k]) break;
						c[k] += st[k];
						if (c[k] < 0 || c[k] >= GN) break;
						tm[k] += td[k];
					}
					if (found >= 0) p = add(p, d, best);
				}
				if (found < 0) {
					if (hits) for (int k = 0; k < 3; k++) myout += w[6 + k] / 3.0;
					break;
				}
				double *m = my + (long)found * stride;
				double facing = dot(L[found].n, d); // < 0: the ray strikes the side n points to
				int sunny = (facing < 0.0) == (L[found].ld > 0.0);
				if (!hits) { m[0] += 1.0; myin += 1.0; }
				else for (int k = 0; k < NC; k++) m[1 + (sunny ? 0 : NC) + k] += w[k];
				// Reflect or pass with even odds; the colour weights put the true odds back.
				int pass = rnd(&r) < 0.5;
				double big = 0.0;
				for (int k = 0; k < NC; k++) { w[k] *= 2.0 * (pass ? LT[k] : LR[k]); big = fmax(big, w[k]); }
				V nn = L[found].n;
				if ((facing < 0.0) == pass) nn = (V){-nn.x, -nn.y, -nn.z};
				if (big < 0.05) {
					rr = big / 0.05;
					if (rnd(&r) > rr) break;
					for (int k = 0; k < NC; k++) w[k] /= rr;
				}
				d = cosine_dir(nn, &r);
				last = found;
				hits++;
			}
		}
#pragma omp critical
		{
			for (int i = 0; i < cells; i++) acc[i] += my[i];
			out += myout; in += myin;
		}
		free(my);
	}
	fprintf(stderr, "leaves %d lad %.3f hit %.4f scattered out (yellow) %.4f\n", nl, lad, in / n, out / in);
	double k = beam_area / (n * area); // flux per one-sided leaf area over the sun's irradiance
	fwrite(&nl, sizeof(int), 1, stdout);
	for (int i = 0; i < nl; i++) {
		float row[6 + 1 + 2 * NC] = {L[i].p.x, L[i].p.y, L[i].p.z, L[i].tx, L[i].ty, L[i].tl};
		for (int j = 0; j < stride; j++) row[6 + j] = acc[i * stride + j] * k;
		fwrite(row, sizeof(float), 6 + stride, stdout);
	}
	return 0;
}

int main(int argc, char **argv) {
	init_albedos();
	if (argc >= 6 && !strcmp(argv[1], "slab")) return run_slab(atof(argv[2]), atof(argv[3]), atof(argv[4]), atol(argv[5]));
	if (argc >= 5 && !strcmp(argv[1], "sphere")) return run_sphere(atof(argv[2]), atof(argv[3]), atol(argv[4]));
	if (argc >= 11 && !strcmp(argv[1], "poly")) {
		double sa[3] = {atof(argv[8]), atof(argv[9]), atof(argv[10])};
		return run_poly(argv[2], atof(argv[3]), atof(argv[4]), atof(argv[5]), atol(argv[6]), atof(argv[7]), sa);
	}
	if (argc >= 12 && !strcmp(argv[1], "crown")) return run_crown(argv + 2);
	fprintf(stderr, "see the top of mc_volume.c for the arguments\n");
	return 2;
}
