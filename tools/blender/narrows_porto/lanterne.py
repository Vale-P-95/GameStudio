"""Le lanterne del fronte del porto: ferro e lamine di corno, come sulle barche.

    python3 lanterne.py USCITA.glb

Ognuna illumina un lavoro o un passaggio: due nella loggia, sopra i banchi e le botti; una all'angolo della loggia e
una accanto alla porta, che segnano di sera l'inizio della scala; una nella rimessa, sopra lo scafo in riparazione.
Il corno non si rompe col vento e non brucia: per questo sta al posto del vetro. Il coperchio ha i fori per il fumo.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pianta  # noqa: E402
from pezzi_veri import Cantiere, anello, blocco, filo, tornito  # noqa: E402

LX0, LX1, LY0, _, Z, *_ = pianta.EDIFICI["Loggia del pesce"]
RX0, RX1, RY0, RY1, _, GRONDA, *_ = pianta.EDIFICI["Rimessa delle barche"]
PILA, PASSO = 0.72, 3.32  # pilastri della loggia, come in angolo_loggia.py
TRAVE_LOGGIA = pianta.SALE - 0.3 - 0.26  # sotto le travi maestre
CATENA = GRONDA + 0.02 - 0.27 / 2  # sotto la catena della capriata di mezzo
FERRO = np.array([0.24, 0.215, 0.19])
LATO, ALTA = 0.17, 0.25  # il corpo della lanterna
SBRACCIO = 0.42

# (nome, x, y, quota del gancio, quota di chi la regge): appese a una trave
APPESE = (("Loggia, banchi a ponente", LX0 + PILA / 2 + PASSO, 12.6, Z + 2.62, TRAVE_LOGGIA),
          ("Loggia, banchi a levante", LX0 + PILA / 2 + 3 * PASSO, 12.6, Z + 2.62, TRAVE_LOGGIA),
          ("Rimessa", (RX0 + RX1) / 2, (RY0 + RY1) / 2, Z + 3.05, CATENA))
# (nome, x, faccia del muro, quota del braccio)
AL_MURO = (("Angolo della loggia", LX1 - PILA / 2, LY0 - 0.02, Z + 2.88), ("Porta", 28.12, LY0 - 0.09, Z + 2.88))


def lanterna(c, x, y, z, gira=0.0):
    """Una lanterna col suo anello a quota `z`. Dà il punto della fiamma."""
    co, se = math.cos(gira), math.sin(gira)
    base = z - 0.08 - 0.13 - ALTA

    def posa(p):
        return np.stack([x + p[:, 0] * co - p[:, 1] * se, y + p[:, 0] * se + p[:, 1] * co, base + p[:, 2]], 1)

    m, r = LATO / 2, 0.008
    blocco(c, "ferro", (LATO + 0.03, LATO + 0.03, 0.016), lambda p: posa(p + (-m - 0.015, -m - 0.015, -0.016)), 0.004, 0.2, 0, 0, FERRO)
    blocco(c, "ferro", (LATO + 0.03, LATO + 0.03, 0.012), lambda p: posa(p + (-m - 0.015, -m - 0.015, ALTA)), 0.004, 0.2, 0, 0, FERRO)
    for sx in (-1, 1):
        for sy in (-1, 1):
            blocco(c, "ferro", (2 * r, 2 * r, ALTA), lambda p, sx=sx, sy=sy: posa(p + (sx * m - r, sy * m - r, 0)), 0.002, 0.3, 0, 0, FERRO,
                   senza=((2, 0), (2, 1)))
    for i in range(4):  # quattro lamine di corno e, davanti, due tondini che le proteggono
        a = i * math.pi / 2
        giro = lambda p, a=a: posa(np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a), p[:, 2]], 1))
        q = np.array([(-m, -m + 0.002, 0), (m, -m + 0.002, 0), (m, -m + 0.002, ALTA), (-m, -m + 0.002, ALTA)])
        c.aggiungi("corno", giro(q), [[0, 1, 2, 3]], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]), (1, 1, 1), False)
        for h in (0.085, 0.17):
            filo(c, giro(np.array([(-m, -m - 0.006, h), (0, -m - 0.010, h), (m, -m - 0.006, h)])), 0.0035, "ferro", FERRO, 4)
    tetto = np.array([(m * 1.42, 0.0), (m * 1.30, 0.02), (0.045, 0.085), (0.045, 0.105), (0.056, 0.108), (0.02, 0.130), (0.0, 0.132)])
    tornito(c, tetto + (0, ALTA + 0.012), posa, "ferro", FERRO, 12, fibra=False)
    anello(c, np.array([0, 0, ALTA + 0.012 + 0.132 + 0.035]), 0.038, 0.006, posa, colore=FERRO)
    return (x, y, base + 0.10)


def catena(c, x, y, z0, z1):
    """Maglie girate un quarto l'una sull'altra, da z0 in su fino a z1."""
    n = max(1, round((z1 - z0) / 0.062))
    for i in range(n):
        z = z0 + (i + 0.5) * (z1 - z0) / n
        if i % 2:
            posa = lambda p, z=z: p + (x, y, z)
        else:
            posa = lambda p, z=z: np.stack([x + p[:, 1], y + p[:, 0], z + p[:, 2]], 1)
        anello(c, np.zeros(3), 0.024, 0.005, posa, colore=FERRO, n=10, k=4, schiaccia=1.55)


def a_braccio(c, x, y, z, gira=0.0, murato=0.0):
    """Una lanterna al muro, su un braccio di ferro a quota `z`. Con `gira` 0 il muro guarda verso -y; `murato`: di quanto i due
    arpioni entrano nel muro, dove la pietra non è piana. Dà il punto della fiamma."""
    co, se = math.cos(gira), math.sin(gira)

    def qui(p):  # dal muro in piano, con la piastra nell'origine, al suo posto
        p = np.asarray(p, float)
        return np.stack([x + p[:, 0] * co - p[:, 1] * se, y + p[:, 0] * se + p[:, 1] * co, p[:, 2]], 1)

    punta = -SBRACCIO
    blocco(c, "ferro", (0.07, 0.03, 0.42), lambda p: qui(p + (-0.035, -0.012, z - 0.34)), 0.006, 0.3, 0, 0.002, FERRO)
    if murato:  # una zocca di quercia murata: la roccia non è piana, e la piastra sola resterebbe staccata in alto o in basso
        blocco(c, "legno", (0.15, 0.11, 0.54), lambda p: qui(p + (-0.075, 0.016, z - 0.40)), 0.010, 0.12, 0.002, 0.004, np.array([0.42, 0.33, 0.25]), fibra=2)
    for h in (-0.29, 0.03):  # i due chiodi che la tengono al muro
        blocco(c, "ferro", (0.026, 0.014, 0.026), lambda p, h=h: qui(p + (-0.013, -0.024, z + h)), 0.006, 0.2, 0, 0, FERRO * 1.2)
        if murato:
            blocco(c, "ferro", (0.034, murato, 0.034), lambda p, h=h: qui(p + (-0.017, 0.010, z + h - 0.004)), 0.004, 0.2, 0, 0, FERRO * 0.9)
    filo(c, qui([(0, 0, z), (0, punta, z), (0, punta - 0.035, z + 0.012), (0, punta - 0.05, z + 0.045), (0, punta - 0.028, z + 0.06)]), 0.011, "ferro", FERRO, 6)
    t = np.linspace(0, 1, 8)  # la saetta curva che regge il braccio
    filo(c, qui(np.stack([np.zeros(8), -0.01 - (SBRACCIO * 0.72) * np.sin(t * math.pi / 2), z - 0.30 * np.cos(t * math.pi / 2)], 1)), 0.009, "ferro", FERRO, 6)
    return lanterna(c, *qui([(0, punta + 0.03, 0)])[0, :2], z - 0.02, gira)


def al_muro_accesa(c, x, y, fiamma, gira):
    """Come `a_braccio`, murata nella roccia e sempre accesa, con la fiamma a quota `fiamma`."""
    prima = len(c.parti["corno"])
    a_braccio(c, x, y, fiamma + 0.38, gira, 0.20)
    c.parti["corno_acceso"] += c.parti["corno"][prima:]
    c.parti["corno"] = c.parti["corno"][:prima]


def lanterne(c):
    fiamme = []
    for nome, x, y, z, sopra in APPESE:
        fiamme.append((nome, *lanterna(c, x, y, z, 0.2)))
        catena(c, x, y, z - 0.02, sopra - 0.05)
        blocco(c, "ferro", (0.09, 0.09, 0.012), (x - 0.045, y - 0.045, sopra - 0.012), 0.003, 0.2, 0, 0, FERRO)
        filo(c, np.array([(x, y, sopra), (x, y, sopra - 0.03), (x + 0.02, y, sopra - 0.055), (x, y, sopra - 0.075)]), 0.007, "ferro", FERRO, 5)
    for nome, x, y, z in AL_MURO:
        fiamme.append((nome, *a_braccio(c, x, y, z)))
    return fiamme


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Cantiere(500)
    fiamme = lanterne(c)
    o = c.finisci("Lanterne")
    print(f"Lanterne: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli")
    return fiamme


if __name__ == "__main__":
    fiamme = costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    print("flames = PackedVector3Array(" + ", ".join(f"{x:.2f}, {z:.2f}, {-y:.2f}" for _, x, y, z in fiamme) + ")")
