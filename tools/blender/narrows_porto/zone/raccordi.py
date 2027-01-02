"""I raccordi del terreno: chiudono i vuoti fra un foglio e l'altro, da cui si vedevano il mare e il cielo.

    godot --headless --path . res://tools/godot/harbour_surfaces.tscn -- CARTELLA     (che cosa si disegna)
    python3 raccordi.py CARTELLA                                                       (trimesh embreex manifold3d scipy; niente Blender)

Ogni pezzo finito (prato, pavimento, rupe) e' un foglio a se', che finisce dove finisce la sua forma grigia; dietro non c'e' niente.
Qui si aggiunge solo cio' che manca, nei punti trovati con tools/godot/harbour_surfaces.tscn e vuoti.py, in cinque modi:

- LEMBI: l'orlo vero di un foglio continua in giu' (il piede della rupe sott'acqua, i fronti della cava sotto il pavimento);
- FASCE: un prato arriva fin sotto il muro o la rupe accanto; lungo lo scivolo della cava un piede di roccia copre l'orlo dentellato della parete;
- FONDI: dietro una fessura sta la pelle della forma grigia, ritirata di qualche decimetro: si vede una crepa nella roccia, non il mare;
- SPECCHI: dove una parete scolpita si ferma prima della fine, i suoi ultimi metri si ripetono rovesciati: stessa roccia, stesso orlo;
- MENSOLE: sotto una rupe che sporge nel vuoto con il fondo piatto, la roccia torna verso la parete di sotto.

Tutto sta dentro le forme grigie che fermano Wren, quindi nessun passaggio cambia. Scrive raccordi.glb. Si rilancia dopo ogni modifica a
prati, rupi, muri o piani; poi si ripete la misura di vuoti.py.
"""
import json
import struct
import sys
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh
from scipy.spatial import cKDTree

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import vuoti

USCITA = vuoti.RADICE / "assets/art/environments/narrows_porto/raccordi.glb"
AMBIENTI = vuoti.RADICE / "assets/art/environments"
# nome, angoli della zona (x, quota, z)
FONDI = (
    ("orti_ponente", (29.4, 9.0, -43.0), (33.5, 18.9, -18.0)),
    ("orti_mare", (30.0, 9.0, -21.5), (41.5, 18.9, -18.0)),
    ("vicolo_locanda", (24.0, 22.2, -69.5), (31.0, 33.6, -54.5)),
    ("veleria_angolo", (3.0, 0.0, -51.0), (8.0, 22.5, -46.5)),
    ("promontorio_levante", (-10.5, -0.5, -62.5), (-7.6, 9.0, -44.5)),
    ("piazzale", (38.0, -1.0, -19.0), (47.0, 7.5, 0.0)),
)
RITIRO = 0.05  # la pelle parte appena dentro la forma grigia (m)
# nome, materiale, orlo interno da un capo all'altro (x, quota, z), di quanto si allarga (dx, dz), quote dell'altro orlo ai due capi, verso
ALTO, SUD, PONENTE, PIEDE = (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0.57, 0.70, 0.41)
FASCE = (
    ("prato_orti_ponente", "prato", ((30.75, 18.99, -42.3), (30.75, 18.99, -19.0)), (-0.62, 0.0), (18.96, 18.96), ALTO),
    ("prato_orti_mare", "prato", ((30.2, 18.99, -19.55), (41.4, 18.99, -19.55)), (0.0, 0.72), (18.96, 18.96), ALTO),
    ("prato_vicolo", "prato", ((26.9, 23.01, -69.8), (26.9, 23.01, -56.2)), (2.6, 0.0), (23.05, 23.05), ALTO),
    ("vicolo_in_fondo", "rupe_fondo", ((26.2, 22.4, -68.7), (31.0, 22.4, -68.7)), (0.0, 0.0), (27.5, 27.5), SUD),
    ("vicolo_di_lato", "rupe_fondo", ((30.6, 22.4, -69.0), (30.6, 22.4, -63.5)), (0.0, 0.0), (28.0, 28.0), PONENTE),
    ("terra_orti_ponente", "rupe_fondo", ((30.6, 17.6, -42.4), (30.6, 17.6, -19.0)), (0.0, 0.0), (18.99, 18.99), PONENTE),
    ("terra_orti_mare", "rupe_fondo", ((30.2, 17.6, -19.35), (41.4, 17.6, -19.35)), (0.0, 0.0), (18.99, 18.99), SUD),
    ("prato_dietro_locanda", "prato", ((1.4, 23.01, -65.9), (27.1, 23.01, -65.9)), (0.0, -1.5), (22.97, 22.97), ALTO),
    ("accanto_al_piazzale", "rupe_fondo", ((43.2, 3.43, -8.4), (43.2, 3.43, -3.4)), (1.25, 0.0), (3.6, 2.1), ALTO),
    ("accanto_alla_rimessa", "rupe_fondo", ((39.1, 7.2, -13.6), (39.1, 6.5, -10.3)), (1.3, 0.0), (7.45, 6.5), ALTO),
    ("angolo_testa_cava", "rupe_fondo", ((56.3, 16.0, -68.9), (61.3, 16.0, -68.9)), (0.0, 0.0), (33.95, 33.95), SUD),
    ("accanto_allo_scivolo", "rupe_fondo", ((43.34, 3.42, -8.0), (56.7, 13.9, -26.75)), (0.98, 0.7), (3.4, 13.6), ALTO),
    ("piede_dello_scivolo", "cava", ((42.34, 5.1, -13.52), (53.56, 13.9, -29.27)), (-0.29, -0.21), (5.66, 14.46), PIEDE),
    ("piede_in_cima", "cava", ((53.5, 13.9, -29.18), (54.56, 13.9, -30.68)), (-0.29, -0.21), (14.46, 14.46), PIEDE),
    ("suolo_in_cima", "cava", ((53.32, 13.95, -29.16), (56.26, 13.95, -33.29)), (-1.18, -0.84), (13.95, 13.95), ALTO),
)
PASSO_FASCIA = 0.3
# nome, file, foglio, scatola dei triangoli da ripetere (da, a), z attorno a cui si rovesciano
SPECCHI = (("testa_della_cava", "narrows_riva/riva_porto.glb", "rupe_est_12", (54.0, 14.0, -66.2), (61.0, 34.1, -62.4), -66.05),)
# nome, file, foglio, angoli delle due zone di punti (sopra: la rupe che sporge; sotto: la parete), che insieme fanno la mensola
MENSOLE = (("dietro_locanda", "narrows_porto/cantina_rupe.glb", "rupe_nord_1", ((1.0, 21.4, -69.0), (3.0, 22.3, -66.3)), ((2.0, 18.6, -69.6), (3.4, 19.8, -66.3))),)
MAGLIA = 0.45  # lato dei triangoli dei fondi (m)
DAVANTI = 1.0  # una rupe scolpita sporge dal grigio fino a qui (m)
FONDO_MASSIMO = 3.2  # e rientra fino a qui: piu' dentro non e' disegno, e' un vuoto (m)
ATTORNO = 1.0  # il fondo sta dietro a tutti i fogli entro questo raggio (m)
DIETRO = 0.12  # di quanto (m)
LARGO = 0.9  # quanto il fondo continua oltre la fessura, dietro i fogli (m)


def leggi(file):
    """Nome, materiale, vertici, facce e colori di ogni foglio di un modello."""
    yield from trimesh.load(AMBIENTI / file, process=False).geometry.items()


def orli(file, inizi, scelti):
    """Gli orli aperti dei fogli, saldati fra loro, che `scelti` riconosce dai due capi: coppie di punti e verso in fuori."""
    v, f = [], []
    n = 0
    for nome, g in leggi(file):
        if nome.startswith(inizi):
            v.append(g.vertices)
            f.append(g.faces + n)
            n += len(g.vertices)
    m = trimesh.Trimesh(np.concatenate(v), np.concatenate(f), process=False)
    m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=3)
    lati, primo, quanti = np.unique(m.edges_sorted, axis=0, return_index=True, return_counts=True)
    primo = primo[quanti == 1]
    lati, facce = m.edges[primo], m.edges_face[primo]
    capi = m.vertices[lati]
    ok = scelti(capi.reshape(-1, 3)).reshape(-1, 2).all(1)
    return capi[ok], m.face_normals[facce[ok]]


def lembo(capi, normali, passi):
    """Da ogni tratto di orlo scende una striscia; `passi`: (quanto rientra, quanto scende) a ogni riga."""
    punti, dove = np.unique(capi.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    dove = dove.reshape(-1, 2)
    fuori = np.zeros_like(punti)
    for k in (0, 1):
        np.add.at(fuori, dove[:, k], normali * (1, 0, 1))
    fuori /= np.maximum(np.linalg.norm(fuori, axis=1), 1e-6)[:, None]
    righe = [punti]
    for dentro, giu in passi:
        mosso = (vuoti.onda(punti + (0, giu, 0), 0.9, 701) - 0.5) * min(giu, 0.5)
        righe.append(punti - fuori * (dentro + mosso)[:, None] - (0, giu, 0))
    v, n, f = np.concatenate(righe), len(punti), []
    for r in range(len(passi)):
        a, b = dove[:, 0] + r * n, dove[:, 1] + r * n
        f += [np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
    f = np.concatenate(f)
    verso = np.tile(normali * (1, 0, 1), (2 * len(passi), 1))
    return v, rivolte(v, f, verso)


def rivolte(v, f, verso):
    """Le facce girate dalla parte di `verso`, senza quelle schiacciate."""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    f = np.where(((n * verso).sum(1) < 0)[:, None], f[:, ::-1], f)
    return f[np.linalg.norm(n, axis=1) > 1e-6]


def fascia(linea, fuori, quote, verso):
    a, b = np.array(linea, float)
    scarto = np.array([[fuori[0], q - p[1], fuori[1]] for p, q in zip((a, b), quote)])
    quanti = int(np.linalg.norm(b - a) / PASSO_FASCIA) + 1
    larghi = max(3 if verso == PIEDE else 2, int(np.linalg.norm(scarto, axis=1).max() / PASSO_FASCIA) + 1)
    t, s = (q.ravel()[:, None] for q in np.meshgrid(np.linspace(0, 1, quanti), np.linspace(0, 1, larghi), indexing="ij"))
    v = a + (b - a) * t + (scarto[0] * (1 - t) + scarto[1] * t) * s
    mosso = {ALTO: 0.05, PIEDE: 0.3}.get(verso, 0.3)
    v += ((vuoti.onda(v, 0.8, 702) - 0.5) * mosso * np.minimum(s[:, 0] * 3, 1) - 0.02 * (s[:, 0] < 0.01))[:, None] * np.array(verso)
    if verso == PIEDE:  # spezzato come la parete: niente cordolo diritto
        v += ((vuoti.onda(v, 0.35, 704) - 0.5) * 0.22 * np.minimum(s[:, 0] * 3, 1))[:, None] * np.array(verso)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(quanti - 1), np.arange(larghi - 1), indexing="ij"))
    k = i * larghi + j
    f = np.r_[np.c_[k, k + 1, k + larghi + 1], np.c_[k, k + larghi + 1, k + larghi]]
    return v, rivolte(v, f, np.tile(verso, (len(f), 1)))


def fondo(pieno, disegno, da, a):
    """La pelle di `pieno` dentro la zona, ma solo dietro le fessure: sta sempre piu' dentro dei fogli che la incorniciano."""
    da, a = np.array(da), np.array(a)
    zona = m3.Manifold.cube(tuple(a - da)).translate(tuple(da))
    m = (pieno ^ zona).refine_to_length(MAGLIA).to_mesh()
    t = trimesh.Trimesh(np.array(m.vert_properties)[:, :3].astype(float), np.array(m.tri_verts), process=False)
    q, n = t.vertices[t.faces], t.face_normals
    taglio = ((np.abs(q - da) < 1e-3).all(1) | (np.abs(q - a) < 1e-3).all(1)).any(1)
    tieni = ~taglio & (np.abs(n[:, 1]) < 0.6)
    t = trimesh.Trimesh(t.vertices, t.faces[tieni], process=False)
    t.remove_unreferenced_vertices()
    v, n = t.vertices, t.vertex_normals
    # quanto rientra il foglio disegnato davanti a ogni punto; infinito dove manca
    quanto = disegno.primo(v + n * DAVANTI, -n)[0] - DAVANTI
    manca = quanto > FONDO_MASSIMO
    if not manca.any():
        return v, t.faces[:0]
    pieni = cKDTree(v[~manca])
    vicini = pieni.query(v, k=min(24, (~manca).sum()), distance_upper_bound=ATTORNO)
    gradini = np.r_[quanto[~manca], -np.inf][vicini[1]]
    dentro = np.maximum(gradini.max(1), 0.0) + DIETRO
    dentro = np.maximum(dentro, [dentro[k].mean() for k in cKDTree(v).query_ball_point(v, ATTORNO)])
    dentro += vuoti.onda(v * (1, 2.2, 1), 1.1, 611) * 0.22 + vuoti.onda(v, 0.45, 613) * 0.08
    serve = cKDTree(v[manca]).query(v)[0] < LARGO
    return v - n * dentro[:, None], t.faces[serve[t.faces].all(1)]


def specchio(file, foglio, da, a, piano):
    """Gli ultimi metri di una parete, rovesciati oltre il suo orlo: i punti dell'orlo restano dove sono, quindi la giunta non ha fessure."""
    g = dict(leggi(file))[foglio]
    m = trimesh.Trimesh(g.vertices, g.faces, process=False)
    m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=3)
    lati, quanti = np.unique(m.edges_sorted, axis=0, return_counts=True)
    orlo = np.zeros(len(m.vertices), bool)
    orlo[lati[quanti == 1]] = True
    orlo &= m.vertices[:, 2] < piano + 0.45
    v = m.vertices.copy()
    v[:, 2] = np.where(orlo, v[:, 2], 2 * piano - v[:, 2])
    q = m.triangles
    f = m.faces[((q > da) & (q < a)).all((1, 2))][:, ::-1]
    f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-6]
    return v, f


def mensola(file, foglio, sopra, sotto):
    """La roccia fra una rupe che sporge e la parete di sotto: l'involucro dei loro punti, spezzato a facce come il resto."""
    v = dict(leggi(file))[foglio].vertices
    punti = np.concatenate([v[((v > da) & (v < a)).all(1)] for da, a in (sopra, sotto)])
    m = trimesh.convex.convex_hull(punti)
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, MAGLIA)
    m = trimesh.Trimesh(v, f)
    dentro = vuoti.onda(m.vertices * (1, 1.8, 1), 0.7, 703) * 0.34 - 0.06
    return m.vertices - m.vertex_normals * dentro[:, None], m.faces


def sotto_acqua(p):
    return (p[:, 1] < -0.85) & (p[:, 1] > -1.7)


def piede_dei_fronti(p):
    """L'orlo basso delle pareti della cava: sul piano di lavoro e lungo lo scivolo."""
    x, y, z = p.T
    piano = (np.abs(y - 14.0) < 0.3) & (x > 52.5) & (x < 83) & (z < -25.5) & (z > -47)
    basso, alto = np.array([41.6, -9.24]), np.array([55.0, -28.0])
    lungo = np.linalg.norm(alto - basso)
    d = np.c_[x, z] - basso
    t, k = d @ (alto - basso) / lungo**2, d @ np.array([(alto - basso)[1], (basso - alto)[0]]) / lungo
    rampa = (t > -0.1) & (t < 1.2) & (np.abs(k) < 2.9) & (np.abs(y - (3.5 + 10.5 * np.clip(t, 0, 1))) < 0.5)
    return piano | rampa


def scrivi(pezzi, uscita):
    """glTF con posizioni, normali e colori: i materiali della riva si stendono da soli nel mondo. Le pietre tagliate hanno anche le UV."""
    j = {"asset": {"version": "2.0", "generator": "raccordi.py"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": []}
    dati = b""
    materiali = []
    for nome, materiale, v, n, c, f, *uv in pezzi:
        if materiale not in materiali:
            materiali.append(materiale)
            j["materials"].append({"name": materiale})
        chiavi = []
        for a, tipo, forma, meta in ((v, "<f4", "VEC3", 34962), (n, "<f4", "VEC3", 34962), (c, "u1", "VEC4", 34962), (f.reshape(-1, 1), "<u4", "SCALAR", 34963), *((u, "<f4", "VEC2", 34962) for u in uv)):
            if tipo == "u1":
                a = np.round(np.clip(a, 0, 1) * 255)
            a = np.ascontiguousarray(a, tipo)
            j["bufferViews"].append({"buffer": 0, "byteOffset": len(dati), "byteLength": a.nbytes, "target": meta})
            voce = {"bufferView": len(j["bufferViews"]) - 1, "componentType": {"<u4": 5125, "<f4": 5126, "u1": 5121}[tipo], "count": len(a), "type": forma}
            if tipo == "u1":
                voce["normalized"] = True
            if not chiavi:
                voce.update(min=a.min(0).tolist(), max=a.max(0).tolist())
            j["accessors"].append(voce)
            chiavi.append(len(j["accessors"]) - 1)
            dati += a.tobytes()
        attributi = {"POSITION": chiavi[0], "NORMAL": chiavi[1], "COLOR_0": chiavi[2], **({"TEXCOORD_0": chiavi[4]} if uv else {})}
        j["meshes"].append({"name": nome, "primitives": [{"attributes": attributi, "indices": chiavi[3], "material": materiali.index(materiale)}]})
        j["nodes"].append({"name": nome, "mesh": len(j["meshes"]) - 1})
        j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
    j["buffers"] = [{"byteLength": len(dati)}]
    testo = json.dumps(j, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    uscita.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(dati)) + struct.pack("<I4s", len(testo), b"JSON") + testo + struct.pack("<I4s", len(dati), b"BIN\0") + dati)


def colori_dei_modelli():
    """Posizione e colore dei vertici di prati e rupi: i raccordi prendono la tinta di quelli piu' vicini."""
    presi = {"prato": ([], []), "rupe_fondo": ([], []), "cava": ([], [])}
    for file in ("narrows_riva/riva_porto.glb", *(f"narrows_porto/{n}_terra.glb" for n in ("cava", "corderia", "discesa", "orti", "scaletta", "vedetta"))):
        b = (AMBIENTI / file).read_bytes()
        lungo = struct.unpack("<I", b[12:16])[0]
        j, dati = json.loads(b[20:20 + lungo]), b[28 + lungo:]

        def leggi(k):
            a = j["accessors"][k]
            s = j["bufferViews"][a["bufferView"]]
            tipo, pieno = {5126: ("<f4", 1), 5123: ("<u2", 65535), 5121: ("u1", 255)}[a["componentType"]]
            largo = {"VEC3": 3, "VEC4": 4}[a["type"]]
            return np.frombuffer(dati, tipo, a["count"] * largo, s.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, largo).astype(float) / pieno

        for m in j["meshes"]:
            for p in m["primitives"]:
                nome = j["materials"][p["material"]]["name"]
                if nome in presi and "COLOR_0" in p["attributes"]:
                    presi[nome][0].append(leggi(p["attributes"]["POSITION"]))
                    presi[nome][1].append(leggi(p["attributes"]["COLOR_0"])[:, :3])
    return {k: (cKDTree(np.concatenate(v)), np.concatenate(c)) for k, (v, c) in presi.items()}


def main(cartella):
    disegno = vuoti.Disegno(cartella)
    pezzi, colori = [], colori_dei_modelli()

    def aggiungi(nome, materiale, v, f):
        if materiale == "prato":
            usati, f = np.unique(f, return_inverse=True)
            v, f = v[usati], f.reshape(-1, 3)
            normali = trimesh.Trimesh(v, f, process=False).vertex_normals
        else:  # roccia a facce spezzate, come le rupi accanto
            v, f = v[f].reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3)
            normali = np.repeat(trimesh.Trimesh(v, f, process=False).face_normals, 3, 0)
        albero, tinte = colori[materiale]
        tinta = tinte[albero.query(v, k=6, workers=-1)[1]].mean(1)
        pezzi.append((nome, materiale, v, normali, np.c_[tinta, np.ones(len(v))], f))
        print(f"{nome:22s} {materiale:11s} {len(f):6d}", flush=True)

    cava = "narrows_porto/cava_terra.glb"
    capi, normali = orli(cava, ("cava_rupe", "cava_fronte"), sotto_acqua)
    aggiungi("lembo_mare_cava", "rupe_fondo", *lembo(capi, normali, ((0.0, 1.2), (0.2, 3.4), (0.5, 7.0))))
    capi, normali = orli(cava, ("cava_rupe", "cava_fronte"), piede_dei_fronti)
    aggiungi("lembo_fronti", "cava", *lembo(capi, normali, ((0.0, 0.45),)))
    for nome, materiale, *come in FASCE:
        aggiungi(nome, materiale, *fascia(*come))
    for nome, *come in SPECCHI:
        aggiungi("specchio_" + nome, "rupe_fondo", *specchio(*come))
    for nome, *come in MENSOLE:
        aggiungi("mensola_" + nome, "rupe_fondo", *mensola(*come))
    pieno = vuoti.ritirata(RITIRO)
    for nome, da, a in FONDI:
        aggiungi("fondo_" + nome, "rupe_fondo", *fondo(pieno, disegno, da, a))
    scrivi(pezzi, USCITA)
    print("triangoli", sum(len(p[5]) for p in pezzi), "pezzi", len(pezzi), "file", USCITA.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
