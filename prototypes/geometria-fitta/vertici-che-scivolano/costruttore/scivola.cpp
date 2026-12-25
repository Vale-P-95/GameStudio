// Costruttore dei "vertici che scivolano".
//   scivola roccia|trave|sasso <uscita> [celle]
// Una sola semplificazione continua (meshoptimizer, quadriche accumulate dalla mesh densa) viene fotografata a
// soglie d'errore crescenti: ogni fotografia è un livello. Di ogni collasso si tiene la mappa vertice -> vertice,
// quindi scivolando al 100% il livello n coincide triangolo per triangolo col livello n+1.
// I pezzi spaziali sono solo un'etichetta sui triangoli densi, ereditata dai livelli successivi: i bordi fra
// pezzi non vengono bloccati, e non si crepano perché la posizione dipende solo dal vertice e dalla distanza.
#include <cassert>
#include <cstdio>
#include <cstring>
#include <functional>
#include <map>
#include <random>
#include <set>

static std::function<void(const unsigned *, size_t)> aggancio_passata;
static std::function<bool(float &)> aggancio_livello;
#include SIMPLIFIER // copia di simplifier.cpp con i due agganci (vedi costruisci.sh)

#include "forme.h"
#include <array>

// ---- Manopole -------------------------------------------------------------------------------------------
static const float K_MIN = 1100; // pixel per metro a un metro garantiti (1440p, 60 gradi verticali, soglia 1 px = 1247)
static const float PASSO_LIVELLI = 1.7f; // rapporto minimo fra le distanze di scambio di due livelli
static const float FASCIA = 0.30f; // larghezza minima dello scivolamento, in frazione della distanza
static const float FASCIA_MASSIMA = 0.45f; // come l'uniform `fascia` dello shader
static const float FINE = 0.995f; // lo scivolamento finisce appena prima dello scambio
static const int PEZZO_MIN = 3000; // sotto questi triangoli un pezzo non si divide più
static const int TRI_MIN = 150; // sotto questi triangoli la catena finisce
static const int GIRI = 6; // tentativi per far quadrare fasce e diametri dei pezzi
static const int TRI_PER_PEZZO = 450; // quando i pezzi scendono qui sotto passa la mano alla mesh unica
struct Ricetta { float chiave1, diametro, peso_normale; unsigned regolare; }; // errore del primo livello (m), diametro pezzi (m), metri per unità di normale
// ----------------------------------------------------------------------------------------------------------
static const int MAI = 7; // passo di morte 0..6; 7 = il vertice resta fino all'ultimo livello

struct Q { uint16_t v[3]; };
struct Vert { Q q; uint16_t uv[2]; uint16_t n[2]; }; // n su 12 bit ottaedrici
using Tri = std::array<unsigned, 3>;

static void oct12(V3 n, uint16_t o[2]) {
	n = n * (1 / (std::fabs(n.x) + std::fabs(n.y) + std::fabs(n.z)));
	float x = n.x, y = n.y;
	if (n.z < 0) { x = (1 - std::fabs(n.y)) * (n.x >= 0 ? 1 : -1); y = (1 - std::fabs(n.x)) * (n.y >= 0 ? 1 : -1); }
	o[0] = uint16_t(std::lround((x * .5f + .5f) * 4095)); o[1] = uint16_t(std::lround((y * .5f + .5f) * 4095));
}
static V3 da_oct12(const uint16_t o[2]) {
	V3 n{ o[0] / 4095.f * 2 - 1, o[1] / 4095.f * 2 - 1, 0 };
	n.z = 1 - std::fabs(n.x) - std::fabs(n.y);
	float t = std::max(-n.z, 0.f);
	n.x += n.x >= 0 ? -t : t; n.y += n.y >= 0 ? -t : t;
	return norm(n);
}
// Asse e angolo come RenderingServer._get_axis_angle (formato compresso di Godot), con la tangente arbitraria di Godot.
static void asse_angolo(V3 n, uint16_t asse[2], uint16_t &ang) {
	V3 t = norm(cross(V3{ n.z, -n.x, n.y }, n)), b = norm(cross(n, t));
	// lo shader vuole tangente, binormale, normale = righe della rotazione(asse, angolo)
	float c = std::clamp((t.x + b.y + n.z - 1) / 2, -1.f, 1.f), a = std::acos(c);
	V3 x{ n.y - b.z, t.z - n.x, b.x - t.y };
	if (len(x) < 1e-4f) { // angolo 0 o pi
		if (c > 0) x = { 0, 0, 1 };
		else { V3 d{ (t.x + 1) / 2, (b.y + 1) / 2, (n.z + 1) / 2 };
			x = d.x > d.y && d.x > d.z ? V3{ d.x, (t.y + b.x) / 4, (t.z + n.x) / 4 } : d.y > d.z ? V3{ (t.y + b.x) / 4, d.y, (b.z + n.y) / 4 } : V3{ (t.z + n.x) / 4, (b.z + n.y) / 4, d.z }; }
	}
	x = norm(x);
	V3 m = x * (1 / (std::fabs(x.x) + std::fabs(x.y) + std::fabs(x.z)));
	float ox = m.x, oy = m.y;
	if (m.z < 0) { ox = (1 - std::fabs(m.y)) * (m.x >= 0 ? 1 : -1); oy = (1 - std::fabs(m.x)) * (m.y >= 0 ? 1 : -1); }
	asse[0] = uint16_t(std::lround((ox * .5f + .5f) * 65535)); asse[1] = uint16_t(std::lround((oy * .5f + .5f) * 65535));
	if (asse[0] == 0 && asse[1] == 65535) asse[0] = 65535;
	ang = uint16_t(std::lround(std::clamp(a / 3.14159265f * .5f + .5f, 0.500008f, 1.f) * 65535));
}

struct Scatola {
	V3 a{ 1e9, 1e9, 1e9 }, b{ -1e9, -1e9, -1e9 };
	void metti(V3 p) { a = { std::min(a.x, p.x), std::min(a.y, p.y), std::min(a.z, p.z) }; b = { std::max(b.x, p.x), std::max(b.y, p.y), std::max(b.z, p.z) }; }
	float diag() const { return len(b - a); }
	float distanza(V3 c) const { return len(V3{ std::max({ 0.f, a.x - c.x, c.x - b.x }), std::max({ 0.f, a.y - c.y, c.y - b.y }), std::max({ 0.f, a.z - c.z, c.z - b.z }) }); }
};

int main(int argc, char **argv) {
	if (argc < 3) return puts("scivola roccia|trave|sasso uscita [celle]"), 1;
	std::string nome = argv[1];
	int celle = argc > 3 ? atoi(argv[3]) : 0;
	// "sasso" = roccia da 1,2 m in un pezzo solo, per molte copie con un MultiMesh per livello.
	Forma f = nome == "trave" ? trave(celle ? celle : 1500) : roccia(celle ? celle : nome == "roccia" ? 360 : 110);
	if (nome == "sasso") for (V3 &p : f.pos) p = p * 0.2f;
	Ricetta r = nome == "roccia" ? Ricetta{ 0.0015f, 1.3f, 0.02f, 0 } : nome == "trave" ? Ricetta{ 0.0008f, 0.75f, 0.01f, meshopt_SimplifyRegularizeLight /* niente schegge lunghe: pezzi compatti */ } : Ricetta{ 0.0010f, 99.f, 0.01f, 0 };
	double vol = 0;
	for (size_t i = 0; i < f.idx.size(); i += 3) vol += dot(f.pos[f.idx[i]], cross(f.pos[f.idx[i + 1]], f.pos[f.idx[i + 2]]));
	if (vol < 0) return puts("ERRORE: forma rovesciata"), 1;

	// Quantizza PRIMA di semplificare: tutti i livelli e tutti i pezzi vivono sulla stessa griglia a 16 bit.
	const size_t nv = f.pos.size();
	Scatola tutto;
	for (V3 p : f.pos) tutto.metti(p);
	V3 orig = tutto.a, lato = tutto.b - tutto.a, passo = lato * (1 / 65535.f);
	std::vector<Vert> vv(nv);
	std::vector<float> attr(nv * 3);
	auto dec = [&](Q q) { return V3{ orig.x + q.v[0] * passo.x, orig.y + q.v[1] * passo.y, orig.z + q.v[2] * passo.z }; };
	for (size_t i = 0; i < nv; i++) {
		V3 p = f.pos[i] - orig;
		vv[i].q = { { uint16_t(std::lround(p.x / passo.x)), uint16_t(std::lround(p.y / passo.y)), uint16_t(std::lround(p.z / passo.z)) } };
		for (int k = 0; k < 2; k++) vv[i].uv[k] = uint16_t(std::lround(f.uv[i * 2 + k] * 65535));
		oct12(f.nor[i], vv[i].n);
		f.pos[i] = dec(vv[i].q);
		V3 n = da_oct12(vv[i].n);
		memcpy(&attr[i * 3], &n, 12);
	}

	// Pezzi: divisione a metà lungo l'asse più lungo dei baricentri.
	const size_t nt = f.idx.size() / 3;
	std::vector<Tri> tri(nt);
	std::vector<int> pezzo(nt);
	memcpy(tri.data(), f.idx.data(), nt * 12);
	int np = 0;
	{
		std::vector<unsigned> ord(nt);
		for (size_t i = 0; i < nt; i++) ord[i] = unsigned(i);
		std::function<void(size_t, size_t)> dividi = [&](size_t a, size_t b) {
			Scatola s;
			for (size_t i = a; i < b; i++) for (unsigned v : tri[ord[i]]) s.metti(f.pos[v]);
			if (s.diag() <= r.diametro || b - a < 2 * PEZZO_MIN) { for (size_t i = a; i < b; i++) pezzo[ord[i]] = np; np++; return; }
			V3 d = s.b - s.a;
			auto chiave = [&](unsigned t) { V3 c = f.pos[tri[t][0]] + f.pos[tri[t][1]] + f.pos[tri[t][2]]; return d.x >= d.y && d.x >= d.z ? c.x : d.y >= d.z ? c.y : c.z; };
			size_t m = (a + b) / 2;
			std::nth_element(ord.begin() + a, ord.begin() + m, ord.begin() + b, [&](unsigned x, unsigned y) { return chiave(x) < chiave(y); });
			dividi(a, m); dividi(m, b);
		};
		dividi(0, nt);
	}

	std::vector<float> chiave, diam, stima(MAI + 2, std::min(r.diametro * 1.35f, tutto.diag()));
	std::vector<uint8_t> morte;
	std::vector<unsigned> meta;
	struct Insieme { int da, a; std::vector<std::vector<unsigned>> idx; std::vector<unsigned> vert; Scatola box; };
	std::vector<Insieme> ins;
	std::vector<double> invocazioni, tri_liv;
	size_t incoerenti = 0, capovolti = 0, vivi_tri = 0, byte_v = 0, byte_i = 0, byte_uniti = 0;
	int salto = -1, nl = 0; // salto = livello da cui subentra la mesh unica
	bool vincolo = false;
	std::vector<std::vector<Tri>> liv_finali;
	for (int giro = 0; giro < GIRI && !vincolo; giro++) {
	// Semplificazione a tappe. chiave[k] = errore (m) del livello k; distanza di scambio = K * scala * chiave[k].
	chiave = { 0, r.chiave1 }; morte.assign(nv, MAI);
	std::vector<std::vector<Tri>> liv{ tri };
	std::vector<std::vector<int>> livp{ pezzo };
	std::vector<std::vector<unsigned>> mete; // mete[n][v] = vertice del livello n+1 in cui finisce v
	std::vector<unsigned> mappa(nv);
	for (size_t i = 0; i < nv; i++) mappa[i] = unsigned(i);
	salto = -1;
	const float diag_tutto = np > 1 ? tutto.diag() : 0;
	auto fotografa = [&] {
		std::vector<Tri> t; std::vector<int> p;
		for (size_t i = 0; i < liv.back().size(); i++) {
			Tri a = liv.back()[i];
			for (unsigned &v : a) v = mappa[v];
			auto uguali = [&](unsigned x, unsigned y) { return !memcmp(&vv[x].q, &vv[y].q, 6); };
			if (uguali(a[0], a[1]) || uguali(a[1], a[2]) || uguali(a[0], a[2])) continue;
			t.push_back(a); p.push_back(livp.back()[i]);
		}
		if (t.size() > liv.back().size() * 0.93) return false; // troppo poco guadagno: la catena finisce
		mete.push_back(mappa); liv.push_back(t); livp.push_back(p);
		for (size_t i = 0; i < nv; i++) mappa[i] = unsigned(i);
		return true;
	};
	bool finita = false;
	aggancio_passata = [&](const unsigned *remap, size_t n) { assert(n == nv); for (unsigned &m : mappa) m = remap[m]; };
	aggancio_livello = [&](float &err) {
		if (!fotografa() || liv.size() > size_t(MAI)) { finita = true; return false; }
		size_t k = liv.size() - 1; // livello appena scattato
		if (salto < 0 && np > 1 && liv[k].size() < size_t(np) * TRI_PER_PEZZO) salto = int(k);
		if (liv[k].size() < size_t(TRI_MIN)) { finita = true; return false; }
		float d = salto >= 0 ? diag_tutto : stima[k];
		err = std::max(chiave[k] * PASSO_LIVELLI, (chiave[k] + d / K_MIN) * (1 + FASCIA));
		chiave.push_back(err);
		return true;
	};
	std::vector<unsigned> uscita(f.idx.size());
	float pesi[3] = { r.peso_normale, r.peso_normale, r.peso_normale }, scala = meshopt_simplifyScale(&f.pos[0].x, nv, 12);
	for (float &p : pesi) p /= scala; // assoluto in metri
	meshopt_simplifyWithAttributes(uscita.data(), f.idx.data(), f.idx.size(), &f.pos[0].x, nv, 12, attr.data(), 12, pesi, 3, nullptr, 0, r.chiave1, meshopt_SimplifyErrorAbsolute | r.regolare, nullptr);
	if (!finita) fotografa();
	nl = int(liv.size());
	chiave.resize(nl); diam.assign(nl, 0);
	if (np > 1 && salto < 0) salto = nl - 1;

	// Passo di morte e meta di ogni vertice.
	meta.resize(nv);
	for (size_t i = 0; i < nv; i++) meta[i] = unsigned(i);
	incoerenti = capovolti = vivi_tri = 0;
	for (int n = 0; n + 1 < nl; n++) {
		std::map<std::array<uint16_t, 3>, unsigned> per_pos;
		for (const Tri &t : liv[n]) for (unsigned v : t) {
			if (mete[n][v] != v) { morte[v] = uint8_t(n); meta[v] = mete[n][v]; }
			std::array<uint16_t, 3> k; memcpy(&k, &vv[v].q, 6);
			unsigned g = per_pos.try_emplace(k, mete[n][v]).first->second;
			incoerenti += memcmp(&vv[g].q, &vv[mete[n][v]].q, 6) != 0; // copie della stessa cucitura con mete diverse
		}
		for (const Tri &t : liv[n]) { // triangoli rovesciati a metà strada
			V3 p[3], m[3];
			for (int k = 0; k < 3; k++) { p[k] = f.pos[t[k]]; m[k] = (p[k] + f.pos[mete[n][t[k]]]) * .5f; }
			vivi_tri++; capovolti += dot(cross(p[1] - p[0], p[2] - p[0]), cross(m[1] - m[0], m[2] - m[0])) < 0;
		}
	}

	// Insiemi disegnati: i pezzi con i livelli 0..salto, più la mesh unica con salto..ultimo.
	ins.assign(np + (np > 1 ? 1 : 0), {});
	int ultimo_pezzo = np > 1 ? salto : nl - 1;
	for (int i = 0; i < np; i++) ins[i].da = 0, ins[i].a = ultimo_pezzo;
	if (np > 1) ins[np].da = salto, ins[np].a = nl - 1;
	for (Insieme &s : ins) s.idx.resize(s.a - s.da + 1);
	for (int n = 0; n < nl; n++) for (size_t i = 0; i < liv[n].size(); i++) {
		if (n <= ultimo_pezzo) { auto &d = ins[livp[n][i]].idx[n]; d.insert(d.end(), liv[n][i].begin(), liv[n][i].end()); }
		if (np > 1 && n >= salto) { auto &d = ins[np].idx[n - salto]; d.insert(d.end(), liv[n][i].begin(), liv[n][i].end()); }
	}
	byte_v = byte_i = byte_uniti = 0; invocazioni.assign(nl, 0); tri_liv.assign(nl, 0);
	for (size_t s = 0; s < ins.size(); s++) {
		Insieme &I = ins[s];
		std::vector<unsigned> uso(nv, ~0u);
		for (auto &d : I.idx) for (unsigned v : d) if (uso[v] == ~0u) { uso[v] = unsigned(I.vert.size()); I.vert.push_back(v); I.box.metti(f.pos[v]); I.box.metti(f.pos[meta[v]]); }
		for (auto &d : I.idx) {
			for (unsigned &v : d) v = uso[v];
			if (!d.empty()) meshopt_optimizeVertexCache(d.data(), d.data(), d.size(), I.vert.size());
		}
		// Ordine dei vertici: prima chi vive più a lungo, poi per primo uso. Un livello legge solo un prefisso.
		std::vector<unsigned> ord, nuovo(I.vert.size(), ~0u);
		for (int n = int(I.idx.size()) - 1; n >= 0; n--) for (unsigned v : I.idx[n]) if (nuovo[v] == ~0u) { nuovo[v] = unsigned(ord.size()); ord.push_back(I.vert[v]); }
		I.vert = ord;
		for (size_t n = 0; n < I.idx.size(); n++) {
			auto &d = I.idx[n];
			for (unsigned &v : d) v = nuovo[v];
			if (d.empty()) continue;
			auto c = meshopt_analyzeVertexCache(d.data(), d.size(), I.vert.size(), 32, 32, 32);
			{ invocazioni[n + I.da] += c.vertices_transformed; tri_liv[n + I.da] += d.size() / 3; }
		}
		// diametro del passo k: il vertice del livello k-1 più lontano da un punto qualsiasi della scatola del pezzo
		for (int k = I.da + 1; k <= I.a + 1 && k < nl; k++) for (unsigned i : I.idx[k - 1 - I.da]) {
			V3 p = f.pos[I.vert[i]];
			diam[k] = std::max(diam[k], len(V3{ std::max(p.x - I.box.a.x, I.box.b.x - p.x), std::max(p.y - I.box.a.y, I.box.b.y - p.y), std::max(p.z - I.box.a.z, I.box.b.z - p.z) }));
		}
		size_t bi = 0; for (auto &d : I.idx) bi += d.size() * (I.vert.size() <= 65536 ? 2 : 4);
		byte_v += I.vert.size() * 32; byte_i += bi;
		if (np > 1 && s == size_t(np)) byte_uniti = I.vert.size() * 32 + bi;
	}
	if (np > 1) for (int k = salto; k < nl; k++) diam[k] = std::max(diam[k], diag_tutto);
	vincolo = true; // inizio scivolamento k+1 deve stare oltre lo scambio k + diametro, e prima della propria fine
	for (int k = 1; k + 1 < nl; k++) vincolo &= chiave[k] + diam[k] / K_MIN < 0.95f * chiave[k + 1];

	for (int k = 1; k < nl; k++) stima[k] = std::max(stima[k], diam[k] * 1.02f);
	liv_finali = liv;
	}
	const auto &liv = liv_finali;

	// ---- Prove ------------------------------------------------------------------------------------------
	// Riproduce la scelta di Godot (scatola di ogni pezzo) e lo shader, poi salda per posizione: in una superficie
	// chiusa ogni spigolo orientato deve comparire tante volte quanto il suo opposto.
	auto crepe = [&](V3 cam, float K, bool scivola, int &livelli) {
		std::map<std::array<float, 3>, int> id; std::map<std::pair<int, int>, int> sp;
		std::vector<int> visto(nv, -1); std::set<int> usati;
		auto punto = [&](unsigned v) {
			if (visto[v] >= 0) return visto[v];
			V3 p = f.pos[v];
			if (scivola && morte[v] != MAI) {
				int k = morte[v]; float d = len(p - cam) / K, b = chiave[k + 1] * FINE, a = std::max(k ? chiave[k] + diam[k] / K : 0, b * (1 - FASCIA_MASSIMA));
				float t = std::clamp((d - a) / (b - a), 0.f, 1.f);
				if (t >= 1) p = f.pos[meta[v]]; else if (t > 0) p = p + (f.pos[meta[v]] - p) * t;
			}
			return visto[v] = id.try_emplace({ p.x, p.y, p.z }, int(id.size())).first->second;
		};
		for (int s = 0; s < np; s++) {
			float d = ins[s].box.distanza(cam) / K; int n = 0;
			while (n + 1 <= ins[s].a && chiave[n + 1] <= d) n++;
			usati.insert(n);
			auto &x = ins[s].idx[n];
			for (size_t i = 0; i < x.size(); i += 3) {
				int a[3]; for (int k = 0; k < 3; k++) a[k] = punto(ins[s].vert[x[i + k]]);
				if (a[0] == a[1] || a[1] == a[2] || a[0] == a[2]) continue;
				for (int k = 0; k < 3; k++) { int u = a[k], w = a[(k + 1) % 3]; sp[{ std::min(u, w), std::max(u, w) }] += u < w ? 1 : -1; }
			}
		}
		livelli = std::max(livelli, int(usati.size()));
		size_t aperti = 0; for (auto &e : sp) aperti += e.second != 0;
		return aperti;
	};
	std::mt19937 g(7); std::uniform_real_distribution<float> U(-1, 1);
	size_t tot = 0, tot_senza = 0; int prove = argc > 4 ? atoi(argv[4]) : 40, misti = 0, dummy = 0;
	V3 centro = (tutto.a + tutto.b) * .5f;
	for (int i = 0; i < prove; i++) {
		V3 cam = centro + norm({ U(g), U(g), U(g) }) * (tutto.diag() * (0.2f + 1.3f * std::fabs(U(g))));
		float K = i & 1 ? K_MIN : 1247;
		tot += crepe(cam, K, true, misti); tot_senza += crepe(cam, K, false, dummy);
	}

	// ---- Scrittura --------------------------------------------------------------------------------------
	std::string dir = argv[2];
	FILE *bin = fopen((dir + "/" + nome + ".bin").c_str(), "wb"), *js = fopen((dir + "/" + nome + ".json").c_str(), "wb");
	if (!bin || !js) return puts("ERRORE: uscita"), 1;
	auto scrivi = [&](const void *p, size_t n) { long o = ftell(bin); fwrite(p, 1, n, bin); return o; };
	fprintf(js, "{\"nome\":\"%s\",\"origine\":[%.9g,%.9g,%.9g],\"lato\":[%.9g,%.9g,%.9g],\"salto\":%d,\"k_min\":%g,\"fine\":%g,\"chiave\":[", nome.c_str(), orig.x, orig.y, orig.z, lato.x, lato.y, lato.z, np > 1 ? salto : -1, K_MIN, FINE);
	for (int k = 0; k < nl; k++) fprintf(js, "%s%.9g", k ? "," : "", chiave[k]);
	fprintf(js, "],\"diametro\":[");
	for (int k = 0; k < nl; k++) fprintf(js, "%s%.9g", k ? "," : "", diam[k]);
	fprintf(js, "],\"insiemi\":[");
	for (size_t s = 0; s < ins.size(); s++) {
		Insieme &I = ins[s]; size_t n = I.vert.size();
		std::vector<uint8_t> vd(n * 12), ad(n * 20);
		for (size_t i = 0; i < n; i++) {
			unsigned v = I.vert[i]; const Vert &o = vv[v], &m = vv[meta[v]];
			uint16_t asse[2], w[4] = { o.q.v[0], o.q.v[1], o.q.v[2], 0 };
			asse_angolo(da_oct12(o.n), asse, w[3]);
			memcpy(&vd[i * 8], w, 8); memcpy(&vd[n * 8 + i * 4], asse, 4);
			// CUSTOM0 (3 float interi esatti, 24 bit + segno): posizione 3x16, normale 2x12, morte nei 3 segni.
			// Il +1 evita lo zero negativo. CUSTOM1 (4 byte): uv 2x16.
			uint32_t b[3] = { m.q.v[0] | (m.n[0] & 255u) << 16, m.q.v[1] | (m.n[1] & 255u) << 16, m.q.v[2] | uint32_t(m.n[0] >> 8) << 16 | uint32_t(m.n[1] >> 8) << 20 };
			float c0[3]; for (int k = 0; k < 3; k++) c0[k] = float(b[k] + 1) * ((morte[v] >> k & 1) ? -1.f : 1.f);
			memcpy(&ad[i * 20], o.uv, 4); memcpy(&ad[i * 20 + 4], c0, 12); memcpy(&ad[i * 20 + 16], m.uv, 4);
		}
		long ov = scrivi(vd.data(), vd.size()), oa = scrivi(ad.data(), ad.size());
		fprintf(js, "%s{\"da\":%d,\"n\":%zu,\"box\":[%.9g,%.9g,%.9g,%.9g,%.9g,%.9g],\"v\":%ld,\"a\":%ld,\"livelli\":[", s ? "," : "", I.da, n, I.box.a.x, I.box.a.y, I.box.a.z, I.box.b.x - I.box.a.x, I.box.b.y - I.box.a.y, I.box.b.z - I.box.a.z, ov, oa);
		for (size_t l = 0; l < I.idx.size(); l++) {
			auto d = I.idx[l];
			for (size_t i = 0; i < d.size(); i += 3) std::swap(d[i], d[i + 1]); // Godot: fronte in senso orario
			unsigned massimo = 0; for (unsigned v : d) massimo = std::max(massimo, v);
			long oi;
			if (n <= 65536) { std::vector<uint16_t> c(d.begin(), d.end()); oi = scrivi(c.data(), c.size() * 2); } else oi = scrivi(d.data(), d.size() * 4);
			fprintf(js, "%s[%ld,%zu,%u]", l ? "," : "", oi, d.size(), d.empty() ? 0 : massimo + 1);
		}
		fprintf(js, "]}");
		while (ftell(bin) % 4) fputc(0, bin);
	}
	fprintf(js, "]}\n"); fclose(js); fclose(bin);

	printf("== %s: %zu triangoli, %zu vertici, %d pezzi (diametro %.2f m, al salto %.2f), mesh unica dal livello %d\n", nome.c_str(), nt, nv, np, diam[1], diam[std::max(1, np > 1 ? salto - 1 : 1)], np > 1 ? salto : -1);
	for (int n = 0; n < nl; n++) printf("  L%d %8zu tri  errore %6.2f mm  si comincia a scivolare a %6.2f m, scambio a %6.2f m (1440p)  vertici elaborati/tri %.2f\n", n, liv[n].size(), chiave[n] * 1000, n ? std::max(n > 1 ? chiave[n - 1] * 1247 + diam[n - 1] : 0, chiave[n] * 1247 * (1 - FASCIA_MASSIMA)) : 0, chiave[n] * 1247, invocazioni[n] / tri_liv[n]);
	printf("  byte: vertici %.1f MB, indici %.1f MB (di cui mesh unica %.2f MB) = %.1f byte/triangolo denso; senza scivolamento %.1f\n", byte_v / 1e6, byte_i / 1e6, byte_uniti / 1e6, double(byte_v + byte_i) / nt, double(byte_v / 2 + byte_i) / nt);
	printf("  vincolo fasce %s; mete incoerenti sulle cuciture %zu; triangoli rovesciati a metà strada %.3f%%\n", vincolo ? "ok" : "VIOLATO", incoerenti, 100. * capovolti / vivi_tri);
	printf("  crepe: %zu spigoli aperti in %d camere (fino a %d livelli insieme); controllo senza scivolamento: %zu\n", tot, prove, misti, tot_senza);
	return vincolo && !incoerenti && !tot ? 0 : 2;
}
