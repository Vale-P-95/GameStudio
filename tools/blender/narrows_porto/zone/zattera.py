"""La zattera a fune fra la secca e la spiaggia, fatta con le botti della nave arenata.

    python3 zattera.py CARTELLA_GLB

Scrive zattera.glb. L'origine e' in mezzo al piano, a filo di dove si cammina: ZoneCarrier la porta avanti e indietro
(raft_works.gd, che disegna anche la fune). La forma viene dalla tavola approvata l'1/1/2027, con le tre correzioni di Valerio:
sei botti, la fune che scorre libera negli anelli, i cerchi di ferro sulle botti.

Come sta su, dall'alto: le assi sono chiodate su sei correnti lunghi; i correnti sono imbullonati a quattro traverse, che posano
sulle botti dove una finisce e l'altra comincia; ogni botte e' tenuta da due legature doppie che passano sopra il suo corrente, e
ai lati ha i cunei che non la lasciano rotolare. I due ritti con gli anelli scendono fra i correnti e hanno un puntone: la fune li
tira di lato. Galleggia davvero: sei botti chiuse spostano circa 1,7 t, la zattera con Wren ne pesa circa 0,85, meta' delle botti
resta fuori dall'acqua.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from corderia import CENERE, costruisci, trave  # noqa: E402
from gru_ruota import FERRO  # noqa: E402
from pontile_cancello_panca import LARICE, chiodo, perno, ritocca, smussa  # noqa: E402

M = 1.5  # mezzo lato
PONTE = 0.30  # quota nel mondo del piano: il mare e' a -0,30
ACQUA = -0.30 - PONTE
SPESSO = 0.05
CORRENTE, TRAVERSA = 0.13, 0.10
SOTTO_CORRENTI = -SPESSO - CORRENTE
CORRENTI_Y = (-1.42, -1.03, -0.36, 0.36, 1.03, 1.42)
TRAVERSE_X = (-1.41, -0.47, 0.47, 1.41)
RAGGIO, LUNGA, FILE_Y = 0.35, 0.90, (-1.03, 1.03)
ASSE = -0.63  # l'asse delle botti: appena sotto il pelo dell'acqua
RITTI_X, RITTO_Y, TESTA = (-1.05, 1.05), 1.40, 0.95
FUNE = (1.70, 0.82)  # y e z della fune dentro gli anelli
ANELLO = 0.055
DOGHE = np.array([0.50, 0.40, 0.31])
CANAPA = CENERE * (0.74, 0.66, 0.54)  # incatramata: piu' scura della fune
RINOMINA = {"larice_marea": "zattera_larice", "quercia_catrame": "zattera_catrame", "ferro": "zattera_ferro", "scafo_miele": "zattera_doghe"}
pv.LATI.update({n: pv.LATI[v] for v, n in RINOMINA.items() if v != "ferro"} | {"zattera_ferro": pv.LATI["ferro_arrugginito"], "scafo_miele": 1})


def assi(c):
    """Tredici assi di larice per traverso e due tavole del fasciame della nave, con i buchi dei cavicchi tappati."""
    n = 15
    w = c.caso.uniform(0.86, 1.14, n)
    t = np.r_[-M, -M + np.cumsum(w / w.sum()) * 2 * M]
    for i, (a, b) in enumerate(zip(t[:-1], t[1:])):
        nave = i in (3, 10)
        fuga, giu, storta = c.a_caso(0.007, 0.013), c.a_caso(0, 0.005), c.a_caso(-0.005, 0.005)
        y0, y1 = -M - c.a_caso(-0.012, 0.016), M + c.a_caso(-0.016, 0.012)
        tono = LARICE * c.a_caso(0.76, 1.06) * (1, c.a_caso(0.96, 1.0), c.a_caso(0.90, 1.0)) if not nave else np.array([0.47, 0.43, 0.40]) * c.a_caso(0.9, 1.05)

        def posa(p, a=a, y0=y0, lungo=y1 - y0, giu=giu, storta=storta, larga=b - a):
            v = p[:, 1] / lungo - 0.5
            return np.stack([a + p[:, 0] + storta * v, y0 + p[:, 1], p[:, 2] - SPESSO - giu + 0.004 * (2 * p[:, 0] / larga - 1) ** 2 - 0.004], 1)

        def passi(p, colore):
            """Si sale dai due lati e si sta in mezzo: li' il legno e' chiaro; il bordo verso la fune e quello opposto restano bigi."""
            via = np.exp(-((p[:, 1] / 0.62) ** 2)) * (0.7 + 0.3 * pv.onda(p, 7, 0.5))
            bagnato = np.clip((np.abs(p[:, 1]) - 1.25) / 0.25, 0, 1)
            return colore * (0.90 + (0.10 if nave else 0.24) * via - 0.16 * bagnato)[:, None]

        ritocca(c, lambda: pv.blocco(c, "quercia_catrame" if nave else "larice_marea", (b - a - fuga, y1 - y0, SPESSO), posa, 0.008,
                                     0.6 if orti.LONTANO else 0.13, 0.0012, 0.003, tono, fibra=1, dentro=0.30), colore=passi)
        if orti.LONTANO:
            continue
        for y in CORRENTI_Y:
            for x in (a + 0.045, b - fuga - 0.045):
                chiodo(c, x + c.a_caso(-0.008, 0.008), y + c.a_caso(-0.018, 0.018), -giu - 0.001)
        if nave:  # dove stava sulle ordinate della nave
            for y in (-1.20, -0.66, 0.02, 0.68, 1.20):
                for x in (a + 0.065, b - fuga - 0.065):
                    pv.tornito(c, [(0.019, -0.006), (0.0185, 0.0012), (0.0, 0.0016)], lambda p, x=x, y=y, giu=giu: p + (x, y, -giu - 0.001), "larice_marea",
                               np.array([0.78, 0.60, 0.42]) * c.a_caso(0.8, 1.1), 10)


def telaio(c):
    for y in CORRENTI_Y:
        trave(c, (-M + 0.02, y, SOTTO_CORRENTI + CORRENTE / 2), (M - 0.02, y, SOTTO_CORRENTI + CORRENTE / 2), 0.10, CORRENTE, LARICE * 0.84, materiale="larice_marea", spacchi=2, storta=0.002)
    for x in TRAVERSE_X:
        z = SOTTO_CORRENTI - TRAVERSA / 2
        trave(c, (x, -M + 0.03, z), (x, M - 0.03, z), 0.13, TRAVERSA, LARICE * 0.78, materiale="larice_marea", spacchi=1, storta=0.002)
        for lato in (-1, 1):  # i bulloni che stringono traversa e corrente di bordo
            perno(c, (x, lato * (M - 0.03), z), (0, lato, 0), 0.026)
        for y in FILE_Y:  # i cunei: fermano la botte sui due lati
            for s in (-1, 1):
                def cuneo(p, x=x, y=y, s=s):
                    q = p.copy()
                    stretto = np.clip(-(p[:, 2] - 0.0) / 0.13 + 1, 0, 1)
                    return np.stack([x - 0.055 + q[:, 0], y + s * (0.215 + q[:, 1] + 0.075 * stretto * (q[:, 1] < 0.06)), SOTTO_CORRENTI - TRAVERSA - 0.13 + q[:, 2]], 1)
                ritocca(c, lambda: pv.blocco(c, "larice_marea", (0.11, 0.15, 0.13), cuneo, 0.008, 0.06, 0.001, 0.002, LARICE * 0.7, fibra=0), rovescia=s < 0)
    for y in (-M + 0.03, M - 0.03):
        for x in (-0.94, 0.0, 0.94):
            perno(c, (x, math.copysign(1.472, y), SOTTO_CORRENTI + CORRENTE / 2), (0, math.copysign(1, y), 0), 0.022)


def pancia(z):
    return RAGGIO * (0.855 + 0.145 * np.sin(np.pi * np.clip(z / LUNGA, 0, 1)))


def botte(c, x, y, gira):
    """Una botte da nave coricata, chiusa da tutte e due le parti: se entra acqua non tiene su niente."""
    def posa(p):
        a = np.cos(gira) * p[:, 0] - np.sin(gira) * p[:, 1], np.sin(gira) * p[:, 0] + np.cos(gira) * p[:, 1]
        return np.stack([x - LUNGA / 2 + p[:, 2], y + a[0], ASSE + a[1]], 1)

    doghe, grosso = (10 if orti.LONTANO else 18), 0.028
    for i in range(doghe):
        a0, largo = 2 * math.pi * i / doghe, 2 * math.pi / doghe

        def porta(p, a0=a0):
            r = pancia(p[:, 2]) - grosso + p[:, 1]
            a = a0 - p[:, 0] / RAGGIO
            return posa(np.stack([np.cos(a) * r, np.sin(a) * r, p[:, 2]], 1))

        pv.blocco(c, "scafo_miele", (largo * RAGGIO - 0.003, grosso, LUNGA), porta, 0.005, 0.30 if orti.LONTANO else 0.16, 0.0008, 0.0015,
                  DOGHE * c.a_caso(0.78, 1.15) * (1.05, 1, 0.94), fibra=2)
    # il buio dietro le fessure: senza, fra una doga e l'altra si vedeva la schiuma
    z = np.linspace(0.05, LUNGA - 0.05, 7)
    pv.tornito(c, [(0.0, 0.05), *((pancia(q) - 0.012, q) for q in z), (0.0, LUNGA - 0.05)], posa, "scafo_miele", DOGHE * 0.35, 24)
    for h in (0.022, 0.125, 0.285, 0.615, 0.775, 0.878):  # i cerchi: sei, larghi quattro dita, ribattuti fuori dal filo del legno
        largo = 0.019
        pv.tornito(c, [(pancia(h - largo) - 0.002, h - largo), (pancia(h - largo) + 0.010, h - largo), (pancia(h + largo) + 0.010, h + largo), (pancia(h + largo) - 0.002, h + largo)],
                   posa, "ferro", FERRO * c.a_caso(1.25, 1.7), 36)
        if not orti.LONTANO:
            for d in (0.0, 0.11):
                a = 0.6 + h * 9 + d
                dove = posa(np.array([[math.cos(a) * (pancia(h) + 0.010), math.sin(a) * (pancia(h) + 0.010), h]]))[0]
                verso = posa(np.array([[math.cos(a), math.sin(a), h]]))[0] - posa(np.array([[0.0, 0.0, h]]))[0]
                pv.tornito(c, [(0.011, -0.002), (0.009, 0.004), (0.0, 0.006)], lambda p, v=verso, d_=dove: p @ base_di(v) + d_, "ferro", FERRO * 1.5, 7)
    dentro = pancia(LUNGA) - grosso + 0.002
    for capo, z in ((0, 0.040), (1, LUNGA - 0.040 - 0.022)):
        n = 3 if orti.LONTANO else 5
        for i in range(n):
            x0, x1 = -dentro + 2 * dentro * i / n, -dentro + 2 * dentro * (i + 1) / n

            def fondo(p, x0=x0):
                u = np.clip(x0 + p[:, 0], -dentro, dentro)
                v = np.sqrt(np.maximum(dentro ** 2 - u ** 2, 1e-5))
                return posa(np.stack([u, (p[:, 1] / dentro - 1) * v, z + p[:, 2]], 1))

            pv.blocco(c, "scafo_miele", (x1 - x0 - 0.003, 2 * dentro, 0.022), fondo, 0.003, 0.3 if orti.LONTANO else 0.12, 0, 0.001, DOGHE * c.a_caso(0.9, 1.2), fibra=1)
        if not orti.LONTANO:  # la traversa che tiene insieme il fondo
            fuori = z - 0.016 if capo == 0 else z + 0.020
            pv.blocco(c, "scafo_miele", (2 * dentro - 0.05, 0.07, 0.018), lambda p: posa(p + (-dentro + 0.025, -0.035, fuori)), 0.004, 0.08, 0.001, 0.002, DOGHE * 0.95, fibra=0)


def base_di(n):
    n = np.asarray(n, float) / np.linalg.norm(n)
    u = np.cross(n, (0.31, 0.2, 0.93))
    u /= np.linalg.norm(u)
    return np.stack([u, np.cross(n, u), n])


def botti(c):
    for y in FILE_Y:
        for x in (-0.94, 0.0, 0.94):
            botte(c, x, y, c.a_caso(0, 6.28))


def legature(c):
    """Ogni legatura esce da sopra il corrente, scende ai due lati, gira sotto la botte e torna su: due giri accostati."""
    for y in FILE_Y:
        for x in (-0.94, 0.0, 0.94):
            for s in (-1, 1):
                for k in (-0.5, 0.5):
                    qui = x + s * 0.245 + k * 0.044
                    r = float(pancia(np.array(qui - x + LUNGA / 2))) + 0.016
                    cima = np.array([0.050, SOTTO_CORRENTI - ASSE + CORRENTE - 0.012])  # lo spigolo del corrente, visto dall'asse della botte
                    d = math.hypot(*cima)
                    tocca = math.atan2(cima[1], cima[0]) - math.acos(min(r / d, 1.0))  # da qui in giu' la corda appoggia al legno
                    a = np.linspace(tocca, -math.pi - tocca, 12 if orti.LONTANO else 22)
                    giro = np.stack([np.cos(a) * r, np.sin(a) * r], 1)
                    lato = np.linspace(cima + (0.016, 0), giro[0], 5)[:-1]
                    via = np.r_[[(0.0, cima[1] + 0.012)], lato, giro, (lato * (-1, 1))[::-1], [(0.0, cima[1] + 0.012)]]
                    storta = 0.010 * np.sin(np.linspace(0, 6, len(via)) + 9 * x + k)
                    pv.filo(c, np.c_[qui + storta, y + via[:, 0], ASSE + via[:, 1]], 0.0175, colore=CANAPA * c.a_caso(0.9, 1.1), k=4 if orti.LONTANO else 8)


def ritti(c):
    for x in RITTI_X:
        s = math.copysign(1, x)
        ritocca(c, lambda: trave(c, (x, RITTO_Y, SOTTO_CORRENTI - 0.06), (x, RITTO_Y, TESTA), 0.14, 0.14, LARICE * 0.96, (0, 1, 0), "larice_marea", spacchi=2, storta=0.003, tondo=0.022, passo=0.06),
                punti=smussa(TESTA, (x, RITTO_Y), 0.07))
        # il puntone: dal ritto al corrente della fila di botti, in diagonale, cosi' regge e non ingombra il passaggio
        alto, basso = np.array([x - s * 0.05, RITTO_Y - 0.05, 0.60]), np.array([x - s * 0.40, RITTO_Y - 0.40, -0.02])
        trave(c, alto, basso, 0.085, 0.085, LARICE * 0.90, (s * 0.7, -0.7, 0), "larice_marea", spacchi=1, storta=0.002)
        lungo = np.array([s, -1, 0]) / math.sqrt(2)  # i perni stanno in mezzo alla faccia del puntone
        for t in (0.13, 0.80):
            perno(c, alto + (basso - alto) * t + lungo * 0.0425, lungo, 0.016)
        braccio(c, x)
        perno(c, (x + s * 0.070, RITTO_Y, 0.10), (s, 0, 0), 0.022)


def braccio(c, x):
    """La staffa che abbraccia il ritto e porta l'anello, chiuso: la fune ci passa dentro e scorre, non e' legata."""
    y, z = FUNE
    quota = z + ANELLO - 0.018  # la fune posa in basso nell'anello, che le sta attorno
    scuro = FERRO * 1.35
    dietro, lato = RITTO_Y - 0.074, 0.074
    for s in (-1, 1):
        pv.blocco(c, "ferro", (0.008, y - ANELLO - 0.012 - dietro, 0.046), lambda p, s=s: p + ((x + s * lato * 1.0 - 0.004), dietro, quota - 0.023), 0.002, 0.07, 0.0008, 0.0012, scuro * c.a_caso(0.9, 1.1),
                  fibra=1)
        perno(c, (x + s * (lato + 0.004), RITTO_Y, quota), (s, 0, 0), 0.016)
    pv.blocco(c, "ferro", (2 * lato + 0.008, 0.008, 0.046), (x - lato - 0.004, dietro - 0.006, quota - 0.023), 0.002, 0.07, 0.0008, 0.0012, scuro, fibra=0)
    testa = y - ANELLO - 0.016
    pv.blocco(c, "ferro", (2 * lato + 0.008, 0.010, 0.046), (x - lato - 0.004, testa - 0.006, quota - 0.023), 0.002, 0.07, 0.0008, 0.0012, scuro, fibra=0)
    pv.anello(c, (0, 0, 0), ANELLO, 0.0105, lambda p: np.stack([x + p[:, 1], y + p[:, 0], quota + p[:, 2]], 1), "ferro", FERRO * 1.6, 28, 9)


def zattera(c):
    for fai in (assi, telaio, botti, legature, ritti):
        fai(c)
    for vecchio, nuovo in RINOMINA.items():
        for p, f, u, t, liscio in c.parti[vecchio]:
            if vecchio == "ferro":  # come nel pontile: il rugginoso porta gia' il suo scuro
                u, t = u * pv.LATI["ferro"] / pv.LATI[nuovo], np.clip(t / FERRO * 0.8, 0, 1)
            c.parti[nuovo].append((p, f, u, t, liscio))
        c.parti[vecchio] = []


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci({"Zattera": zattera}, 5300)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "zattera.glb"), **orti.FILE)
