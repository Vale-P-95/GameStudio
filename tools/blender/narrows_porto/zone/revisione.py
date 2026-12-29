"""Revisione del porto in grigio (passo 0): zone vuote riempite, oggetti corretti, salti e arrampicate.

Chiamata da zone.py dopo le tre zone. Cosa e perche': design/levels/narrows/revisione-e-ampliamento.md; i numeri
dei punti sono quelli della pianta. Misure come in zone.py: x est, y verso la rupe, z in alto.
"""
import math

from shapely.geometry import Polygon, box

BANCHINA, TERRAZZA, VELERIA, LOCANDA = 3.5, 10.5, 17.0, 23.0
ALTOPIANO, CENGIA, CAVA, SPERONE, BALCONE = 19.0, 0.5, 14.0, 5.6, 14.0

pareti, scale, prove = [], [], {}


def costruisci(z):
    """z: il modulo zone.py, con i suoi pezzi e i suoi attrezzi."""
    altopiano(z)
    corderia(z)
    vedetta(z)
    tetti(z)
    cengia(z)
    cava(z)
    torre(z)
    spiaggia(z)
    porte(z)
    bordi(z)


def _parete(z, nome, x0, x1, y0, y1, z0, z1):
    """Parete da scalare: appigli segnati, un corpo a parte nel gioco."""
    pareti.append(dict(nome=nome, scatola=z.punto(x0, y1, z0) + z.punto(x1, y0, z1)))


def _scala(z, nome, piede, cima, verso, uscita):
    scale.append(dict(nome=nome, piede=z.punto(*piede), cima=z.punto(*cima), verso=[verso[0], -verso[1]], uscita=z.punto(*uscita)))


def _prova(z, nome, *tappe):
    """Le tappe che Wren percorre nelle prove: x, y, quota ed eventualmente "salta" per arrivarci con un salto."""
    prove[nome] = [dict(punto=z.punto(*t[:3]), salta=len(t) > 3) for t in tappe]


def _muro(z, a, b, quota, alto=1.0, ferma=True):
    """Muretto dritto fra due punti qualsiasi."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / d * 0.2, (b[0] - a[0]) / d * 0.2
    pianta = [(p[0] + k * nx, p[1] + k * ny) for p in (a, b) for k in (-1, 1)]
    z.solido("parapetto", [(x, y, q) for x, y in pianta for q in (quota - 0.3, quota + alto)], "muro")
    if ferma:
        z.solido("ferma al parapetto", [(x, y, q) for x, y in pianta for q in (quota + alto, quota + z.FERMA)], None)


def altopiano(z):
    """1 e 13: orti della locanda, rastrelliere del pesce, due vie verso veleria e strada."""
    q = ALTOPIANO
    # tre muretti a secco da scavalcare; il varco cambia lato, cosi' si passa anche camminando
    for y, x0, x1 in ((24.5, 32.6, 42.0), (30.0, 34.8, 47.0), (35.5, 32.6, 46.0)):
        z.scatola("muretto dell'orto", x0, x1, y - 0.22, y + 0.22, q, q + 0.8, "muro")
        for k in range(2):
            z.scatola("aiuola", x0 + 0.4, x1 - 0.4, y + 1.5 + 1.5 * k, y + 2.4 + 1.5 * k, q, q + 0.16, "aiuola")
    for x in (33.0, 38.2, 43.4):  # controvento, lungo il ciglio di ponente della strada
        for y in (44.6, 47.2):
            for k in (0.0, 3.6):
                z.scatola("rastrelliera del pesce", x + k, x + k + 0.12, y, y + 0.12, q, q + 1.9, "legno")
            for h in (0.9, 1.75):
                z.scatola("rastrelliera del pesce", x, x + 3.72, y + 0.02, y + 0.1, q + h, q + h + 0.07, "legno")
    # la scesa dalla strada della cava: varco nel parapetto e parete segnata
    z.taglia(("parapetto", "ferma al parapetto"), 49.2, 50.8, 52, 53, 22, 26)
    _parete(z, "Parete dell'altopiano", 49.2, 50.8, 52.3, 52.46, q, LOCANDA)
    # sul vuoto sopra la rimessa e sopra lo scivolo dei blocchi
    z.parapetto(30, 41.4, 18.75, 19.15, q)
    _muro(z, (41.3, 19.0), (50.2, 31.45), q)
    z.parapetto(30, 30.4, 19.15, 36.7, q)
    _prova(z, "Dalla veleria all'altopiano e alla strada", (28.5, 39.4, VELERIA), (31.2, 39.4, q), (33.6, 40.6, q), (50, 41.5, q), (50, 51.6, q), (50, 53.6, LOCANDA))
    _prova(z, "Giu' dalla strada, fra gli orti", (50, 54.2, LOCANDA), (50, 50.6, q), (37.5, 42.4, q), (37.5, 33.6, q), (37.5, 28, q), (37.5, 22.3, q))


def corderia(z):
    """2: serve una striscia lunga e dritta; i sacchi appesi sono i primi colpi senza avversario."""
    q = VELERIA
    z.scatola("ruota della corderia", 6.6, 7.2, 46.5, 48.1, q, q + 1.7, "legno")
    for x in (11.0, 14.6, 18.2):
        z.scatola("cavalletto della corderia", x, x + 0.14, 46.8, 47.8, q, q + 0.86, "legno")
    z.cilindro("fune in lavoro", (7.2, 47.3, q + 0.95), (21.6, 47.3, q + 0.9), 0.05, 0.05, "legno", 6)
    z.scatola("slitta della corderia", 21.6, 22.9, 46.6, 48.0, q, q + 1.05, "legno")
    for x in (12.0, 16.6):
        z.scatola("palco dei sacchi", x, x + 0.16, 43.3, 43.46, q, q + 2.7, "legno")
    z.scatola("palco dei sacchi", 11.8, 16.96, 43.3, 43.46, q + 2.7, q + 2.86, "legno")
    for x in (13.4, 15.2):
        z.cilindro("sacco da colpire", (x, 43.38, q + 0.75), (x, 43.38, q + 1.85), 0.26, 0.22, "vela", 10)
    _prova(z, "Attraverso la corderia", (28.2, 39.4, VELERIA), (25.4, 40.5, q), (25.4, 44.9, q), (7.8, 44.9, q))


def vedetta(z):
    """3: la capanna di chi avvista i banchi; si guarda dal tetto, che da' sul porto."""
    q, x0, x1, y0, y1 = LOCANDA, -30.6, -27.2, 50.9, 54.1
    z.scatola("capanna della vedetta", x0, x1, y0, y1, q, q + 2.5, "muro")
    z.scatola("tetto della vedetta", x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, q + 2.5, q + 2.75, "tetto")
    z.scatola("porta della vedetta", x0 + 1.1, x0 + 2.1, y0 - 0.06, y0, q, q + 2.1, "legno")
    t = q + 2.75
    z.parapetto(x0 - 0.2, x1 + 0.2, y1 - 0.1, y1 + 0.2, t)
    z.parapetto(x0 - 0.2, x0 + 0.1, y0 - 0.2, y1 - 0.1, t)
    z.parapetto(x0 + 0.1, x1 + 0.2, y0 - 0.2, y0 + 0.1, t)
    z.parapetto(x1 - 0.1, x1 + 0.2, y0 + 0.1, 51.7, t)
    z.parapetto(x1 - 0.1, x1 + 0.2, 53.1, y1 - 0.1, t)
    _scala(z, "Scala della vedetta", (x1 + 0.26, 52.4, q), (x1 + 0.26, 52.4, t), (1, 0), (x1 - 0.7, 52.4, t))
    _prova(z, "In cima alla vedetta", (-24, 50.6, q), (-25.4, 52.4, q), (x1 - 0.7, 52.4, t))
    z.luogo("Vedetta", -25.2, 51.2, q, 1, -0.2)


def tetti(z):
    """11: dalla veleria alla banchina senza scale. Assi da conciatetti segnano la strada."""
    z.taglia(("ferma al parapetto",), 15.0, 18.0, 32.9, 33.5, 17.9, 18.4)
    z.taglia(("ferma al parapetto",), 18.5, 20.0, 17.5, 18.1, 11.4, 11.9)

    def asse(x, y0, z0, y1, z1, largo=0.6):
        z.solido("asse da conciatetti", [(x + k * largo / 2, y, q + h) for k in (-1, 1) for y, q in ((y0, z0), (y1, z1)) for h in (-0.05, 0.06)], "legno")
        passi = int(abs(y1 - y0) / 0.6)
        for i in range(1, passi):
            t = i / passi
            y, q = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            z.scatola("listello", x - largo / 2, x + largo / 2, y - 0.03, y + 0.03, q + 0.02, q + 0.075, "legno")

    asse(16.5, 32.8, 16.93, 29.1, 19.4)
    asse(24.0, 29.1, 17.0, 25.5, 14.97)
    asse(19.2, 17.2, 9.2, 13.5, 11.0)
    # chi salta dal tetto della rimessa non deve passare oltre il cancello dello scivolo
    z.scatola("limite del cancello", 40.0, 40.25, 2.0, 10.0, 6.1, 14, None)
    z.scatola("limite del cancello", 40.0, 40.25, 10.0, 18.7, 6.3, 18.7, None)
    _prova(z, "La via dei tetti", (16.5, 34.6, VELERIA), (16.5, 31.2, 18.0), (16.5, 29.1, 19.4), (22.4, 29.1, 17.0), (24, 28.8, 16.9), (22.4, 23.4, TERRAZZA),
           (19.25, 20.6, TERRAZZA), (19.25, 16.4, 9.6), (19.25, 13.5, 11.0), (23.4, 10.7, 9.6), (25.2, 10.4, 7.9), (25.2, 8.4, BANCHINA))


def cengia(z):
    """12: masso da scavalcare, varco da saltare, scala di corda alla terrazza delle reti."""
    z.pezzi[:] = [p for p in z.pezzi if p["nome"] != "Cengia"]
    orlo = Polygon([(1.3, 14.2), (0.9, 19), (1.5, 24), (0.1, 28.5), (0.2, 33), (1.4, 37), (1.0, 43), (0.6, 49.1), (5, 49.1), (5, 14.2)])
    z.prisma("Cengia", orlo.difference(box(-1, 35.8, 6, 37.6)), z.FONDO, CENGIA, "roccia")
    y0, y1 = -37.6, -35.8
    z.pezzi[:] = [p for p in z.pezzi if not (p["nome"] == "cordolo" and max(p["vertici"][2::3]) > y0 and min(p["vertici"][2::3]) < y1)]
    z.solido("masso caduto", [(x, y, q) for x, y, q in ((1.0, 21.7, 0), (5, 21.6, 0), (1.0, 22.5, 0), (5, 22.4, 0), (1.3, 21.75, 1.36), (5, 21.7, 1.44), (1.3, 22.35, 1.36), (5, 22.3, 1.44))], "roccia")
    z.taglia(("parapetto", "ferma al parapetto"), 4.9, 5.5, 27.3, 28.7, 10, 12.5)
    _scala(z, "Scala di corda", (4.9, 28, CENGIA), (4.9, 28, TERRAZZA), (-1, 0), (6.1, 28, TERRAZZA))
    z.percorsi["Alla cengia"]["mosse"] = True
    _prova(z, "Lungo la cengia", (2.85, 14.9, CENGIA), (2.9, 20, CENGIA), (2.9, 25, CENGIA), (2.9, 34, CENGIA), (2.9, 39.2, CENGIA, "salta"), (2.9, 48, CENGIA))
    _prova(z, "Ritorno per la cengia", (2.9, 48, CENGIA), (2.9, 39.4, CENGIA), (2.9, 34.2, CENGIA, "salta"), (2.9, 24.6, CENGIA), (2.9, 19.6, CENGIA))
    _prova(z, "Su per la scala di corda", (3.0, 28, CENGIA), (6.1, 28, TERRAZZA))


def cava(z):
    """14: una lastra in piu' sull'ultimo blocco porta il gradone a portata di mano."""
    z.scatola("lastra sul blocco", 62.5, 64.5, 42.8, 46, 16.5, 16.9, "tetto")
    _prova(z, "Su per i blocchi della cava", (68, 45, CAVA), (65.7, 45, 15.25), (63.6, 45, 16.9), (63.6, 47.2, ALTOPIANO))


def torre(z):
    """15: i pioli di chi cura il fuoco, dal ripiano accanto alla porta alla lanterna."""
    z.taglia(("muro scala della torre",), -1.7, -0.7, 2.9, 3.3, 3, 7)
    z.prisma("ripiano dei pioli", Polygon([(-3.4, 0.6), (-0.7, 0.6), (-0.7, 3.2), (-1.6, 3.2), (-1.8, 2.9), (-3.4, 1.32)]), SPERONE - 0.35, SPERONE, "piano")
    z.parapetto(-3.4, -0.7, 0.35, 0.6, SPERONE)
    z.parapetto(-0.7, -0.45, 0.35, 3.2, SPERONE)
    z.parapetto(-3.65, -3.4, 0.35, 1.3, SPERONE)
    c, s = (-4.5, 4.0), math.sqrt(0.5)
    _scala(z, "Pioli della torre", (c[0] + 2.75 * s, c[1] - 2.75 * s, SPERONE), (c[0] + 2.75 * s, c[1] - 2.75 * s, BALCONE), (s, -s), (c[0] + 1.25 * s, c[1] - 1.25 * s, BALCONE))
    for i in range(8):  # balaustra fra le colonne, aperta solo dove arrivano i pioli
        if i == 7:
            continue
        a, b = (math.radians(45 * i + k) for k in (-22.5, 22.5))
        punti = [(c[0] + 2.2 * math.cos(t) * r, c[1] + 2.2 * math.sin(t) * r) for t in (a, b) for r in (0.94, 1.0)]
        z.solido("balaustra della torre", [(x, y, q) for x, y in punti for q in (BALCONE, BALCONE + 1.0)], "muro")
        z.solido("ferma al parapetto", [(x, y, q) for x, y in punti for q in (BALCONE + 1.0, BALCONE + 1.3)], None)
    _prova(z, "In cima alla torre", (0.6, 4, 4.3), (-1.25, 4, 5.4), (-1.2, 2.3, SPERONE), (c[0] + 1.25 * s, c[1] - 1.25 * s, BALCONE),
           (c[0] + 1.3 * s, c[1] + 1.3 * s, BALCONE))
    z.luogo("Piede dei pioli", -1.2, 1.8, SPERONE, -1, 0.3)


def spiaggia(z):
    """4, 6, 7 e 16: barche dove servono, prima arrampicata sugli anelli d'ormeggio."""
    z.pezzi[:] = [p for p in z.pezzi if p["nome"] not in ("barca a vela", "albero", "barca a remi")]
    # in secca sotto il gancio, stiva aperta: la cesta scende dentro
    x0, x1, y0, y1 = 4.6, 11.4, -4.2, -2.0
    z.scatola("barca a vela", x0 + 0.9, x1 - 0.6, y0 + 0.15, y1 - 0.15, 0.35, 0.5, "legno")
    for a, b in ((y0, y0 + 0.15), (y1 - 0.15, y1)):
        z.scatola("barca a vela", x0 + 0.9, x1 - 0.6, a, b, 0.35, 1.7, "legno")
    z.solido("barca a vela", [(x0, -3.1, 1.95), (x0 + 0.5, -3.1, 0.35)] + [(x0 + 0.95, y, q) for y in (y0, y1) for q in (0.35, 1.7)], "legno")
    z.scatola("barca a vela", x1 - 0.6, x1, y0 + 0.2, y1 - 0.2, 0.35, 1.8, "legno")
    z.scatola("barca a vela", x1 - 1.9, x1 - 0.6, y0 + 0.15, y1 - 0.15, 1.45, 1.6, "legno")
    z.scatola("albero", 10.1, 10.28, -3.19, -3.01, 0.5, 6.4, "legno")
    for x in (6.6, 9.8):  # puntelli e chiglia
        for y, d in ((y0, -0.35), (y1, 0.35)):
            z.cilindro("puntello", (x, y + d, 0), (x, y, 1.2), 0.07, 0.07, "legno", 6)
        z.scatola("trave sotto la chiglia", x - 0.12, x + 0.12, y0 + 0.4, y1 - 0.4, 0, 0.35, "legno")

    # la barca a remi sulle guide dello scivolo, pronta a scendere (pendenza 1 su 4)
    def sullo_scivolo(y):
        return BANCHINA - (4 - y) * 0.25
    z.solido("barca a remi", [(x, y, sullo_scivolo(y) + h) for x, y, h in ((33.1, 1.6, 0.12), (33.9, 1.6, 0.12), (33.1, -1.4, 0.12), (33.9, -1.4, 0.12), (32.75, 1.8, 0.72),
                                                                          (34.25, 1.8, 0.72), (32.75, -1.2, 0.72), (34.25, -1.2, 0.72), (33.5, -2.2, 0.8))], "legno")
    for x in (32.7, 34.18):
        z.solido("guida dello scivolo", [(x + k, y, sullo_scivolo(y) + h) for k in (0, 0.12) for y in (-9, 3.8) for h in (-0.05, 0.08)], "legno")
    _parete(z, "Anelli d'ormeggio", 2.0, 3.7, -0.16, 0.0, -0.1, BANCHINA)
    _prova(z, "Su per gli anelli d'ormeggio", (2.85, -2.4, 0.0), (2.85, 1.3, BANCHINA))


def porte(z):
    """9: chi resta chiuso si vede che e' chiuso."""
    for nome, x0, x1, y, q in (("Casa 1", 9.7, 11.3, 25.54, TERRAZZA), ("Casa 3", 23.2, 24.8, 25.54, TERRAZZA)):
        for h in (0.75, 1.55):
            z.scatola("sbarra della porta, " + nome, x0, x1, y - 0.12, y, q + h, q + h + 0.14, "legno")
    z.scatola("sbarra della porta del sale", 23.56, 23.66, 15.6, 17.1, 7.6, 7.74, "legno")


def bordi(z):
    """10: dove si cade per davvero ci vuole un parapetto."""
    z.parapetto(5, 5.4, 33.4, 49, VELERIA)
    z.parapetto(1, 1.4, 55, 66, LOCANDA)
