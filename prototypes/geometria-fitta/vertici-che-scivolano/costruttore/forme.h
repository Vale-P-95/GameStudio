// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
// Forme di prova procedurali: una roccia scalpellata e una trave intagliata, chiuse (senza bordi aperti).
// UV divise in 6 isole (cuciture); la trave ha anche gli spigoli vivi (normali separate).
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <string>
#include <unordered_map>
#include <vector>

struct V3 {
	float x = 0, y = 0, z = 0;
	V3 operator+(V3 b) const { return { x + b.x, y + b.y, z + b.z }; }
	V3 operator-(V3 b) const { return { x - b.x, y - b.y, z - b.z }; }
	V3 operator*(float s) const { return { x * s, y * s, z * s }; }
};
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; }
inline float len(V3 a) { return std::sqrt(dot(a, a)); }
inline V3 norm(V3 a) { float l = len(a); return l > 0 ? a * (1 / l) : V3{ 0, 1, 0 }; }

struct Forma {
	std::vector<V3> pos, nor;
	std::vector<float> uv; // 2 per vertice
	std::vector<unsigned> idx;
};

inline uint32_t mescola(uint32_t h) { h ^= h >> 16; h *= 0x7feb352d; h ^= h >> 15; h *= 0x846ca68b; return h ^ (h >> 16); }
inline float caso(int x, int y, int z, int s) {
	return (mescola(uint32_t(x) * 73856093u ^ uint32_t(y) * 19349663u ^ uint32_t(z) * 83492791u ^ uint32_t(s) * 2654435761u) & 0xffffff) / 16777215.f;
}
inline float rumore(V3 p, int seme) {
	int x = int(std::floor(p.x)), y = int(std::floor(p.y)), z = int(std::floor(p.z));
	auto f = [](float t) { return t * t * t * (t * (t * 6 - 15) + 10); };
	float u = f(p.x - x), v = f(p.y - y), w = f(p.z - z), r = 0;
	for (int i = 0; i < 8; i++)
		r += caso(x + (i & 1), y + ((i >> 1) & 1), z + (i >> 2), seme) * ((i & 1) ? u : 1 - u) * ((i & 2) ? v : 1 - v) * ((i & 4) ? w : 1 - w);
	return r * 2 - 1;
}
inline float strati(V3 p, int ottave, int seme) {
	float r = 0, a = 0.5f;
	for (int i = 0; i < ottave; i++, a *= 0.5f, p = p * 2.03f)
		r += a * rumore(p, seme + i);
	return r;
}
inline float gradino(float a, float b, float x) { float t = std::clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }

// Normali pesate sull'area. salda=true: medie anche attraverso le cuciture (superficie liscia).
inline void normali(Forma &f, bool salda) {
	std::vector<unsigned> capo(f.pos.size());
	std::unordered_map<std::string, unsigned> visti;
	for (unsigned i = 0; i < capo.size(); i++)
		capo[i] = salda ? visti.try_emplace(std::string((char *)&f.pos[i], 12), i).first->second : i;
	f.nor.assign(f.pos.size(), V3{});
	for (size_t i = 0; i < f.idx.size(); i += 3) {
		V3 a = f.pos[f.idx[i]], n = cross(f.pos[f.idx[i + 1]] - a, f.pos[f.idx[i + 2]] - a);
		for (int k = 0; k < 3; k++)
			f.nor[capo[f.idx[i + k]]] = f.nor[capo[f.idx[i + k]]] + n;
	}
	for (size_t i = 0; i < capo.size(); i++)
		f.nor[i] = norm(f.nor[capo[i]]);
}

// Griglia (nu x nv celle); isola = casella 0..5 nell'atlante UV 3x2.
template <class P>
void griglia(Forma &f, int nu, int nv, int isola, P punto) {
	unsigned base = unsigned(f.pos.size());
	for (int j = 0; j <= nv; j++)
		for (int i = 0; i <= nu; i++) {
			f.pos.push_back(punto(i, j));
			f.uv.push_back((isola % 3 + 0.01f + 0.98f * i / nu) / 3);
			f.uv.push_back((isola / 3 + 0.01f + 0.98f * j / nv) / 2);
		}
	for (int j = 0; j < nv; j++)
		for (int i = 0; i < nu; i++) {
			unsigned a = base + j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1;
			unsigned q[2][6] = { { a, b, d, a, d, c }, { a, b, c, b, d, c } };
			f.idx.insert(f.idx.end(), q[(i + j) & 1], q[(i + j) & 1] + 6);
		}
}

inline Forma roccia(int n) {
	Forma f;
	std::vector<V3> piani;
	std::vector<float> dist;
	for (int i = 0; i < 26; i++) { // spirale di Fibonacci: facce scalpellate ben distribuite
		float z = 1 - 2 * (i + 0.5f) / 26, a = i * 2.39996f, r = std::sqrt(1 - z * z);
		piani.push_back(norm({ r * std::cos(a) + 0.3f * rumore({ i * 1.7f, 0.3f, 0 }, 3), z, r * std::sin(a) }));
		dist.push_back(2.3f + 0.55f * rumore({ i * 3.1f, 7.7f, 1.5f }, 5));
	}
	auto superficie = [&](V3 d) {
		float s = 0;
		for (size_t i = 0; i < piani.size(); i++) // minimo morbido fra i piani
			s += std::exp(-14.f * dist[i] / std::max(dot(piani[i], d), 0.05f));
		float r = -std::log(s) / 14.f;
		V3 p = d * r;
		float vene = 1 - std::fabs(strati(p * 0.9f, 4, 11)) * 9; // solchi sottili dove il rumore passa per zero
		float falda = std::fabs(std::fmod(p.y * 2.6f + 1.6f * strati(p * 0.6f, 3, 31) + 50.f, 1.f) - 0.5f);
		r += 0.11f * strati(p * 1.4f, 7, 21) - 0.05f * std::max(vene, 0.f) - 0.035f * gradino(0.09f, 0.0f, falda) + 0.012f * strati(p * 14.f, 4, 41);
		p = d * r;
		return V3{ p.x * 1.25f, p.y * 0.8f, p.z };
	};
	const V3 asse[6][3] = { { { 1, 0, 0 }, { 0, 0, -1 }, { 0, 1, 0 } }, { { -1, 0, 0 }, { 0, 0, 1 }, { 0, 1, 0 } }, { { 0, 1, 0 }, { 1, 0, 0 }, { 0, 0, -1 } },
		{ { 0, -1, 0 }, { 1, 0, 0 }, { 0, 0, 1 } }, { { 0, 0, 1 }, { 1, 0, 0 }, { 0, 1, 0 } }, { { 0, 0, -1 }, { -1, 0, 0 }, { 0, 1, 0 } } };
	for (int k = 0; k < 6; k++)
		griglia(f, n, n, k, [&](int i, int j) {
			// coordinate intere simmetriche: lo stesso punto del bordo dà gli stessi bit da entrambe le facce
			auto c = [&](int t) { int q = 2 * t - n; float a = std::tan(0.785398163f * std::abs(q) / n); if (std::abs(q) == n) a = 1; return q < 0 ? -a : a; };
			V3 d = asse[k][0] + asse[k][1] * c(i) + asse[k][2] * c(j);
			return superficie(norm(d));
		});
	normali(f, true);
	return f;
}

inline Forma trave(int passi) { // passi = celle lungo i 5 m
	Forma f;
	const float L = 5, W = 0.44f, H = 0.36f;
	int nx = passi, nw = std::max(4, int(passi * W / L)), nh = std::max(4, int(passi * H / L));
	auto intaglio = [&](float s, float t, float larg, int faccia) { // s lungo, t attraverso (0..larg)
		float bordo = std::min({ t, larg - t, s, L - s }), m = gradino(0.0f, 0.02f, bordo), dentro = gradino(0.035f, 0.05f, bordo);
		float c = (t - larg / 2) / (larg / 2 - 0.05f), alto = 0;
		for (int k = 0; k < 3; k++) { // treccia a tre capi con sopra/sotto
			float a = s * 9.f + k * 2.0943951f, y = 0.72f * std::sin(a), sopra = 0.5f + 0.5f * std::cos(2 * a);
			float r = (c - y) / (0.26f * std::sqrt(1 + 1.2f * std::cos(a) * std::cos(a)));
			if (std::fabs(r) < 1)
				alto = std::max(alto, std::sqrt(1 - r * r) * (0.55f + 0.45f * sopra) - 0.10f * std::pow(std::fabs(std::sin(r * 7.f)), 6.f));
		}
		V3 p{ s, t + faccia * 3.f, faccia * 1.3f };
		float fibra = strati({ p.x * 5, p.y * 95, p.z }, 3, 61) * 0.0016f + strati({ p.x * 30, p.y * 30, p.z }, 3, 71) * 0.0010f;
		return m * (fibra + 0.0015f) - dentro * 0.022f * (1 - alto);
	};
	auto su = [&](int i, int n, float l) { return i == n ? l : l * i / n; };
	auto lato = [&](int isola, int nt, float larg, V3 o, V3 dt, V3 n) {
		griglia(f, nx, nt, isola, [&](int i, int j) {
			float s = su(i, nx, L), t = su(j, nt, larg);
			bool orlo = i == 0 || j == 0 || i == nx || j == nt;
			V3 p{ s, o.y + dt.y * t, o.z + dt.z * t };
			if (j == nt) { p.y = dt.y > 0 ? H : (dt.y < 0 ? 0 : o.y); p.z = dt.z > 0 ? W : (dt.z < 0 ? 0 : o.z); }
			return orlo ? p : p + n * intaglio(s, t, larg, isola);
		});
	};
	// le coordinate trasversali sono generate dallo stesso indice crescente su facce adiacenti
	lato(0, nh, H, { 0, 0, W }, { 0, 1, 0 }, { 0, 0, 1 });
	lato(2, nw, W, { 0, 0, 0 }, { 0, 0, 1 }, { 0, -1, 0 });
	size_t primo = f.idx.size();
	lato(1, nh, H, { 0, 0, 0 }, { 0, 1, 0 }, { 0, 0, -1 });
	lato(4, nw, W, { 0, H, 0 }, { 0, 0, 1 }, { 0, 1, 0 });
	for (size_t i = primo; i < f.idx.size(); i += 3) std::swap(f.idx[i], f.idx[i + 1]); // facce opposte: verso invertito
	for (int e = 0; e < 2; e++) {
		size_t da = f.idx.size();
		griglia(f, nw, nh, e ? 5 : 3, [&](int i, int j) {
			bool orlo = i == 0 || j == 0 || i == nw || j == nh;
			float z = su(i, nw, W), y = su(j, nh, H), anelli = 0;
			if (!orlo) anelli = 0.003f * std::sin(160 * std::hypot(z - 0.2f, y - 0.15f) + 3 * rumore({ z * 9, y * 9, float(e) }, 81)) * gradino(0, 0.02f, std::min({ z, W - z, y, H - y }));
			return V3{ (e ? L : 0) + anelli, y, z };
		});
		if (e) for (size_t i = da; i < f.idx.size(); i += 3) std::swap(f.idx[i], f.idx[i + 1]);
	}
	normali(f, false);
	return f;
}
