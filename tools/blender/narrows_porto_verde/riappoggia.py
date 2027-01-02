"""Riporta a terra le piante rimaste in aria o a sbalzo nel porto a zone, spostando solo quelle e il meno possibile.

    godot --headless --path . res://tools/godot/harbour_plants.tscn -- piante.json MAPPA     (com'e' il gioco adesso)
    python3 riappoggia.py piante.json MAPPA [--prova]

Si lancia per ultimo, dopo ogni script che cambia terreni o rocce (posa_porto, semina_alberi, cava, orti, vedetta, orlo_a_terra):
le liste di posa nascono prima degli scavi e non sanno che il terreno e' cambiato. Per ogni pianta fuori posto, nell'ordine:
  1. se sotto c'e' il prato a meno di 1,3 m, o la roccia a meno di 0,7, e tutta la pianta ci sta sopra, scende;
  2. se no va nel punto piu' vicino che la regge tutta (prato, o anche roccia se era nata su un ripiano di roccia), fuori dai percorsi e dai sentieri e non addosso ad altri cespugli;
  3. se entro LONTANO metri non ce n'e', si toglie.
Un cespuglio radicato sulla roccia ma a sbalzo si sposta solo se ha un ripiano a meno di 2,5 m: se no sta in una fessura, e ci resta.
Chi finisce in uno sgombero della sua lista (`clearings` in narrows_zone.tscn), dove il gioco non la disegnerebbe, passa alla lista
di quel posto: OSPITI. I pini no: il loro sgombero si corregge a mano nella scena, e a mano si controlla l'aria fra le chiome (mezzo metro).
Non tocca le piante nate apposta nelle fessure (muro dell'angolo di marea, cengia), gli ortaggi e i tre alberi pieni.
"""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from matplotlib.path import Path as Poligono
from scipy import ndimage
from scipy.spatial import cKDTree

RADICE = Path(__file__).resolve().parents[3]
TERRENI = [("narrows_riva", "riva_porto")] + [("narrows_porto", n + "_terra") for n in ("cava", "vedetta", "discesa", "corderia", "scaletta")]
ZONA = "src/levels/narrows_porto/zone/"
OSPITI = ((0, "vedetta_erba.tres"), (999, "cava_piante.tres"))  # a ponente di x, la lista che prende la pianta
FISSE = {"WallPlants", "CrackPlants", "Pennyworts", "CengiaPiante", "Ortaggi", "TrialTrees", "TrialTufts"}
# quanto e' larga la pianta che deve stare sul terreno, e quanto posto vuole intorno (m, a misura 1)
PIEDE = {"pino": 0.5, "ginestrone": 0.75, "erica": 0.42, "festuca": 0.24, "armeria": 0.2, "finocchio": 0.24}
POSTO = {"pino": 2.0, "ginestrone": 0.6, "erica": 0.35, "festuca": 0.10, "armeria": 0.15, "finocchio": 0.2}
AFFONDA = {"pino": 0.08, "ginestrone": 0.04, "erica": 0.03, "festuca": 0.02, "armeria": 0.015, "finocchio": 0.015}
STACCO = 0.06  # oltre questo vuoto sotto il gambo la pianta e' staccata (m)
# la parte del piede che puo' restare senza terreno: un ciuffo d'erba radicato sull'orlo ricade, un cespuglio no
SBALZO = collections.defaultdict(lambda: 0.25, festuca=0.5)
ROCCE = ("Rupe", "rupe_", "Sperone")
VICINO, SU_ROCCIA, RIPIANO = 1.3, 0.7, 2.5
LONTANO = collections.defaultdict(lambda: 12.0, festuca=6.0)
SENTIERO = 0.4  # rosso del prato: oltre, e' terra battuta


def sbalzo(pianta, misura):
    """La parte del piede sotto cui il terreno manca, tolta la pendenza che un cespuglio segue da se'."""
    d = np.array(pianta["drops"])
    lontano = np.tile((0.5, 1.0), len(d) // 2) * PIEDE[pianta["kind"].split("_")[0]] * misura
    return float((d - pianta["gap"] > 0.15 + 0.8 * lontano).mean())


def sgomberi(nodo):
    testo = re.search(rf'\[node name="{nodo}" parent="HarbourShore".*?\nclearings = (.*)', (RADICE / ZONA / "narrows_zone.tscn").read_text())[1]
    return [Poligono(np.array(q.split(", "), float).reshape(-1, 2)) for q in re.findall(r"PackedVector2Array\(([^()]*)\)", testo)]


class Mappa:
    def __init__(self, cartella):
        a = json.loads((cartella / "terreno.json").read_text())
        v = np.fromfile(cartella / "terreno.bin", "<f4").reshape(a["deep"], a["wide"], 3)
        self.y, self.x0, self.z0, self.passo = v[..., 0], a["x"], a["z"], a["step"]
        prato = np.array(["/prato" in n for n in a["names"]])[v[..., 2].astype(int)]
        # un gradino fra due celle e' un orlo anche se c'e' prato sopra e sotto
        salto = ndimage.maximum_filter(self.y, 3) - ndimage.minimum_filter(self.y, 3) > 0.35
        roccia = np.array([n.split("/")[-1].startswith(ROCCE) or "cava_rupe" in n for n in a["names"]])[v[..., 2].astype(int)]
        self.bordo = ndimage.distance_transform_edt(prato & ~salto) * self.passo
        self.ripiani = ndimage.distance_transform_edt((prato | roccia) & ~salto) * self.passo
        self.nomi, self.quale = a["names"], v[..., 2].astype(int)
        self.X, self.Z = np.meshgrid(self.x0 + np.arange(a["wide"]) * self.passo, self.z0 + np.arange(a["deep"]) * self.passo)
        self.vietato = np.full(self.y.shape, -9.0)  # quanto si e' dentro un percorso

    def battuto(self):
        """Quanto il prato e' sentiero in ogni cella: il rosso del colore del vertice piu' vicino."""
        rosso = np.zeros(self.y.shape, "f4")
        for cartella, file in TERRENI:
            scena = trimesh.load(RADICE / f"assets/art/environments/{cartella}/{file}.glb", process=False)
            for nodo in scena.graph.nodes_geometry:
                nome = f"{file}/{nodo}"
                if not nodo.startswith("prato") or nome not in self.nomi:
                    continue
                maglia, celle = scena.geometry[scena.graph[nodo][1]], self.quale == self.nomi.index(nome)
                tinta = np.asarray(maglia.visual.vertex_attributes["color"])[:, :4]
                pieno = np.iinfo(tinta.dtype).max if np.issubdtype(tinta.dtype, np.integer) else 1.0
                _, k = cKDTree(maglia.vertices[:, [0, 2]]).query(np.c_[self.X[celle], self.Z[celle]])
                rosso[celle] = tinta[k, 0] / pieno
        return rosso

    def percorso(self, punti, mezza):
        """`punti` x, y, z: vale solo dove il terreno e' alla quota del percorso."""
        for a, b in zip(punti[:-1], punti[1:]):
            d = b - a
            t = np.clip(((self.X - a[0]) * d[0] + (self.Z - a[2]) * d[2]) / max(d[0] ** 2 + d[2] ** 2, 1e-9), 0, 1)
            lato = np.hypot(self.X - a[0] - t * d[0], self.Z - a[2] - t * d[2])
            self.vietato = np.maximum(self.vietato, np.where(np.abs(self.y - a[1] - t * d[1]) < 1.5, mezza - lato, -9))

    def cella(self, x, z):
        return int(round((z - self.z0) / self.passo)), int(round((x - self.x0) / self.passo))


if __name__ == "__main__":
    piante, mappa = json.loads(Path(sys.argv[1]).read_text()), Mappa(Path(sys.argv[2]))
    zona = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
    for p in zona["percorsi"].values():
        mappa.percorso(np.array(p["punti"], float), 1.0 if p["principale"] else 0.6)
    for p in json.loads((RADICE / "src/levels/narrows_porto/data/orti_erbe.json").read_text())["points"]:
        q = np.array((p["x"], p["y"], p["z"]), float)
        mappa.percorso(np.array((q, q)), 0.7)  # attorno alle piante da raccogliere si deve passare
    sentiero = mappa.battuto() > SENTIERO
    for dove in (mappa.bordo, mappa.ripiani):
        dove[sentiero] = 0
    file = {}
    for p in piante:
        if p["file"] not in file:
            testo = (RADICE / p["file"].removeprefix("res://")).read_text()
            file[p["file"]] = [testo, re.search(r"kinds = PackedStringArray\((.*)\)", testo)[1].split(", "), re.findall(r"Transform3D\([^()]*\)", testo)]
        numeri = [float(q) for q in file[p["file"]][2][p["index"]][12:-1].split(", ")]
        p["misura"] = float(np.linalg.norm(numeri[1:8:3]))
        p["che"] = p["kind"].split("_")[0]
    grandi = np.array([(*p["at"], POSTO.get(p["che"], 0.9) * p["misura"]) for p in piante if p["che"] != "festuca"])
    chiusi = sgomberi("Plants")
    esiti, via, mosse = collections.Counter(), collections.defaultdict(set), []
    for p in piante:
        if p["group"] in FISSE:
            continue
        x, y, z = p["at"]
        gamba, fuori = p["gap"] > STACCO, sbalzo(p, p["misura"]) > SBALZO[p["che"]]
        if not (gamba or fuori):
            continue
        fessura = not gamba and "/prato" not in p["on"]
        if fessura and p["group"] == "Plants" and p["kind"].endswith("_c"):
            continue  # le forme piccole della rupe
        piede, posto = PIEDE[p["che"]] * p["misura"], POSTO[p["che"]] * p["misura"]
        altre = grandi[np.abs(grandi[:, 1] - y) < 12]
        altre = altre[np.hypot(altre[:, 0] - x, altre[:, 2] - z) > 0.01]
        j, i = mappa.cella(x, z)
        lontano = RIPIANO if fessura else LONTANO[p["che"]]
        largo = int(lontano / mappa.passo)
        j0, i0 = max(j - largo, 0), max(i - largo, 0)
        qui = np.s_[j0:j + largo + 1, i0:i + largo + 1]  # basta il pezzo di mappa attorno
        X, Z, quota = mappa.X[qui], mappa.Z[qui], mappa.y[qui]
        d = np.hypot(X - x, Z - z)
        regge = mappa.bordo if gamba or "/prato" in p["on"] else mappa.ripiani
        ok = (regge[qui] >= piede) & (mappa.vietato[qui] < -piede) & (d < lontano) & (quota - y < 1.0)
        for j, i in zip(*np.nonzero(ok)):
            if p["che"] != "festuca" and (np.hypot(altre[:, 0] - X[j, i], altre[:, 2] - Z[j, i]) < (altre[:, 3] + posto) * 0.75).any():
                ok[j, i] = False
        sotto = y - p["gap"]
        if gamba and not fuori and p["gap"] < (VICINO if "/prato" in p["on"] else SU_ROCCIA if p["on"].split("/")[-1].startswith(ROCCE) else 0):
            nuovo, esito = (x, sotto - AFFONDA[p["che"]], z), "scende"
        elif ok.any():
            # piu' vicino possibile, contando anche il dislivello
            costo = np.where(ok, d + 0.25 * np.abs(quota - y), np.inf)
            j, i = np.unravel_index(costo.argmin(), costo.shape)
            nuovo, esito = (X[j, i], float(quota[j, i]) - AFFONDA[p["che"]], Z[j, i]), "spostata"
            j, i = j + j0, i + i0
            if p["che"] == "festuca":  # niente file di ciuffi sullo stesso punto
                for dove in (mappa.bordo, mappa.ripiani):
                    dove[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2] = 0
        elif fessura:
            continue
        else:
            nuovo, esito = None, "tolta"
        esiti[p["group"], p["che"], esito] += 1
        if nuovo is None:
            via[p["file"]].add(p["index"])
            print("tolta", p["group"], p["kind"], np.round(p["at"], 1), "vuoto", round(p["gap"], 2), "su", p["on"])
            continue
        mosse.append(float(np.hypot(nuovo[0] - x, nuovo[2] - z)))
        posti = file[p["file"]][2]
        posti[p["index"]] = ", ".join(posti[p["index"]].split(", ")[:9]) + f", {nuovo[0]:.3f}, {nuovo[1]:.3f}, {nuovo[2]:.3f})"
        if p["che"] != "festuca":
            k = np.hypot(grandi[:, 0] - x, grandi[:, 2] - z).argmin()
            grandi[k, :3] = nuovo
        if p["group"] == "Plants" and any(q.contains_point((nuovo[0], nuovo[2])) for q in chiusi):
            ospite = "res://" + ZONA + next(f for x1, f in OSPITI if nuovo[0] < x1)
            file[ospite][1].append(file[p["file"]][1][p["index"]])
            file[ospite][2].append(posti[p["index"]])
            via[p["file"]].add(p["index"])
            esiti[p["group"], p["che"], "passata a " + ospite.split("/")[-1]] += 1
    for chi, n in sorted(esiti.items()):
        print(*chi, n)
    print("in tutto", sum(n for chi, n in esiti.items() if "passata" not in chi[2]), "- spostamento mediano", round(float(np.median([m for m in mosse if m > 0] or [0])), 2), "m, massimo", round(max(mosse, default=0), 2), "m")
    if "--prova" not in sys.argv:
        for nome, (testo, che, posti) in file.items():
            resta = [k for k in range(len(che)) if k not in via[nome]]
            testo = re.sub(r"kinds = PackedStringArray\(.*\)", lambda _: "kinds = PackedStringArray(" + ", ".join(che[k] for k in resta) + ")", testo)
            testo = re.sub(r"places = Array\[Transform3D\]\(\[.*\]\)", lambda _: "places = Array[Transform3D]([" + ", ".join(posti[k] for k in resta) + "])", testo)
            (RADICE / nome.removeprefix("res://")).write_text(testo)
