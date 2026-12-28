"""Che cosa sta all'aperto nel porto: la quota piu' alta di ogni punto e le gronde da cui cola la pioggia.

    python3 tools/blender/narrows_porto/tetti.py

Legge data/porto_grigio.json, che contiene anche la forma dei pezzi finiti, e scrive data/porto_tetti.bin:
CELLE x CELLE quote in mezza precisione (float16, metri), poi quattro float32 per ogni gronda (x, quota, z,
quota di dove cade). Si rilancia dopo esporta.py. HarbourRain usa gli stessi CELLE, ANGOLO e LATO.
"""

import json
from pathlib import Path

import numpy as np

DATI = Path(__file__).resolve().parents[3] / "src/levels/narrows_porto/data"
CELLE = 384
ANGOLO = (-36.0, -60.0)  # x, z del primo angolo
LATO = 96.0  # m
VUOTO = -50.0
SALTO = 1.2  # m, da qui in su un bordo di tetto fa gocce
FUORI = 2  # celle oltre il bordo dove si legge la quota di sotto


def triangoli(pezzo):
    if "scatola" in pezzo:
        x0, y0, z0, x1, y1, z1 = pezzo["scatola"]
        su = [[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]]
        return np.array([[su[0], su[1], su[2]], [su[0], su[2], su[3]]], float)
    punti = np.array(pezzo["vertici"], float).reshape(-1, 3)
    return punti[np.array(pezzo["facce"]).reshape(-1, 3)]


def stendi(mappa, tri):
    """Tiene in ogni cella la quota piu' alta del triangolo visto dall'alto."""
    passo = LATO / CELLE
    uv = (tri[:, [0, 2]] - ANGOLO) / passo - 0.5
    da = np.clip(np.ceil(uv.min(0)).astype(int), 0, CELLE)
    a = np.clip(np.floor(uv.max(0)).astype(int) + 1, 0, CELLE)
    if (a <= da).any():
        return
    (ax, ay), (bx, by), (cx, cy) = uv
    area = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(area) < 1e-9:
        return
    x, y = np.meshgrid(np.arange(da[0], a[0]), np.arange(da[1], a[1]))
    p = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / area
    q = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / area
    r = 1 - p - q
    dentro = (p >= -1e-6) & (q >= -1e-6) & (r >= -1e-6)
    quota = p * tri[0, 1] + q * tri[1, 1] + r * tri[2, 1]
    zona = mappa[da[1] : a[1], da[0] : a[0]]
    zona[dentro] = np.maximum(zona[dentro], quota[dentro])


def gronde(alto, tetti):
    """I bordi bassi dei tetti: fuori c'e' il vuoto, dentro il tetto sale o resta in piano."""
    passo = LATO / CELLE
    trovate = []
    sopra = tetti >= alto - 0.02
    for j, i in zip(*np.nonzero(sopra & (tetti > VUOTO))):
        for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            fj, fi, nj, ni = j + dj * FUORI, i + di * FUORI, j - dj, i - di
            if not (0 <= fj < CELLE and 0 <= fi < CELLE and 0 <= nj < CELLE and 0 <= ni < CELLE):
                continue
            sotto = alto[fj, fi]
            if sopra[j + dj, i + di] and tetti[j + dj, i + di] > VUOTO:
                continue
            if sotto <= VUOTO or alto[j, i] - sotto < SALTO or tetti[nj, ni] <= alto[j, i] + 0.01:
                continue
            x = ANGOLO[0] + (i + 0.5 + di * 0.6) * passo
            z = ANGOLO[1] + (j + 0.5 + dj * 0.6) * passo
            trovate.append((x, alto[j, i], z, sotto))
            break
    return np.array(trovate, np.float32).reshape(-1, 4)


def main():
    pezzi = json.loads((DATI / "porto_grigio.json").read_text())["pezzi"]
    alto = np.full((CELLE, CELLE), VUOTO)
    tetti = np.full((CELLE, CELLE), VUOTO)
    for pezzo in pezzi:
        for tri in triangoli(pezzo):
            stendi(alto, tri)
            if pezzo.get("materiale") == "tetto":
                stendi(tetti, tri)
    gocce = gronde(alto, tetti)
    uscita = DATI / "porto_tetti.bin"
    uscita.write_bytes(alto.astype("<f2").tobytes() + gocce.astype("<f4").tobytes())
    print(f"{uscita.name}: {uscita.stat().st_size // 1024} kB, {len(gocce)} punti di gronda")
    return alto, gocce


if __name__ == "__main__":
    main()
