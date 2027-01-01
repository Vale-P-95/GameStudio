"""La banchina piena: la pietra che sta dentro e ai bordi della banchina, al posto degli ultimi blocchi grigi.

    SENZA_DANNI=1 python3 banchina.py CARTELLA_GLB

Scrive banchina.glb. Le facciate della banchina erano finite, ma dietro c'era ancora il blocco grigio del porto di prova, e dove le
facciate non si toccavano lo si vedeva: attorno alla scala sull'acqua, dal fianco di levante accanto allo scivolo (rimasto senza muro) e
nelle fessure fra le lastre. Qui c'è quello che una banchina vera ha: un cuore di sassi e calce che porta le lastre, il muro di testa
verso levante con le pietre d'angolo che legano i due muri, e l'ultimo corso sotto le lastre attorno alla scala.

Tutto sta dentro i blocchi grigi, a parte il rilievo delle pietre: le collisioni non cambiano.
"""
import os
import sys
from pathlib import Path

os.environ["SENZA_DANNI"] = "1"
import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent)]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
import riva as R  # noqa: E402

MALTA = np.array([0.42, 0.38, 0.33])
SOTTO_LASTRE = R.FILO - 0.10
CORSO_ALTO = R.FILO - 0.345  # dove si fermano i muri di riva.py attorno alla scala
DENTRO = 0.05  # di quanto il cuore sta dietro la faccia finita: dietro la sua malta
LEVANTE = R.SPALLA_EST
SX0, SX1 = P.PIANEROTTOLI["Pianerottolo del sale"][:2]
CUORE = {  # x0, x1, y0, y1, z0, z1, misure della pianta: y verso la rupe
    "banchina": (0.0, R.A0, 0.0, 10.0, -1.5, SOTTO_LASTRE),
    "testa della scala": (R.A0 - 0.1, R.A1 + 0.1, 4.62, 10.0, -1.5, SOTTO_LASTRE),
    "soglia della porta": (23.5, 29.0, 9.9, 10.8, -1.5, SOTTO_LASTRE),
    "piazzale della rimessa": (R.A1, LEVANTE, R.RY1, 10.0, -1.5, SOTTO_LASTRE),
    "spalla di ponente dello scivolo": (R.A1, R.RX0, 0.0, R.RY1 + 0.1, -1.5, SOTTO_LASTRE),
    "spalla di levante dello scivolo": (R.RX1, LEVANTE, 0.0, R.RY1 + 0.1, -1.5, SOTTO_LASTRE),
    "pianerottolo del sale": (SX0 - 0.1, SX1, 15.56, 17.16, -1.5, P.SALE - 0.10),
    "soglia del sale": (23.5, SX0, 15.56, 17.0, -1.4, P.SALE - 0.10),
}


def cuore(c, x0, x1, y0, y1, z0, z1, passo=0.9):
    """Un corpo di sassi e calce, chiuso sui lati e sopra. È piano: lo si vede solo in fondo alle fessure."""
    d = DENTRO
    x0, x1, y0, y1 = x0 + d, x1 - d, y0 + d, y1 - d
    for o, u, v in (((x0, y0, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0)), ((x1, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0)),
                    ((x1, y1, z0), (x0 - x1, 0, 0), (0, 0, z1 - z0)), ((x0, y1, z0), (0, y0 - y1, 0), (0, 0, z1 - z0)),
                    ((x0, y0, z1), (x1 - x0, 0, 0), (0, y1 - y0, 0))):
        o, u, v = (np.array(q, float) for q in (o, u, v))
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        n, m = max(int(lu / passo), 1), max(int(lv / passo), 1)
        s, t = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1)))
        p = o + s[:, None] * u + t[:, None] * v
        f = np.array([[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)])
        bagno = np.array([R.marea(z) for z in p[:, 2]])
        c.aggiungi("pietra", p, f, np.stack([s * lu, t * lv], 1)[f], MALTA * bagno * (1 + 0.15 * pv.onda(p, 7, 0.8))[:, None], False)


def testa_di_levante(c):
    """Il muro che mancava a levante della spalla: stessa pietra della facciata, e allo spigolo pietre lunghe che legano i due muri."""
    R.parete(c, "e", LEVANTE, 0.0, R.RY1, -0.4, SOTTO_LASTRE)
    z, lunga = -0.4, True
    while z < SOTTO_LASTRE - 0.30:
        h = min(c.a_caso(0.36, 0.46), SOTTO_LASTRE - 0.235 - z)
        largo, fondo = (0.68, 0.40) if lunga else (0.40, 0.68)
        fuori = 0.048
        verde = float(R.alga(z + h / 2)) * c.a_caso(0.4, 1)
        pv.blocco(c, "pietra", (largo, fondo, h - 0.012), (LEVANTE + fuori - largo, -fuori, z + 0.006), 0.036, 0.22, 0.004, 0.008,
                  pv.tinta_pietra(c, 0.97) * R.marea(z + h / 2), dentro=0.3, muschio=verde)
        z, lunga = z + h, not lunga


def bordo_della_scala(c):
    """Sotto le lastre, attorno alla gola della scala: il corso che lega il muro al piano. Prima lì restava una fessura di un palmo."""
    for chi, x in (("o", R.A1), ("e", R.A0)):
        R.parete(c, chi, x, 0.02, 4.62, CORSO_ALTO, SOTTO_LASTRE + 0.005, bagnata=False, corso=(0.22, 0.24), pezzo=(0.45, 0.95), passo=0.3)
    x = R.A0 + 0.01
    while x < R.A1 - 0.05:  # l'alzata in cima: pietre poste di taglio, a filo delle lastre
        w = min(c.a_caso(0.7, 1.05), R.A1 - 0.01 - x)
        w = R.A1 - 0.01 - x if R.A1 - 0.01 - x - w < 0.4 else w
        pv.blocco(c, "pietra", (w - 0.010, 0.16, 0.27), (x + 0.005, 4.60, R.FILO - 0.285), 0.020, 0.22, 0.003, 0.005, pv.tinta_pietra(c, 1.0), dentro=0.3, muschio=0.12)
        x += w


def costruisci(uscita):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, (nome, fai) in enumerate((("BanchinaCuore", lambda c: [cuore(c, *q) for q in CUORE.values()]), ("BanchinaLevante", testa_di_levante), ("BanchinaScala", bordo_della_scala))):
        c = pv.Cantiere(5200 + i)
        fai(c)
        o = c.finisci(nome)
        print(nome, sum(len(p.vertices) - 2 for p in o.data.polygons), "triangoli", [m.name for m in o.data.materials])
    c = pv.Cantiere(0)  # la stessa ombra dei blocchi, e nasconde quello che sta dietro
    for q in CUORE.values():
        R.gr.cassone(c, q[0] + 0.03, q[1] - 0.03, q[2] + 0.03, q[3] - 0.03, q[4], q[5])
    c.finisci("Ombra_Banchina")
    bpy.ops.export_scene.gltf(filepath=str(Path(uscita) / "banchina.glb"), **orti.FILE)


if __name__ == "__main__":
    costruisci(sys.argv[1])
