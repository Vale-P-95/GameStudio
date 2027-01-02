"""Il rovescio dei fogli di roccia che si vedono anche da dietro: senza, da li' non si disegnano e si vede il cielo.

    python3 rovesci.py CARTELLA     (dopo fondazioni.py; CARTELLA come per passaggi.py, riesportata se sono cambiati i fogli di FOGLI)

Ogni foglio ha una faccia sola. Dove il suo orlo resta scoperto (la fine di un fronte, un prato sopra un vuoto) chi guarda dall'altra
parte vede solo le schegge che per caso sono girate verso di lui. Qui lo stesso foglio si ripete girato, di roccia: stessi punti, nessuno
spessore, niente che fermi Wren. Di ogni gruppo di vuoti.py si guarda se lo sguardo attraversa prima un foglio di spalle: solo quelli sono
buchi, gli altri sono il cielo sopra una roccia piu' bassa della sua forma grigia.
"""
import json
import sys
from pathlib import Path

import numpy as np

import raccordi
from passaggi import USCITA, apri, dati, metti, normali

NOME = "rovescio_"
# nome, foglio, roccia, angoli della zona (x, quota, z)
FOGLI = (
    ("fronte_cava", "cava_fronte_0", "cava", (40, 5, -27), (46, 20, -14)),
    ("cortile_veleria", "prato_cortile", "rupe_fondo", (1, 22, -52.5), (27.1, 24, -49)),
    ("dietro_casa_ponente", "rupe_veleria_1", "rupe_fondo", (4, 4, -38), (15, 17, -32)),
    ("dietro_casa_levante", "rupe_veleria_3", "rupe_fondo", (13, 4, -38), (23, 17, -32)),
)
# pezzi di raccordi.glb da cui togliere un orlo che resta per aria: pezzo, angoli della zona (x, quota, z)
SCHEGGE = (("lembo_mensola_0_m3", (0, 20, -66.1), (3, 22.5, -65.8)),)


def senza_schegge():
    j, b = apri(USCITA)
    for nome, da, a in SCHEGGE:
        nodo = next(n for n in j["nodes"] if n["name"] == nome)
        p = j["meshes"][nodo["mesh"]]["primitives"][0]
        v, n, c = (dati(j, b, p["attributes"][k]) for k in ("POSITION", "NORMAL", "COLOR_0"))
        f = dati(j, b, p["indices"]).reshape(-1, 3)
        m = v[f].mean(1)
        f = f[~((m > da) & (m < a)).all(1)]
        usati, g = np.unique(f, return_inverse=True)
        metti([(nome, j["materials"][p["material"]]["name"], v[usati], n[usati], c[usati] / 255, g.reshape(-1, 3))], nome)


def main(cartella):
    elenco = json.loads((cartella / "surfaces.json").read_text())
    q = np.memmap(cartella / "surfaces.bin", "<f4").reshape(-1, 3, 3)
    fine = np.cumsum([e["corners"] // 3 for e in elenco])
    tinte, nuovi = raccordi.colori_dei_modelli(), []
    for nome, foglio, roccia, da, a in FOGLI:
        k = next(i for i, e in enumerate(elenco) if e["path"].endswith("/" + foglio))
        t = np.array(q[fine[k] - elenco[k]["corners"] // 3 : fine[k]])
        t = t[((t.mean(1) > da) & (t.mean(1) < a)).all(1)]
        v, f = np.unique(t.reshape(-1, 3).round(4), axis=0, return_inverse=True)
        f = f.reshape(-1, 3)  # Godot gira le facce al contrario del glTF: cosi' come sono, qui sono gia' rovesciate
        albero, colore = tinte[roccia]
        c = colore[albero.query(v, k=3)[1]].mean(1)
        nuovi.append((NOME + nome, roccia, v, normali(v, f), np.c_[c, np.ones(len(v))], f))
    metti(nuovi, NOME)
    senza_schegge()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
