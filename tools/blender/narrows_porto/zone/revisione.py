"""Revisione del porto in grigio (passo 0): zone vuote riempite, oggetti corretti, salti e arrampicate.

Chiamata da zone.py dopo le tre zone. Cosa e perche': design/levels/narrows/revisione-e-ampliamento.md; i numeri
dei punti sono quelli della pianta. Misure come in zone.py: x est, y verso la rupe, z in alto.
"""
import math

from shapely.geometry import Polygon, box

import pianta as P

BANCHINA, TERRAZZA, VELERIA, LOCANDA = 3.5, 10.5, 17.0, 23.0
ALTOPIANO, CENGIA, CAVA = 19.0, 0.5, 14.0
SACCHI = 18.0  # dove stanno i sacchi da colpire, al centro dello spiazzo dietro la veleria

pareti, scale, prove, argini, botole = [], [], {}, [], []


def costruisci(z):
    """z: il modulo zone.py, con i suoi pezzi e i suoi attrezzi."""
    altopiano(z)
    corderia(z)
    vedetta(z)
    niente_tetti(z)
    cengia(z)
    scaletta(z)
    cava(z)
    torre(z)
    spiaggia(z)
    porte(z)
    bordi(z)


def _parete(z, nome, x0, x1, y0, y1, z0, z1):
    """Parete da scalare: appigli segnati, un corpo a parte nel gioco."""
    pareti.append(dict(nome=nome, scatola=z.punto(x0, y1, z0) + z.punto(x1, y0, z1)))


def _scala(z, nome, piede, cima, verso, uscita, **altro):
    scale.append(dict(nome=nome, piede=z.punto(*piede), cima=z.punto(*cima), verso=[verso[0], -verso[1]], uscita=z.punto(*uscita), **altro))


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
    # l'acqua degli orti: la pioggia della strada esce da una gronda di pietra nel muro e si raccoglie qui
    z.scatola("vasca degli orti", 44.6, 46.8, 51.3, 52.46, q, q + 0.62, "muro")
    z.scatola("gronda della vasca", 45.55, 45.85, 51.95, 52.46, q + 1.75, q + 1.9, "muro")
    z.scatola("mucchio d'alghe", 46.3, 47.7, 37.1, 38.2, q, q + 0.5, "aiuola")  # il concime, portato su dalla spiaggia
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
    """2: la fune si torce sul fianco di ponente, lungo il parapetto e al riparo della vela; i sacchi
    hanno per se' tutto lo spiazzo dietro la veleria."""
    q = VELERIA
    z.scatola("ruota della corderia", 5.65, 7.25, 47.2, 47.8, q, q + 1.7, "legno")
    for y in (41.0, 43.0, 45.0):
        z.scatola("cavalletto della corderia", 5.95, 6.95, y, y + 0.14, q, q + 0.86, "legno")
    z.cilindro("fune in lavoro", (6.45, 47.2, q + 0.95), (6.45, 39.2, q + 0.9), 0.05, 0.05, "legno", 6)
    z.scatola("slitta della corderia", 5.8, 7.1, 37.9, 39.2, q, q + 1.05, "legno")
    # la ruota e la canapa stanno all'asciutto: una falda contro la rupe della locanda
    for x in (5.5, 8.0):
        z.scatola("tettoia della corderia", x, x + 0.16, 45.7, 45.86, q, q + 2.55, "legno")
    z.solido("tettoia della corderia", [(x, y, h + d) for x in (5.4, 8.36) for y, h in ((45.45, q + 2.5), (49.0, q + 3.4)) for d in (0, 0.14)], "tetto")
    # di traverso: davanti e dietro ai sacchi restano 7 m per spada, rincorsa, capriola e telecamera
    x = SACCHI
    for y in (42.9, 47.94):
        z.scatola("palco dei sacchi", x - 0.08, x + 0.08, y, y + 0.16, q, q + 2.7, "legno")
    z.scatola("palco dei sacchi", x - 0.08, x + 0.08, 42.7, 48.3, q + 2.7, q + 2.86, "legno")
    for y in (44.85, 46.15):
        z.cilindro("sacco da colpire", (x, y, q + 0.75), (x, y, q + 1.85), 0.26, 0.22, "vela", 10)
        z.cilindro("corda del sacco", (x, y, q + 1.85), (x, y, q + 2.7), 0.03, 0.03, "legno", 6)
    _prova(z, "Attraverso la corderia", (28.2, 39.4, VELERIA), (25.4, 40.5, q), (25.4, 45.5, q), (12.0, 45.5, q), (9.0, 44.0, q), (9.1, 34.7, q), (25.2, 34.7, q))


def vedetta(z):
    """3: chi avvista i banchi sta al riparo alla finestra bassa sul mare; col sole sale sul tetto, da cui
    si vedono porto, relitto e largo, e col corno chiama le barche."""
    q, x0, x1, y0, y1 = LOCANDA, -31.6, -27.2, 50.9, 54.9
    t, m = q + 2.75, 0.4
    # la rupe finiva a x -28: uno sperone di roccia porta la capanna, che prima sporgeva nel vuoto
    z.solido("sperone della vedetta", [(x, y, h) for h, a, b, c, d in ((14, -35.5, -27, 50.6, 58), (q, -33, -27, 50.2, 57))
                                       for x in (a, b) for y in (c, d)], "roccia")
    for p in z.pezzi:  # il pino ai piedi dei gradini sta piu' in la', come in harbour_pines.tres
        v = p.get("vertici")
        if p["nome"] in ("tronco", "chioma") and -30 < min(v[0::3]) < -26 or p["nome"] == "chioma" and max(v[0::3]) < -23.3:
            p["vertici"] = [round(c + (3.4, 0, -1.4)[i % 3], 3) for i, c in enumerate(v)]
    # muri: porta aperta a sud, verso il sentiero; finestra bassa a ponente, verso il mare
    z.scatola("capanna della vedetta", x0, x1, y1 - m, y1, q, t - 0.25, "muro")
    z.scatola("capanna della vedetta", x1 - m, x1, y0, y1 - m, q, t - 0.25, "muro")
    z.scatola("capanna della vedetta", x0, -30.1, y0, y0 + m, q, t - 0.25, "muro")
    z.scatola("capanna della vedetta", -28.8, x1 - m, y0, y0 + m, q, t - 0.25, "muro")
    z.scatola("capanna della vedetta", -30.1, -28.8, y0, y0 + m, q + 2.15, t - 0.25, "muro")
    for a, b, h0, h1 in ((y0 + m, 51.9, 0, 2.5), (53.7, y1 - m, 0, 2.5), (51.9, 53.7, 0, 0.75), (51.9, 53.7, 1.6, 2.5)):
        z.scatola("capanna della vedetta", x0, x0 + m, a, b, q + h0, q + h1, "muro")
    z.scatola("panca della vedetta", x0 + m, x0 + m + 0.42, 51.7, 53.9, q, q + 0.45, "legno")
    z.scatola("braciere della vedetta", -28.4, -27.9, 53.7, 54.2, q, q + 0.6, "muro")
    z.scatola("tetto della vedetta", x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, t - 0.25, t, "tetto")
    z.parapetto(x0 - 0.2, x1 + 0.2, y1 - 0.1, y1 + 0.2, t)
    z.parapetto(x0 - 0.2, x0 + 0.1, y0 - 0.2, y1 - 0.1, t)
    z.parapetto(x0 + 0.1, x1 + 0.2, y0 - 0.2, y0 + 0.1, t)
    z.parapetto(x1 - 0.1, x1 + 0.2, 52.2, y1 - 0.1, t)
    # gradini di pietra addossati al fianco di levante: si sale guardando il porto
    largo, asse = 1.2, x1 + 0.8
    z.scala("Gradini della vedetta", asse, 52.2 + 15 * z.PEDATA, q, 0, -1, largo, 16, t - q, q, "piano")
    z.scatola("Pianerottolo della vedetta", x1 + 0.2, x1 + 1.4, y0 - 0.2, 52.2, q, t, "piano")
    z.parapetto(x1 + 1.4, x1 + 1.65, y0 - 0.2, 52.2, t)
    z.parapetto(x1 + 0.2, x1 + 1.65, y0 - 0.45, y0 - 0.2, t)
    # il corno su un cavalletto di legno, nell'angolo che guarda il porto
    z.scatola("sostegno del corno", -29.75, -29.65, y0 + 0.2, y0 + 0.3, t, t + 1.45, "legno")
    z.scatola("sostegno del corno", -30.15, -29.25, y0 + 0.2, y0 + 0.3, t + 1.35, t + 1.45, "legno")
    z.cilindro("corno", (-30.1, y0 + 0.25, t + 1.2), (-29.3, y0 + 0.25, t + 1.2), 0.04, 0.1, "vela", 8)
    _prova(z, "In cima alla vedetta", (-24, 50.6, q), (-24.6, 57.6, q), (asse, 57.6, q), (asse, 51.7, t), (-28.2, 51.75, t), (-29.4, 52.8, t))
    # sul ciglio dello sperone un parapetto basso, che non chiude la vista
    z.parapetto(-33, -32.7, 50.6, 57, q, 0.5)
    z.parapetto(-32.7, -27, 56.9, 57.2, q, 0.5)
    _prova(z, "Dentro la vedetta", (-24, 49.8, q), (-29.45, 49.8, q), (-29.45, 52.6, q))
    z.luogo("Vedetta", -25.2, 51.2, q, 1, -0.2)


def niente_tetti(z):
    """11: in questo scenario sui tetti non si cammina. Fermano lei e non la telecamera; nel modello finito
    al loro posto c'e' qualcosa che si vede (`protezioni.py`, `scale_alte.py`): reti, graticci, muro piu' alto."""
    z.scatola("muro scala a valle", 26.6, 27.0, 27.8, 30.16, 14.7, 16.4, "muro")  # oltre la gronda della casa 3
    for nome, x0, x1, y0, y1, z0, z1 in (
            ("davanti alla veleria", 5, 27, 33.05, 33.35, VELERIA, VELERIA + 5.5),
            ("scala delle case", 26.65, 26.95, 25.4, 36.7, TERRAZZA, VELERIA + 5.5),
            ("davanti alla terrazza delle reti", 5, 24, 17.65, 17.95, TERRAZZA, TERRAZZA + 5.5),
            ("scala della porta, lato loggia", 23.55, 23.95, 17, 23, 6, TERRAZZA + 5.5),
            ("scala della porta, sopra il deposito del sale", 23.65, 23.95, 9.9, 17, 6.8, TERRAZZA + 5.5),
            ("scala della porta, lato rimessa", 27.05, 27.35, 9.9, 23, 6, TERRAZZA + 5.5),
            ("testa della scala, sopra la rimessa", 27, 30, 22.65, 22.95, TERRAZZA, TERRAZZA + 5.5),
            ("sopra la tettoia dei cavatori", 53.9, 58.9, 41.1, 46.1, 16.8, ALTOPIANO + 5.5)):
        argini.append(dict(nome="Argine " + nome, scatola=z.punto(x0, y1, z0) + z.punto(x1, y0, z1)))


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


def scaletta(z):
    """Accanto al montacarichi: tre rampe a pioli e due ripiani in una nicchia dietro il pozzo, per non restare mai
    chiusi sotto. La botola in cortile si apre da sotto, come il montacarichi: resta una scorciatoia da guadagnare."""
    x0, x1, y0, y1, sala, basso, alto = 4.9, 8.1, 63.0, 65.4, z.SALA, 8.2, 15.6
    sud, nord, filo = 63.7, 64.75, 6.5  # le due corsie e il piano dei pioli
    rupe = ("Piano della locanda",)
    z.taglia(rupe, x0, x1, y0, y1, basso - 0.2, LOCANDA - 0.6)
    z.taglia(rupe, 6.45, 7.75, 63.08, 64.32, LOCANDA - 0.6, LOCANDA)
    z.scatola("ripiano della scaletta", x0, filo - 0.05, y0, y1, basso - 0.16, basso, "legno")
    z.scatola("ripiano della scaletta", filo + 0.05, x1, y0, y1, alto - 0.16, alto, "legno")
    z.scatola("assito della scaletta", x0, filo - 0.05, y0 - 0.08, y0, basso, 10.0, "legno")  # di la' si cade nella sala
    for q in (basso, alto):
        z.scatola("montante della scaletta", filo - 0.06, filo + 0.06, 64.14, 64.30, q, q + 1.05, "legno")
    z.scatola("ringhiera della botola", 6.45, 7.86, 64.36, 64.44, LOCANDA, LOCANDA + 1.0, "legno")
    z.scatola("ringhiera della botola", 7.78, 7.86, 63.0, 64.36, LOCANDA, LOCANDA + 1.0, "legno")
    botole.append(dict(nome="Botola della scaletta", centro=z.punto(7.1, 63.7, LOCANDA - 0.05), misure=[1.3, 0.1, 1.24], gradi=0.0,
                       apre=z.punto(7.4, 64.2, alto + 1.0), grata=True, modello=dict(nodo="Scaletta", chiuso="BotolaChiusa", aperto="BotolaAperta")))
    _scala(z, "Scaletta, prima rampa", (filo, sud, sala), (filo, sud, basso), (1, 0), (5.6, sud, basso))
    _scala(z, "Scaletta, seconda rampa", (filo, nord, basso), (filo, nord, alto), (-1, 0), (7.5, nord, alto))
    _scala(z, "Scaletta, terza rampa", (filo, sud, alto), (filo, sud, LOCANDA), (1, 0), (5.6, sud + 0.1, LOCANDA), dopo="Botola della scaletta")
    _prova(z, "Su per la scaletta del pozzo", (9.2, 61, sala), (9.0, sud, sala), (5.6, sud, basso), (5.5, nord, basso), (7.5, nord, alto), (7.5, sud, alto),
           (5.6, sud + 0.1, LOCANDA), (3.4, 62, LOCANDA))


def cava(z):
    """14: una lastra in piu' sull'ultimo blocco porta il gradone a portata di mano."""
    z.scatola("lastra sul blocco", 62.5, 64.5, 42.8, 46, 16.5, 16.9, "tetto")
    _prova(z, "Su per i blocchi della cava", (68, 45, CAVA), (65.7, 45, 15.25), (63.6, 45, 16.9), (63.6, 47.2, ALTOPIANO))


def torre(z):
    """15: la torre e la scala a giro stanno in pianta.py; qui la prova di chi sale e gira intorno al fuoco."""
    (cx, cy), q = P.TORRE[:2], P.TORRE_PIANO
    giro = [(cx + 2.1 * math.cos(math.radians(g)), cy + 2.1 * math.sin(math.radians(g)), q) for g in (0, 45, 90, 135, 180, 225, 270)]
    _prova(z, "In cima alla torre", (0.6, 4, 4.3), (-1.05, 4, 5.4), *P.GIRO.cammino(), *giro)


def spiaggia(z):
    """16: prima arrampicata sugli anelli d'ormeggio. Le barche (4, 6, 7) arrivano finite dal porto: pianta.barche."""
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
