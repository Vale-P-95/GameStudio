"""Oggetti di scena del piccolo popolo (S-PP2, S-PP3, S-PP4). Zero crediti.

Tre gruppi in un GLB, ciascuno con l'origine a terra dove sta la creatura: `Domovoj` (scopa di betulla, pane e sale, vecchio stivale,
pentola della brace), `Caulker` (mazzuolo, ferro da calafato, pentolino della pece, matassa di stoppa), `Moss` (mazzo di erbe e pane
senza cumino). Materiali, forme e cottura 4K sono quelli di `cobbler_kit.py`, letti dal suo sorgente. Misure in metri, fronte = -Y.

Uso: blender -b --python-exit-code 1 --python piccolo_popolo_kit.py -- <uscita.glb> [lato_texture=4096]
"""

import math
import random
from pathlib import Path

from mathutils import Matrix, Vector

SORGENTE = (Path(__file__).parent / "cobbler_kit.py").read_text(encoding="utf-8")
# materiali e forme del banco del calzolaio, senza i suoi pezzi
exec(SORGENTE.split("# --- martello")[0])  # noqa: S102

COTTO = materiale("terracotta", "#6E3320", "#A8583A", "#D08A62", 0.75, 0, 40, rilievo=0.35)
PANE = materiale("pane", "#8A4A1E", "#C9853C", "#EDBB6E", 0.78, 0, 55, rilievo=0.6, consumo=0.5)
SALE = materiale("sale", "#D8D2C4", "#F4F0E6", "#FFFFFF", 0.55, 0, 300, rilievo=0.6, consumo=0.2)
PAGLIA = materiale("betulla", "#5A452C", "#9A7C4E", "#C9AD78", 0.85, 0, 60, (5, 5, 1), 0.5, consumo=0.4)
BRACE = materiale("brace", "#7A1E08", "#F07A1E", "#FFD36A", 0.6, 0, 90, rilievo=0.5, consumo=1.0)
PECE = materiale("pece", "#0E0B09", "#2A211B", "#5A4A3C", 0.3, 0, 45, rilievo=0.4)
STOPPA = materiale("stoppa", "#6E5A34", "#B29A63", "#DCC891", 0.95, 0, 140, rilievo=0.7, consumo=0.3)
FOGLIA = materiale("foglia", "#2F4A22", "#5F8038", "#93B05C", 0.8, 0, 70, rilievo=0.4, consumo=0.4)
FIORE = materiale("fiore", "#6A4C8C", "#A383C2", "#D7C3E8", 0.8, 0, 120, rilievo=0.3, consumo=0.3)


def T(x, y, z=0.0, giro=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(giro), 4, "Z")


def pagnotta(M, r):
    """Pagnotta tonda con la crosta incisa a croce."""
    P = [tornio("pane", [(r * 0.55, 0.0), (r * 0.93, r * 0.10), (r, r * 0.26), (r * 0.86, r * 0.48), (r * 0.52, r * 0.63), (r * 0.02, r * 0.68)], PANE, M, 32, sub=1)]
    for a in (0.0, math.pi / 2):
        punti = [M @ Vector((math.cos(a) * s * r, math.sin(a) * s * r, r * (0.69 - 0.30 * s * s))) for s in (-0.7, -0.35, 0.0, 0.35, 0.7)]
        P.append(tubo("taglio", punti, [0.001, r * 0.035, r * 0.04, r * 0.035, 0.001], SUOLA, 6))
    return P


def domovoj():
    P = []
    # scopa appoggiata: manico di frassino, fascio di betulla legato due volte
    piede, cima = Vector((-0.34, 0.06, 0.0)), Vector((-0.42, 0.20, 0.74))
    asse = (cima - piede).normalized()
    P.append(tubo("manico", [piede + asse * s for s in (0.17, 0.35, 0.55, 0.78)], [0.011, 0.010, 0.0095, 0.011], FRASSINO, 12, sub=1))
    for i in range(70):
        a, r = random.uniform(0, 6.28), math.sqrt(random.random())
        giu = piede + Vector((math.cos(a) * r * 0.085, math.sin(a) * r * 0.055, random.uniform(0.004, 0.03)))
        su = piede + asse * random.uniform(0.20, 0.25) + Vector((math.cos(a) * r * 0.018, math.sin(a) * r * 0.018, 0))
        mezzo = giu.lerp(su, 0.5) + Vector((math.cos(a) * 0.012, math.sin(a) * 0.012, 0))
        P.append(tubo("rametto", [giu, mezzo, su], [0.0009, 0.0019, 0.0024], PAGLIA, 5))
    for s in (0.185, 0.215):
        c = piede + asse * s
        P.append(tubo("legatura", [c + Vector((0.027 * math.cos(t), 0.027 * math.sin(t), 0.002 * math.sin(t * 3))) for t in np.linspace(0, 2 * math.pi, 20, False)], 0.0042, CUOIO, 6, chiuso=True))
    # pane e sale su un panno rosso
    P.append(tornio("panno", [(0.001, 0.0), (0.150, 0.0), (0.156, 0.0025), (0.150, 0.005), (0.001, 0.0055)], ROSSO, T(0.30, -0.12), 40))
    P += pagnotta(T(0.27, -0.12, 0.0055, 20), 0.072)
    P.append(tornio("saliera", [(0.018, 0.0), (0.031, 0.010), (0.033, 0.026), (0.028, 0.027), (0.024, 0.016), (0.002, 0.014)], FRASSINO, T(0.39, -0.10, 0.0055), 24))
    P.append(tornio("sale", [(0.026, 0.0), (0.020, 0.010), (0.009, 0.016), (0.001, 0.018)], SALE, T(0.39, -0.10, 0.021), 20))
    # vecchio stivale: suola, piede, gambale che cede di lato, risvolto e toppa
    M = T(0.34, 0.24, 0.0, -35)

    def ovale(cx, cy, z, ax, ay):
        return [M @ Vector((cx + ax * math.cos(t), cy + ay * math.sin(t), z)) for t in np.linspace(0, 2 * math.pi, 28, False)]

    P.append(anelli("suola", [ovale(0, -0.035, z, a, b) for z, a, b in ((0.0, 0.050, 0.098), (0.004, 0.056, 0.106), (0.016, 0.054, 0.104))], SUOLA))
    P.append(anelli("piede", [ovale(0, cy, z, a, b) for cy, z, a, b in ((-0.035, 0.016, 0.050, 0.100), (-0.037, 0.045, 0.051, 0.098), (-0.022, 0.070, 0.047, 0.076), (0.010, 0.092, 0.042, 0.048))], TOMAIA, sub=1))
    P.append(anelli("gambale", [ovale(x, 0.022, z, a, a * 1.05) for x, z, a in ((0.0, 0.055, 0.042), (0.002, 0.105, 0.040), (0.010, 0.155, 0.043), (0.028, 0.195, 0.048), (0.040, 0.215, 0.050))], TOMAIA, chiudi=False, sub=1))
    P.append(tubo("risvolto", ovale(0.040, 0.022, 0.215, 0.050, 0.052), 0.0075, CUOIO, 8, chiuso=True))
    P.append(blocco("toppa", -0.052, -0.040, -0.004, 0.040, 0.085, 0.125, CUOIO, M, 0.004, 0.002))
    for i in range(5):
        z, y = 0.072 + i * 0.012, -0.052 + i * 0.011
        P.append(tubo("laccio", [M @ Vector(p) for p in ((-0.020, y, z), (0.0, y - 0.010, z + 0.008), (0.020, y, z))], 0.0022, REFE, 6))
    # pentola di coccio con la brace viva
    M = T(-0.20, -0.24)
    P.append(tornio("pentola", [(0.045, 0.0), (0.070, 0.012), (0.092, 0.055), (0.086, 0.100), (0.066, 0.122), (0.074, 0.140), (0.062, 0.141), (0.056, 0.122), (0.072, 0.095), (0.070, 0.070), (0.002, 0.066)], COTTO, M, 40, sub=1))
    for i in range(34):
        a, r = random.uniform(0, 6.28), 0.052 * math.sqrt(random.random())
        s = random.uniform(0.008, 0.016)
        P.append(blocco("tizzone", -s, s, -s * 0.7, s * 0.7, 0, s, BRACE if r < 0.042 else FERRO, M @ T(r * math.cos(a), r * math.sin(a), 0.074 + random.random() * 0.028 - r * 0.2, random.uniform(0, 180)), s * 0.3, s * 0.2))
    for lato in (-1, 1):
        P.append(tubo("ansa", [M @ Vector((lato * x, 0, z)) for x, z in ((0.078, 0.112), (0.108, 0.108), (0.108, 0.072), (0.090, 0.062))], 0.0085, COTTO, 8, sub=1))
    return unisci("Domovoj", P, (0, 0, 0))


def caulker():
    P = []
    # mazzuolo da calafato: testa lunga cerchiata di ferro, coricato
    M = T(0.30, -0.10, 0.034, 25) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    P.append(tornio("testa", [(0.002, -0.095), (0.030, -0.093), (0.034, -0.075), (0.026, -0.020), (0.027, 0.020), (0.034, 0.075), (0.030, 0.093), (0.002, 0.095)], ASSE, M, 28))
    for z in (-0.078, -0.045, 0.045, 0.078):
        r = 0.035 if abs(z) > 0.06 else 0.0305
        P.append(tornio("cerchio", [(r - 0.005, -0.006), (r, -0.005), (r, 0.005), (r - 0.005, 0.006)], FERRO, M @ T(0, 0, z), 28, chiudi=False))
    P.append(tubo("manico", [T(0.30, -0.10, 0.0, 25) @ Vector(p) for p in ((0, 0.01, 0.034), (0, -0.08, 0.020), (0, -0.19, 0.014))], [0.011, 0.012, 0.015], FRASSINO, 12, sub=1))
    # ferro da calafato: lama a ventaglio
    M = T(0.18, -0.24, 0.0, -50)
    P.append(tubo("stelo", [M @ Vector(p) for p in ((0, 0.075, 0.010), (0, 0.0, 0.008), (0, -0.045, 0.006))], [0.011, 0.008, 0.007], FERRO, 10))
    P.append(blocco("lama", -0.022, 0.022, -0.085, -0.044, 0.002, 0.008, ACCIAIO, M, 0.002))
    # pentolino della pece con il manico ad arco e il pennello
    M = T(-0.30, -0.14)
    P.append(tornio("pentolino", [(0.050, 0.0), (0.062, 0.010), (0.064, 0.085), (0.069, 0.095), (0.060, 0.096), (0.056, 0.072), (0.002, 0.070)], FERRO, M, 32))
    P.append(tornio("pece", [(0.057, 0.0), (0.057, 0.004), (0.002, 0.006)], PECE, M @ T(0, 0, 0.074), 32))
    P.append(tubo("arco", [M @ Vector((0.064 * math.cos(t), 0.02 * math.sin(t), 0.092 + 0.07 * math.sin(t))) for t in np.linspace(0, math.pi, 14)], 0.0035, FERRO, 8))
    P.append(tubo("pennello", [M @ Vector(p) for p in ((-0.01, 0.0, 0.078), (-0.045, 0.02, 0.135), (-0.075, 0.035, 0.180))], 0.007, FRASSINO, 8))
    for i in range(3):
        P.append(tubo("colatura", [M @ Vector((0.070 * math.cos(2 + i), 0.070 * math.sin(2 + i), 0.094)), M @ Vector((0.066 * math.cos(2 + i), 0.066 * math.sin(2 + i), 0.060 - i * 0.012))], [0.006, 0.002], PECE, 6))
    # matassa di stoppa: giri sovrapposti di fibra ritorta
    for i in range(22):
        f = random.uniform(0, 6.28)
        giro = [Vector((-0.22 + (0.075 + 0.012 * math.sin(3 * t + f)) * math.cos(t), 0.16 + (0.055 + 0.010 * math.sin(2 * t + f)) * math.sin(t), 0.008 + i * 0.0022 + 0.006 * math.sin(4 * t + f))) for t in np.linspace(0, 2 * math.pi, 36, False)]
        P.append(tubo("stoppa", giro, 0.0042, STOPPA, 6, chiuso=True))
    return unisci("Caulker", P, (0, 0, 0))


def moss():
    P = []
    # mazzo di erbe legato: steli, foglie a losanga e qualche fiore
    M = T(0.24, -0.16, 0.012, 40)
    for i in range(16):
        dx, punta = random.uniform(-1, 1), random.uniform(0.11, 0.19)
        cima = Vector((dx * 0.065, punta, random.uniform(0.0, 0.035)))
        P.append(tubo("stelo", [M @ Vector((dx * 0.012, -0.11, 0)), M @ Vector((dx * 0.008, -0.01, 0.006)), M @ cima], [0.0028, 0.0022, 0.0012], FOGLIA, 6))
        for k in (0.45, 0.65, 0.85):
            c = Vector((dx * 0.008, -0.01, 0.006)).lerp(cima, k)
            for lato in (-1, 1):
                P.append(tubo("foglia", [M @ c, M @ (c + Vector((lato * 0.016, 0.010, 0.004))), M @ (c + Vector((lato * 0.028, 0.026, 0.0)))], [0.0010, 0.0065, 0.0004], FOGLIA, 6))
        if i % 3 == 0:
            P.append(tornio("fiore", [(0.001, 0.0), (0.009, 0.004), (0.008, 0.012), (0.001, 0.015)], FIORE, M @ Matrix.Translation(cima), 8))
    for y in (-0.045, -0.032):
        P.append(tubo("spago", [M @ Vector((0.017 * math.cos(t), y, 0.004 + 0.012 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 16, False)], 0.0028, REFE, 6, chiuso=True))
    P += pagnotta(T(-0.24, -0.14), 0.062)
    return unisci("Moss", P, (0, 0, 0))


pezzi = [domovoj(), caulker(), moss()]

# UV, cottura ed esportazione: la coda di cobbler_kit.py, con il suo nome di texture e il suo peso dei texel
CODA = "# --- UV in un atlante" + SORGENTE.split("# --- UV in un atlante")[1]
exec(CODA.replace("(2.4, 2.2, 0.62, 1.7)", "(1.0, 1.0, 1.0)").replace("CobblerKit", "PiccoloPopolo").replace("cobbler_kit", "piccolo_popolo_kit"))  # noqa: S102
