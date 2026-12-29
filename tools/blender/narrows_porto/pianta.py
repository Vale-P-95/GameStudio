"""Porto di The Narrows in grigio: misure, percorsi e passaggi liberi.

Unica fonte delle misure del nuovo porto (metri; x est, y verso la rupe, z in alto,
0 = sabbia con la bassa marea). Senza Blender espone solo i dati, usati da disegna.py.
Con bpy costruisce il modello, misura i percorsi e rende le viste:

    python pianta.py CARTELLA_DI_USCITA
"""
import json
import math
import sys

BANCHINA, TERRAZZA, VELERIA, LOCANDA = 3.5, 10.5, 17.0, 23.0
SALE = 6.7  # pavimento del deposito del sale, sopra la loggia
RAGGIO_WREN = 0.35

# nome: (x0, x1, y0, y1, pavimento, gronda, colmo, asse del colmo)
EDIFICI = {
    "Loggia del pesce": (9.5, 23.5, 10.0, 17.0, BANCHINA, 9.1, 11.0, "x"),
    "Rimessa delle barche": (29.0, 39.0, 10.0, 18.0, BANCHINA, 7.7, 11.0, "x"),
    "Casa 1": (8.0, 13.0, 25.6, 32.6, TERRAZZA, 18.5, 21.0, "y"),
    "Casa 2": (13.6, 21.0, 25.6, 32.6, TERRAZZA, 16.8, 19.4, "x"),
    "Casa 3": (21.6, 26.4, 25.6, 32.6, TERRAZZA, 14.8, 17.0, "x"),
    "Veleria": (10.0, 24.0, 36.0, 42.0, VELERIA, 20.4, 22.6, "x"),
    "Locanda": (11.0, 25.0, 55.0, 64.0, LOCANDA, 28.5, 32.5, "x"),
}

STANZA_CASA_2 = (13.95, 20.65, 26.1, 33.6)  # dentro i muri: x0, x1, y0, y1; il fondo è scavato sotto il piano della veleria
FONDO_RIMESSA = 18.35  # faccia interna del muro di fondo, scavato nella rupe; la falda del tetto ci arriva già
BOTOLA_SALE = (17.56, 18.76, 14.3, 15.5)  # fra la loggia e il deposito del sale
FONDO_LOGGIA = 17.4  # scavato sotto la terrazza delle reti
PORTE = {"Casa 2": (1.46, 2.54)}  # larghezza e altezza nel muro: col telaio di legno resta un passaggio di 1,30 x 2,45; le altre porte sono 1,2 x 2,2
SPALLA_CASA = 0.42  # quanto della spalla della porta è della stanza: il muro di fuori fa il resto
SOPPALCO = LOCANDA + 3.52  # il piano dei letti della locanda: sotto la trave di bordo restano 3,20 m
VANO_LOCANDA = (17.22, 18.78, LOCANDA - 0.03, LOCANDA + 2.59)  # col telaio un passaggio di 1,40 x 2,50, a due ante
FINESTRE_LOCANDA = {  # x0, x1, z0, z1 sulla facciata; y0, y1, z0, z1 a ponente
    "basse": ((12.9, 14.1, LOCANDA + 0.95, LOCANDA + 2.2), (15.15, 16.25, LOCANDA + 0.95, LOCANDA + 2.2), (20.4, 21.9, LOCANDA + 0.95, LOCANDA + 2.2)),
    "alte": ((15.4, 16.5, LOCANDA + 3.75, LOCANDA + 4.95), (20.6, 21.7, LOCANDA + 3.75, LOCANDA + 4.95)),
    "ovest": ((55.75, 56.75, LOCANDA + 0.95, LOCANDA + 2.2), (59.0, 60.2, LOCANDA + 4.25, LOCANDA + 5.2)),
}

# nome: (x0, x1, y0, y1, quota)
PIANI = {
    "Banchina": (0.0, 26.5, 0.0, 10.0, BANCHINA),
    "Banchina, testa della scala": (26.5, 29.0, 4.62, 10.0, BANCHINA),
    "Soglia della porta": (23.5, 29.0, 10.0, 10.8, BANCHINA),
    "Piazzale della rimessa": (29.0, 40.0, 4.0, 10.0, BANCHINA),
    "Spalla dello scivolo": (29.0, 31.0, 0.0, 4.0, BANCHINA),
    "Terrazza delle reti": (5.0, 24.0, 17.6, 33.0, TERRAZZA),
    "Testa della scala": (24.0, 30.0, 23.04, 33.0, TERRAZZA),
    "Piano della veleria": (5.0, 27.0, 33.0, 49.0, VELERIA),
    "Pianerottolo della veleria": (27.0, 31.0, 36.7, 42.0, VELERIA),
    "Piano della locanda": (1.0, 27.0, 49.0, 66.0, LOCANDA),
    "Uscita a piedi": (27.0, 48.0, 52.46, 56.0, LOCANDA),
    "Promontorio": (-33.0, -13.0, 45.0, 62.0, LOCANDA),
}

# nome: (x, y di partenza, quota di partenza, direzione, larghezza, alzate, altezza totale, pedata)
SCALE = {
    "Scala sull'acqua": (27.75, -0.7, 0.0, "y", 2.5, 20, 3.5, 0.28),
    "Porta, prima rampa": (25.5, 10.8, BANCHINA, "y", 3.0, 18, 3.2, 0.28),
    "Porta, seconda rampa": (25.5, 17.16, SALE, "y", 3.0, 22, 3.8, 0.28),
    "Case, prima rampa": (28.25, 25.4, TERRAZZA, "y", 2.5, 18, 3.2, 0.28),
    "Case, seconda rampa": (28.25, 31.66, 13.7, "y", 2.5, 19, 3.3, 0.28),
    "Alta, prima rampa": (28.25, 42.0, VELERIA, "y", 2.5, 17, 3.0, 0.28),
    "Alta, seconda rampa": (28.25, 47.98, 20.0, "y", 2.5, 17, 3.0, 0.28),
    "Scala della torre": (1.7, 4.0, BANCHINA, "-x", 1.6, 12, 2.1, 0.30),
    "Scala della locanda": (19.66, 62.70, LOCANDA, "-x", 1.28, 18, 3.52, 0.28),
    "Gradini della gru": (2.95, 3.4, BANCHINA, "x", 1.2, 8, 1.4, 0.28),
}

# pianerottoli fra due rampe: (x0, x1, y0, y1, quota)
PIANEROTTOLI = {
    "Pianerottolo del sale": (24.0, 27.0, 15.56, 17.16, SALE),
    "Pianerottolo delle case": (27.0, 29.5, 30.16, 31.66, 13.7),
    "Pianerottolo alto": (27.0, 29.5, 46.48, 47.98, 20.0),
}

# il muro a destra della scala della porta scende con i gradini, come nella tavola: (y0, y1, cima)
def muro_scala_est():
    """Tratti lunghi quattro gradini, con la cima 1,1 m sopra il gradino più alto di ciascuno."""
    tratti = []
    for nome in ("Porta, prima rampa", "Porta, seconda rampa"):
        _, y, z, _, _, alzate, alto, pedata = SCALE[nome]
        for i in range(0, alzate - 1, 4):
            a, b = y + i * pedata, y + min(i + 4, alzate) * pedata
            tratti.append((a, b, z + alto * min(i + 4, alzate) / alzate + 1.1))
    # il pianerottolo segue la fine della prima rampa; l'ultimo tratto arriva alla terrazza
    pieni = []
    for k, (a, _, cima) in enumerate(tratti):
        pieni.append((a, tratti[k + 1][0] if k + 1 < len(tratti) else 23.04, min(cima, TERRAZZA + 1.0)))
    return pieni


PORTA_CIMA = 7.9  # cima del muro sopra l'arco della porta del porto

TORRE = (-5.0, 4.0, 3.4, 22.7)  # centro, mezza larghezza alla base (in mezzo al lato), quota della cima
# mezza larghezza sotto le mensole, dove cominciano; mezza larghezza e quota della galleria; gronda, colmo
TORRE_COLLO, TORRE_MENSOLE, TORRE_GALLERIA, TORRE_PIANO, TORRE_GRONDA, TORRE_COLMO = 2.8, 16.3, 3.4, 17.5, 20.44, 22.0
# il ripiano accanto alla porta, da cui si legge la tavola di marea: x0, x1, y0, y1, quota
RIPIANO = (-3.6, -0.45, 0.0, 3.2, 5.6)
LATO_VARCO, VARCO = 7, 0.52  # il lato della balaustra dove arriva la scala a giro, e mezza larghezza del varco
SCALE_A_PIOLI = {}  # nome: piede, cima, da che parte guarda, dove si arriva


class GIRO:
    """La scala di pietra che gira intorno alla torre: gradi intorno all'asse, 0 la porta, 90 il paese, 270 il mare."""

    GRADINI, DA, A, ARRIVO = 60, 14.0, 304.0, 326.0
    LARGA, IN_CIMA = 1.15, 4.62  # quanto sporge la lastra dal muro; in cima, la distanza dall'asse
    ALZATA, PASSO = (TORRE_PIANO - RIPIANO[4]) / GRADINI, (A - DA) / GRADINI
    BASE, FINE_BASE = 1.05, 256.0  # quanto è spesso il muro sotto i gradini, e dove si ferma: da lì in poi un arco e un peduccio
    ROVINA = {31: 0.98, 32: 0.74, 33: 0.62, 34: 0.60, 35: 0.70, 36: 0.92}  # gradino: quanto ne resta contro il muro

    @staticmethod
    def punto(g, ap, z):
        """Un punto a `g` gradi e a distanza `ap` dall'asse, misurata in mezzo al lato dell'ottagono."""
        r = ap / math.cos(math.radians((g + 22.5) % 45 - 22.5))
        return (TORRE[0] + math.cos(math.radians(g)) * r, TORRE[1] + math.sin(math.radians(g)) * r, z)

    @staticmethod
    def muro(z):
        return max(TORRE[2] - (z - RIPIANO[4]) * (TORRE[2] - TORRE_COLLO) / (TORRE_MENSOLE - RIPIANO[4]), TORRE_COLLO)

    @classmethod
    def quota(cls, i):
        return RIPIANO[4] + (i + 1) * cls.ALZATA

    @classmethod
    def facciata(cls, z):
        """La faccia del muro che porta i gradini: parallela al fusto, fino al fondale. Accetta anche liste di quote."""
        import numpy as np
        return np.maximum(TORRE[2] - (np.asarray(z, float) - RIPIANO[4]) * (TORRE[2] - TORRE_COLLO) / (TORRE_MENSOLE - RIPIANO[4]), TORRE_COLLO) + cls.BASE

    @classmethod
    def linea(cls, g):
        """La pendenza della scala: passa sotto le lastre, dal pianerottolo alla galleria."""
        return RIPIANO[4] + (g - cls.DA) / cls.PASSO * cls.ALZATA

    @classmethod
    def spicchi_della_base(cls):
        """Il muro sotto i gradini in pezzi pieni: da quanti gradi a quanti, la quota della cima ai due capi e quanto cala verso l'orlo."""
        cala = {168.75: 0.25, 180.0: 0.70, 191.25: 0.10}  # dove il cordone è caduto resta il pietrame in pendenza
        tagli = [cls.DA] + [q for q in (22.5 + 45 * k for k in range(6))] + [cls.FINE_BASE]
        for a, b in zip(tagli[:-1], tagli[1:]):
            n = max(1, round((b - a) / 11))
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                yield p, q, cls.linea(p) - 0.22, cls.linea(q) - 0.22, cala.get(p, 0.0), cala.get(q, 0.0)

    @classmethod
    def nella_base(cls, x, y, z, margine=0.25):
        """Vero se il punto sta dentro il muro che porta la scala: lì non cresce niente."""
        g = math.degrees(math.atan2(y - TORRE[1], x - TORRE[0])) % 360
        ap = math.hypot(x - TORRE[0], y - TORRE[1]) * math.cos(math.radians((g + 22.5) % 45 - 22.5))
        return cls.DA - 6 < g < cls.FINE_BASE and ap < float(cls.facciata(z)) + margine

    @classmethod
    def orlo(cls, z):
        """Fin dove arriva la lastra: in cima si allunga, così la testa resta fuori dalle mensole della galleria."""
        k = min(max((z - 13.4) / 1.1, 0), 1)
        k = k * k * (3 - 2 * k)
        return cls.muro(z) + cls.LARGA + (cls.IN_CIMA - cls.muro(z) - cls.LARGA) * k

    @classmethod
    def resta(cls, i):
        z = cls.quota(i)
        return cls.muro(z) + cls.ROVINA[i] if i in cls.ROVINA else cls.orlo(z)

    @classmethod
    def ritti(cls):
        """I ferri che portano la cima: gradino, gradi, quota, distanza dall'asse."""
        r = [(i, cls.DA + (i + 0.5) * cls.PASSO, cls.quota(i), cls.orlo(cls.quota(i)) - 0.10) for i in range(1, cls.GRADINI, 3) if i not in cls.ROVINA]
        r += [(cls.GRADINI + j, g, TORRE_PIANO, cls.IN_CIMA - 0.10) for j, g in enumerate((307.0, 316.0, 325.0))]
        return [*r, (cls.GRADINI + 10, 325.0, TORRE_PIANO, 3.62)]

    @classmethod
    def strappo(cls, i, j):
        """Fra questi due ritti la cima è rotta."""
        return i < 33 < j

    @classmethod
    def cammino(cls):
        """Dove passa chi sale, dal pianerottolo della porta al varco."""
        p = []
        for i in range(0, cls.GRADINI, 2):
            z = cls.quota(i)
            p.append(cls.punto(cls.DA + (i + 0.5) * cls.PASSO, min((cls.muro(z) + cls.resta(i)) / 2 + 0.04, cls.resta(i) - 0.22) if z < 13.6 else cls.resta(i) - 0.52, z))
        return [*p, cls.punto(314.0, 4.0, TORRE_PIANO), cls.punto(315.0, 2.4, TORRE_PIANO)]


GRU = (7.75, 3.4, 2.85, BANCHINA + 1.4)  # centro, raggio e cima del basamento: il resto è in gru_ruota.py
SCIVOLO = (31.0, 36.0, -10.0, 4.0, BANCHINA)
PONTE = (-13.0, 1.0, 51.1, 52.9, LOCANDA)
ARCO = (-30.0, -8.0, 40.0, 66.0)

# oggetti con uno scopo: (nome, x0, x1, y0, y1, quota, altezza, a cosa serve)
OGGETTI = [
    ("loggia banco della pulitura", 10.0, 10.88, 11.35, 16.05, BANCHINA, 0.93, "pulire il pesce"),
    ("loggia banco della vendita", 22.1, 23.0, 11.35, 14.95, BANCHINA, 0.93, "pesare e vendere"),
    ("loggia sorgente", 15.5, 17.5, 16.52, 17.4, BANCHINA, 0.75, "acqua dolce per lavare"),
    ("loggia vasca del sale", 17.72, 19.36, 16.62, 17.4, BANCHINA, 0.78, "salare il pesce"),
    ("loggia vasca del sale", 20.28, 21.52, 16.62, 17.4, BANCHINA, 0.78, "salare il pesce"),
    ("loggia botti", 21.72, 22.94, 16.68, 17.32, BANCHINA, 0.84, "portare via il pesce salato"),
    ("loggia tonni", 13.6, 15.4, 16.72, 17.4, BANCHINA, 2.2, "frollare i tonni"),
    ("loggia lesena", 12.93, 13.43, 10.6, 10.88, BANCHINA, 2.0, "reggere gli archi"),
    ("loggia lesena", 12.93, 13.43, 17.12, 17.4, BANCHINA, 2.0, "reggere gli archi"),
    ("loggia lesena", 16.25, 16.75, 10.6, 10.88, BANCHINA, 2.0, "reggere gli archi"),
    ("loggia lesena", 16.25, 16.75, 17.12, 17.4, BANCHINA, 2.0, "reggere gli archi"),
    ("loggia lesena", 19.57, 20.07, 10.6, 10.88, BANCHINA, 2.0, "reggere gli archi"),
    ("loggia lesena", 19.57, 20.07, 17.12, 17.4, BANCHINA, 2.0, "reggere gli archi"),
    ("Ceste della gru", 14.85, 15.7, 0.8, 2.35, BANCHINA, 0.45, "vuote, accanto al tavolato dove posa la gru"),
    # dentro la rimessa: gli stessi ingombri di rimessa_interno.py; lo scafo è in tre pezzi, stretto a prua e a poppa
    ("Barca in costruzione", 34.42, 36.18, 12, 14.6, BANCHINA, 1.6, "lavoro del carpentiere"),
    ("Barca in costruzione, prua", 34.85, 35.75, 10.95, 12, BANCHINA, 1.8, "lavoro del carpentiere"),
    ("Barca in costruzione, poppa", 34.85, 35.75, 14.6, 15.65, BANCHINA, 1.8, "lavoro del carpentiere"),
    ("Rastrelliera delle assi", 29.5, 30.45, 11.1, 15.75, BANCHINA, 2.4, "assi fuori dal passaggio"),
    ("rimessa remi", 29.5, 30.2, 10.6, 11.05, BANCHINA, 2.0, "remi finiti, vicino all'uscita"),
    ("rimessa legna", 29.5, 30.05, 16.2, 16.6, BANCHINA, 0.3, "scorta del fuoco"),
    ("rimessa focolare", 29.5, 30.85, 17, 18.35, BANCHINA, 1.0, "scaldare la caldaia del vapore"),
    ("rimessa cassa del vapore", 31, 33.98, 17.45, 18.35, BANCHINA, 1.45, "ammorbidire le assi da piegare"),
    ("rimessa argano", 34.2, 36.4, 17.3, 18.35, BANCHINA, 1.25, "tirare a secco le barche"),
    ("rimessa banco", 37.85, 38.5, 12.2, 15.3, BANCHINA, 0.9, "attrezzi del maestro d'ascia"),
    ("rimessa pece e botte", 37.72, 38.5, 16.58, 18.15, BANCHINA, 0.9, "calafatare, lontano dal fuoco"),
    ("Stenditoio delle reti", 8.0, 12.0, 18.6, 19.4, TERRAZZA, 1.8, "asciugare le reti"),
    ("Stenditoio delle reti", 14.5, 18.5, 18.6, 19.4, TERRAZZA, 1.8, "asciugare le reti"),
    ("Panca con vista", 20.0, 22.4, 18.2, 18.7, TERRAZZA, 0.5, "sedersi e guardare il porto"),
    ("Tavolo", 3.2, 5.2, 50.2, 51.0, LOCANDA, 0.8, "mangiare sotto la pergola"),
    ("Tavolo", 6.4, 8.4, 50.2, 51.0, LOCANDA, 0.8, "mangiare sotto la pergola"),
    ("Botti della locanda", 11.4, 13.0, 54.2, 54.9, LOCANDA, 1.0, "scorta, contro il muro"),
]

# nome: (principale?, punti x, y); la quota si legge dal modello
PERCORSI = {
    "Dalla spiaggia alla porta": (True, 0.0, [(27.75, -4), (27.75, 6.5), (25.5, 7.6), (25.5, 10.6)]),
    "Dalla porta alle case": (True, BANCHINA, [(25.5, 10.6), (25.5, 24.35)]),
    "Strada delle case": (True, TERRAZZA, [(25.5, 24.35), (6.5, 24.35)]),
    "Dalle case alla veleria": (True, TERRAZZA, [(25.5, 24.35), (28.25, 24.35), (28.25, 37.5), (25.0, 39.0)]),
    "Dalla veleria alla locanda": (True, VELERIA, [(28.25, 37.5), (28.25, 54.0), (18.0, 53.0)]),
    "Dalla locanda al ponte": (True, LOCANDA, [(18.0, 53.0), (9.8, 52.4), (2.0, 52.0)]),
    "Uscita a piedi": (True, LOCANDA, [(28.25, 54.2), (46.0, 54.2)]),
    "Lungo la banchina": (True, BANCHINA, [(27.0, 7.6), (2.8, 7.6)]),
    "Alla rimessa": (True, BANCHINA, [(27.0, 7.6), (33.5, 7.6), (33.0, 10.5), (33.0, 16.5)]),
    "Dentro la loggia": (False, BANCHINA, [(14.8, 8.5), (14.8, 12.5), (18.2, 12.5), (18.2, 8.5)]),
    "Alla torre": (False, BANCHINA, [(2.8, 7.0), (2.4, 4.0), (-1.3, 4.0)]),
    "Alla gru": (False, BANCHINA, [(2.4, 6.4), (2.5, 3.4), (4.6, 3.4)]),
    "Dentro la casa": (False, TERRAZZA, [(17.3, 24.35), (17.3, 30.6)]),
    "Dentro la locanda": (False, LOCANDA, [(18.0, 53.0), (18.0, 57.9), (15.4, 59.4), (15.4, 61.3), (20.5, 61.3), (20.3, 62.7), (14.3, 62.7), (14.3, 58.0)]),
    "Attorno alla tavola della locanda": (False, LOCANDA, [(18.0, 57.9), (22.5, 57.7), (22.4, 61.1), (18.4, 61.1)]),
    "Dietro il banco della locanda": (False, LOCANDA, [(15.4, 59.0), (15.4, 61.4), (13.24, 61.4), (13.24, 56.3)]),
    "Ponte di corda": (False, LOCANDA, [(2.0, 52.0), (-14.0, 52.0)]),
}
MINIMO = {True: 2.0, False: 1.2}

# interni da visitare: soffitto e arredi (nome, x0, x1, y0, y1, altezza)
INTERNI = {
    "Casa 2": (3.4, [
        # gli stessi ingombri di casa_pescatori.py, che li disegna; i nomi non si ripetono in altre stanze
        ("casa focolare", 19.1, 20.65, 31.92, 33.6, 3.4), ("casa letto", 13.95, 15.35, 31.47, 33.6, 2.45),
        ("casa scala", 16.54, 17.46, 31.72, 33.6, 3.3), ("casa cassapanca", 14.42, 16.28, 26.1, 26.66, 0.5),
        ("casa tavolo", 18.55, 20.35, 26.1, 26.82, 0.8), ("casa sgabello", 18.65, 18.95, 26.87, 27.17, 0.43),
        ("casa sgabello", 19.3, 19.6, 27.0, 27.3, 0.43), ("casa sgabello", 19.93, 20.23, 26.85, 27.15, 0.43),
        ("casa sgabello", 18.62, 18.92, 32.4, 32.7, 0.38), ("casa pietra dell'acqua", 20.12, 20.65, 28.83, 29.89, 1.0),
        ("casa culla", 18.1, 18.6, 30.3, 31.2, 1.2), ("casa cesta", 14.22, 14.66, 26.8, 27.24, 0.3)]),
    "Locanda": (None, [  # la sala sale fino al tetto
        ("locanda pedana del camino", 23.1, 24.5, 57.83, 61.17, 0.32), ("locanda spalla del camino", 23.45, 24.5, 57.95, 58.39, 5.0),
        ("locanda spalla del camino", 23.45, 24.5, 60.61, 61.05, 5.0), ("locanda fuoco", 23.6, 24.5, 58.39, 60.61, 0.9),
        ("locanda banco", 13.87, 14.75, 57.17, 60.73, 1.08), ("locanda botti", 11.5, 12.62, 56.95, 60.8, 1.35),
        ("locanda mensole", 11.5, 11.82, 56.95, 61.05, 2.6), ("locanda pilastro", 14.77, 15.03, 59.37, 59.63, 3.2),
        ("locanda tavola lunga", 19.5, 21.7, 59.04, 59.96, 0.78), ("locanda panca", 19.58, 21.62, 58.46, 58.78, 0.45),
        ("locanda panca", 19.58, 21.62, 60.22, 60.54, 0.45), ("locanda tavolo tondo", 15.33, 16.17, 56.13, 56.97, 0.77),
        ("locanda sgabello", 14.95, 15.29, 56.55, 56.89, 0.45), ("locanda sgabello", 15.85, 16.19, 57.01, 57.35, 0.45),
        ("locanda tavolo d'angolo", 21.55, 23.05, 62.25, 62.92, 0.76), ("locanda cassapanca", 21.35, 23.25, 63.05, 63.5, 1.12),
        ("locanda sgabello", 21.78, 22.12, 61.71, 62.05, 0.44), ("locanda sgabello", 22.55, 22.89, 61.75, 62.09, 0.44),
        ("locanda panca alta", 23.86, 24.5, 55.86, 57.5, 1.75), ("locanda legna", 23.7, 24.5, 61.3, 63.1, 0.86),
        ("locanda remi", 20.28, 21.24, 63.27, 63.5, 3.1), ("locanda dispensa", 14.99, 16.55, 62.13, 63.5, 2.04)]),
}


# l'orlo degli scafi lungo l'asse: (distanza dal centro, mezza larghezza, quota)
BARCA_VELA = (8.0, -3.2, ((-3.35, 0.05, 1.98), (-2.8, 0.38, 1.89), (-2.2, 0.66, 1.79), (-1.4, 0.93, 1.68), (0.0, 1.07, 1.62),
                          (1.4, 0.93, 1.68), (2.2, 0.66, 1.79), (2.8, 0.38, 1.89), (3.35, 0.05, 1.98)))
PAIOLO = 0.56  # il fondo della stiva, dove si ferma la cesta della gru
BARCA_REMI = (33.5, -0.2, ((-1.95, 0.04, 0.98), (-1.1, 0.55, 0.83), (0.0, 0.76, 0.77), (1.1, 0.55, 0.83), (1.95, 0.04, 0.98)))


def barche(maglia, scatola):
    """Gli ingombri delle due barche di `barche.py`: quella a vela è cava, perché ci scende la cesta e ci si cammina."""
    def prisma(nome, punti):  # otto punti: quattro sotto e quattro sopra, nello stesso giro
        maglia(nome, punti, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "legno")

    x, y, sezioni = BARCA_VELA
    for (a, ma, za), (b, mb, zb) in zip(sezioni[:-1], sezioni[1:]):
        for lato in (-1, 1):
            # dritti e larghi una spanna: le mani di Wren cercano l'orlo 20 cm oltre la faccia che toccano
            f = lambda q: max(q - 0.24, 0)
            ba, bb = ma * 0.96, mb * 0.96
            prisma("barca a vela", [(x + a, y + lato * ba, 0.45), (x + b, y + lato * bb, 0.45), (x + b, y + lato * f(bb), 0.45), (x + a, y + lato * f(ba), 0.45),
                                    (x + a, y + lato * ma, za), (x + b, y + lato * mb, zb), (x + b, y + lato * f(mb), zb), (x + a, y + lato * f(ma), za)])
    scatola("barca a vela", x - 1.95, x + 1.95, y - 0.62, y + 0.62, 0.36, PAIOLO, "legno")
    scatola("barca a vela", x - 2.9, x + 2.9, y - 0.06, y + 0.06, 0.33, PAIOLO, "legno")
    scatola("barca a vela", x + 1.45, x + 2.66, y - 0.60, y + 0.60, 1.20, 1.30, "legno")
    for d, largo, z in ((-2.42, 0.22, 1.42), (-1.90, 0.34, 1.30), (-1.27, 0.22, 1.26)):
        m = 0.42 if d < -2 else 0.80
        scatola("barca a vela", x + d - largo / 2, x + d + largo / 2, y - m, y + m, z - 0.05, z, "legno")
    scatola("albero", x - 1.99, x - 1.81, y - 0.09, y + 0.09, PAIOLO, 6.4, "legno")
    for d in (-1.45, 1.65):
        scatola("puntello", x + d - 0.12, x + d + 0.12, y - 0.72, y + 0.72, 0, 0.36, "legno")
        for lato in (-1, 1):
            v = [(x + d + i, y + lato * j, k) for k, l, js in ((0, 0.40, (1.02, 1.28)), (1.0, 0.16, (0.90, 1.0))) for i, j in ((-l, js[0]), (l, js[0]), (l, js[1]), (-l, js[1]))]
            prisma("puntello", v)

    # sui rulli posati di traverso alle guide dello scivolo, tenuta dalla cima all'anello in banchina
    x, y, sezioni = BARCA_REMI
    x0, x1, y0, y1, z = SCIVOLO
    su = lambda v: (v - y0) / (y1 - y0) * z
    for (a, ma, za), (b, mb, zb) in zip(sezioni[:-1], sezioni[1:]):
        prisma("barca a remi", [(x + i * m, y + d - h * 0.24, su(y + d - h * 0.24) + h) for alto in (0, 1) for i, m, d, h in
                                [(i, m if alto else m * 0.55, d, q if alto else 0.15) for i, m, d, q in ((-1, ma, a, za), (1, ma, a, za), (1, mb, b, zb), (-1, mb, b, zb))]])
    for d in (-1.05, 0.0, 1.10):
        prisma("rullo", [(x + i, y + d + j, su(y + d + j) + h) for h in (0.0, 0.17) for i, j in ((-1.3, -0.07), (1.3, -0.07), (1.3, 0.07), (-1.3, 0.07))])


def _scala_a_giro(maglia):
    """I gradini, la cima che fa da corrimano e, sotto il nome "piano di", la rampa liscia su cui sale il corpo."""
    scatola = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    g = GIRO

    def spicchio(nome, a, b, za, zb, da, fa, fb, alto, m="muro"):
        maglia(nome, [g.punto(q, r, z - h) for h in (alto, 0) for q, r, z in ((a, da, za), (a, fa, za), (b, fb, zb), (b, da, zb))], scatola, m)

    for i in range(g.GRADINI):
        z, a = g.quota(i), g.DA + i * g.PASSO
        spicchio("Scala a giro", a, a + g.PASSO, z, z, g.muro(z) - 0.1, g.resta(i), g.resta(i), 0.2)
        # la rampa tocca gli spigoli dei gradini
        prima = g.resta(max(i - 1, 0))
        spicchio("piano di Scala a giro", a - g.PASSO, a, z - g.ALZATA, z, g.muro(z) - 0.1, prima, g.resta(i), 0.2)
    spicchio("arrivo della scala a giro", g.A - g.PASSO, 315.0, TORRE_PIANO, TORRE_PIANO, 3.3, g.IN_CIMA, g.IN_CIMA, 0.2)
    spicchio("arrivo della scala a giro", 315.0, g.ARRIVO, TORRE_PIANO, TORRE_PIANO, 3.3, g.IN_CIMA, g.IN_CIMA, 0.2)
    # il muro che porta la scala, dal fondale alle lastre, e il corso che lo unisce alla banchina
    for a, b, za, zb, ca, cb in g.spicchi_della_base():
        giu = float(g.facciata(-1.5))
        maglia("base della scala a giro", [g.punto(q, r, z) for q, r, z in ((a, 3.0, -1.5), (a, giu, -1.5), (b, giu, -1.5), (b, 3.0, -1.5), (a, 2.7, za), (a, float(g.facciata(za)), za - ca), (b, float(g.facciata(zb)), zb - cb), (b, 2.7, zb))], scatola, "muro")
    maglia("raccordo della base", [(x, y, z) for z in (-1.5, BANCHINA) for x, y in ((-0.62, 5.0), (0.0, 5.0), (0.0, 6.05), (-0.62, 6.05))], scatola, "piano")
    ritti = g.ritti()
    for (i, a, za, ra), (j, b, zb, rb) in zip(ritti[:-1], ritti[1:]):
        if not g.strappo(i, j):
            p, q = g.punto(a, ra, za), g.punto(b, rb, zb)
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            nx, ny = (q[1] - p[1]) / d * 0.03, (p[0] - q[0]) / d * 0.03
            maglia("corda della scala", [(x + s * nx, y + s * ny, z + h) for h in (0.0, 1.0) for (x, y, z), s in ((p, 1), (q, 1), (q, -1), (p, -1))], scatola, "legno")


def costruisci(uscita, viste=True):
    """Costruisce il modello, misura i percorsi e, se richiesto, rende le viste."""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scena = bpy.context.scene

    def materiale(nome, colore):
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*colore, 1)
        b.inputs["Roughness"].default_value = 0.9
        return m

    mat = {
        "roccia": materiale("roccia", (0.32, 0.32, 0.33)),
        "piano": materiale("piano", (0.55, 0.55, 0.54)),
        "muro": materiale("muro", (0.72, 0.70, 0.68)),
        "tetto": materiale("tetto", (0.26, 0.28, 0.31)),
        "legno": materiale("legno", (0.45, 0.38, 0.30)),
        "sabbia": materiale("sabbia", (0.62, 0.55, 0.43)),
        "mare": materiale("mare", (0.12, 0.28, 0.33)),
        "wren": materiale("wren", (0.75, 0.42, 0.08)),
    }

    def maglia(nome, vertici, facce, m):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(vertici, [], facce)
        me.update()
        me.materials.append(mat[m])
        o = bpy.data.objects.new(nome, me)
        scena.collection.objects.link(o)
        return o

    def scatola(nome, x0, x1, y0, y1, z0, z1, m):
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return maglia(nome, v, f, m)

    def cilindro(nome, x, y, r0, r1, z0, z1, m, n=8):
        v = [(x + r * math.cos(2 * math.pi * (i + 0.5) / n), y + r * math.sin(2 * math.pi * (i + 0.5) / n), z)
             for r, z in ((r0, z0), (r1, z1)) for i in range(n)]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        return maglia(nome, v, f, m)

    def trave(nome, a, b, lato, m):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.cross(Vector((0, 0, 1)))
        u = (u if u.length > 0.01 else Vector((1, 0, 0))).normalized() * lato / 2
        w = d.cross(u).normalized() * lato / 2
        v = [p + s * u + t * w for p in (a, b) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return maglia(nome, v, f, m)

    # terreno e piani
    scatola("spiaggia", -2, 60, -40, 0, -1.5, 0, "sabbia")
    scatola("mare", -90, 90, -90, 120, -2, -0.3, "mare")
    for nome, (x0, x1, y0, y1, z) in {**PIANI, **PIANEROTTOLI}.items():
        if nome == "Promontorio":
            continue
        if nome == "Terrazza delle reti":
            # Sotto la stanza di Casa 2 il piano è un pezzo a sé: la stanza finita ci posa il suo pavimento.
            a, b, c, _ = STANZA_CASA_2
            d = y1
            for u0, u1, v0, v1 in ((x0, x1, y0, c), (x0, a, c, d), (b, x1, c, d)):
                scatola(nome, u0, u1, v0, v1, -1.5, z, "piano")
            scatola("Casa 2 pavimento", a, b, c, STANZA_CASA_2[3], -1.5, z, "piano")
            continue
        if nome == "Piano della locanda":  # sotto la sala è un pezzo a sé, come in Casa 2
            u = 0.44
            a, b, c, d = (EDIFICI["Locanda"][i] + v for i, v in enumerate((u, -u, u, -u)))
            for u0, u1, v0, v1 in ((x0, x1, y0, c), (x0, x1, d, y1), (x0, a, c, d), (b, x1, c, d)):
                scatola(nome, u0, u1, v0, v1, -1.5, z, "roccia")
            scatola("Locanda pavimento", a, b, c, d, -1.5, z, "piano")
            continue
        if nome == "Piano della veleria":  # il fondo di Casa 2 entra nella terra sotto il piano
            a, b, _, d = STANZA_CASA_2
            a, b, d = a - 0.2, b + 0.2, d + 0.2  # dietro le pietre vere, che non sono in piano
            for u0, u1, v0, v1, giu in ((x0, a, y0, y1, -1.5), (b, x1, y0, y1, -1.5), (a, b, d, y1, -1.5), (a, b, y0, d, TERRAZZA + 3.65)):
                scatola(nome, u0, u1, v0, v1, giu, z, "roccia")
            continue
        scatola(nome, x0, x1, y0, y1, -1.5, z, "piano" if y0 < 33 else "roccia")
    scatola("rupe est bassa", 40, 60, 2, 30, -1.5, 13, "roccia")
    # il fondo della rimessa entra nella rupe, sotto la falda
    f = FONDO_RIMESSA + 0.4
    for u0, u1, v0, v1, giu in ((39, 60, 18.2, f, -1.5), (30, 60, f, 52.4, -1.5), (30, 39, 18.2, f, 7.9)):
        scatola("rupe est media", u0, u1, v0, v1, giu, 19, "roccia")
    scatola("rupe est alta", 31, 60, 56, 90, -1.5, 34, "roccia")
    scatola("rupe dietro", 1, 31, 66, 90, -1.5, 34, "roccia")
    x0, x1, y0, y1, z = SCIVOLO
    maglia("scivolo", [(x0, y0, 0), (x1, y0, 0), (x1, y1, z), (x0, y1, z), (x0, y1, -1), (x1, y1, -1)],
           [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2), (4, 3, 2, 5), (0, 4, 5, 1)], "piano")
    scatola("spalla est", 36, 40, 0, 4, -1.5, z, "piano")

    # scale
    for nome, (x, y, z, verso, largo, n, alto, pedata) in SCALE.items():
        for i in range(n):
            h = z + alto * (i + 1) / n
            a, b = i * pedata, (i + 1) * pedata
            if i == n - 1:
                b = a + 0.02
            if verso == "y":
                scatola(nome, x - largo / 2, x + largo / 2, y + a, y + b, z - 0.6, h, "piano")
            else:
                s = -1 if verso == "-x" else 1
                scatola(nome, min(x + s * a, x + s * b), max(x + s * a, x + s * b),
                        y - largo / 2, y + largo / 2, z - 0.6, h, "piano")

    # edifici: pareti, aperture e tetto a due falde
    def tetto(nome, x0, x1, y0, y1, gronda, colmo, asse):
        s = 0.4
        x0, x1, y0, y1 = x0 - s, x1 + s, y0 - s, y1 + s
        if asse == "x":
            c = (y0 + y1) / 2
            v = [(x0, y0, gronda), (x1, y0, gronda), (x1, y1, gronda), (x0, y1, gronda), (x0, c, colmo), (x1, c, colmo)]
            f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)]
        else:
            c = (x0 + x1) / 2
            v = [(x0, y0, gronda), (x1, y0, gronda), (x1, y1, gronda), (x0, y1, gronda), (c, y0, colmo), (c, y1, colmo)]
            f = [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5), (3, 2, 1, 0)]
        if nome == "Locanda":  # dentro si vede il tetto: sotto resta solo la sporgenza
            a, b, g, d = x0 + s + 0.3, x1 - s - 0.3, y0 + s + 0.3, y1 - s - 0.3
            v += [(a, g, gronda), (b, g, gronda), (b, d, gronda), (a, d, gronda)]
            f = f[:-1] + [(1, 0, 6, 7), (2, 1, 7, 8), (3, 2, 8, 9), (0, 3, 9, 6)]
        maglia(nome + " tetto", v, f, "tetto")

    def fronte_ad_archi(nome, x0, x1, y, z, luci, larga, alta, cima):
        pila = ((x1 - x0) - luci * larga) / (luci + 1)
        x = x0
        for _ in range(luci + 1):
            scatola(nome, x, x + pila, y, y + 0.6, z, z + alta, "muro")
            x += pila + larga
        scatola(nome, x0, x1, y, y + 0.6, z + alta, cima, "muro")

    def bucato(nome, asse, a, b, u0, u1, z0, z1, buchi):
        """Un muro fra `a` e `b` di spessore, lungo da u0 a u1, con le aperture già tagliate."""
        tu, tz = (sorted({p, q, *[v for h in buchi for v in h[i:i + 2]]}) for p, q, i in ((u0, u1, 0), (z0, z1, 2)))
        for c, d in zip(tu[:-1], tu[1:]):
            fila = [(e, f) for e, f in zip(tz[:-1], tz[1:]) if not any(h[0] < (c + d) / 2 < h[1] and h[2] < (e + f) / 2 < h[3] for h in buchi)]
            uniti = []
            for e, f in fila:
                if uniti and uniti[-1][1] == e:
                    uniti[-1] = (uniti[-1][0], f)
                else:
                    uniti.append((e, f))
            for e, f in uniti:
                scatola(nome, *((c, d, a, b) if asse == "x" else (a, b, c, d)), e, f, "muro")

    def muri_della_locanda(nome, x0, x1, y0, y1, z, gronda):
        m = 0.44  # dietro l'intonaco e le pietre vere, che non sono in piano
        porta = (*VANO_LOCANDA[:2], z, VANO_LOCANDA[3])
        bucato(nome, "x", y0, y0 + m, x0, x1, z, gronda, [porta, *FINESTRE_LOCANDA["basse"], *FINESTRE_LOCANDA["alte"]])
        bucato(nome, "y", x0, x0 + m, y0 + m, y1 - m, z, gronda, FINESTRE_LOCANDA["ovest"])
        bucato(nome, "x", y1 - m, y1, x0, x1, z, gronda, [])
        bucato(nome, "y", x1 - m, x1, y0 + m, y1 - m, z, gronda, [])
        q, orlo = SOPPALCO, 14.9
        scatola("locanda soppalco", x0 + 0.5, orlo + 0.10, y0 + 0.5, y1 - 0.5, q - 0.32, q, "legno")
        scatola("locanda balaustra", orlo - 0.06, orlo + 0.06, y0 + 0.5, 62.06, q, q + 1.02, "legno")
        for y in (55.75, 57.65, 59.55):
            scatola("locanda letto", 11.54, 13.47, y, y + 0.95, q, q + 0.5, "legno")
            scatola("locanda baule", 11.59, 12.01, y + 1.12, y + 1.78, q, q + 0.38, "legno")
        for i in range(17):  # il corrimano sul fianco aperto
            x = 19.66 - i * 0.28
            h = z + (i + 1) * 3.52 / 18
            scatola("locanda corrimano", x - 0.28, x, 62.06, 62.13, h, h + 0.95, "legno")
        for a, *b, h in INTERNI[nome][1]:
            scatola(a, *b, z, z + h, "legno")

    for nome, (x0, x1, y0, y1, z, gronda, colmo, asse) in EDIFICI.items():
        tetto(nome, x0, x1, y0, y1, gronda, colmo, asse)
        if nome in ("Loggia del pesce", "Rimessa delle barche"):
            archi = (4, 2.6, 2.7) if nome.startswith("Loggia") else (2, 4.0, 3.4)
            fronte_ad_archi(nome, x0, x1, y0, z, *archi, gronda)
            f = FONDO_RIMESSA if nome.startswith("Rimessa") else FONDO_LOGGIA
            scatola(nome, x0, x1, f, f + 0.5, z, gronda, "muro")
            scatola(nome, x0, x0 + 0.5, y0 + 0.6, f, z, gronda, "muro")
            scatola(nome, x1 - 0.5, x1, y0 + 0.6, f, z, gronda, "muro")
            scatola(nome + " pavimento", x0, x1, y0, f + 0.5, -1.4, z - 0.002, "piano")
            if nome.startswith("Loggia"):
                scatola(nome + " deposito", x0 + 0.5, x1 - 0.5, y0 + 0.6, y1 - 0.5, SALE - 0.3, SALE, "legno")
                scatola("porta del sale", x1 - 0.02, x1 + 0.06, 15.75, 16.95, SALE, SALE + 2.2, "legno")
        elif nome == "Locanda":
            muri_della_locanda(nome, x0, x1, y0, y1, z, gronda)
        elif nome in INTERNI:
            soffitto, arredi = INTERNI[nome]
            c, m = (x0 + x1) / 2, 0.5
            larga, alta = PORTE.get(nome, (1.2, 2.2))
            a, b, _, d = STANZA_CASA_2 if nome == "Casa 2" else (x0 + m, x1 - m, y0 + m, y1 - m)
            scatola(nome, x0, c - larga / 2, y0, y0 + m, z, gronda, "muro")
            scatola(nome, c + larga / 2, x1, y0, y0 + m, z, gronda, "muro")
            scatola(nome, c - larga / 2, c + larga / 2, y0, y0 + m, z + alta, gronda, "muro")
            scatola(nome, x0, x1, min(d, y1 - m), y1, z + (soffitto if d > y1 else 0), gronda, "muro")
            if d > y1:
                scatola(nome, x0, x1, d, d + m, z, z + soffitto + 0.25, "muro")
            scatola(nome, x0, a, y0 + m, min(d, y1), z, gronda, "muro")
            scatola(nome, b, x1, y0 + m, min(d, y1), z, gronda, "muro")
            scatola(nome + " soffitto", a, b, y0 + m, d, z + soffitto, z + soffitto + 0.25, "legno")
            # aperta del tutto contro il muro: non taglia la stanza e non copre la telecamera
            if nome == "Casa 2":  # girata sui cardini di ponente, fra la luce della finestra e chi entra
                scatola(nome + " anta", c - 0.77, c - 0.63, y0 + m, y0 + m + larga - 0.13, z, z + alta - 0.02, "legno")
            else:
                scatola(nome + " anta", c + 0.62, c + 1.77, y0 + m, y0 + m + 0.06, z, z + 2.18, "legno")
            for a, *b, h in arredi:
                scatola(a, *b, z, z + h, "legno")
        else:
            scatola(nome, x0, x1, y0, y1, z - 0.5, gronda, "muro")
            if nome == "Veleria":
                scatola("porta della veleria", x1, x1 + 0.06, 38.4, 39.6, z, z + 2.2, "legno")
                for i in range(5):
                    a = x0 + 0.7 + i * 2.6
                    scatola("sportello", a, a + 2.2, y0 - 0.06, y0, z + 0.9, z + 2.4, "legno")
            else:
                c = (x0 + x1) / 2
                scatola(nome + " porta", c - 0.6, c + 0.6, y0 - 0.06, y0, z, z + 2.2, "legno")

    # porta del porto e muri accanto alla scala
    scatola("porta", 23.52, 24, 9.95, 10.8, BANCHINA, 7.0, "muro")
    scatola("porta", 27, 28.98, 9.95, 10.8, BANCHINA, 7.0, "muro")
    scatola("porta", 23.52, 28.98, 9.95, 10.8, 7.0, PORTA_CIMA, "muro")
    scatola("anta", 23.9, 24.0, 8.6, 10, BANCHINA, 6.9, "legno")
    scatola("anta", 27.0, 27.1, 8.6, 10, BANCHINA, 6.9, "legno")
    for y0, y1, cima in muro_scala_est():
        scatola("muro scala est", 27.0, 27.5, y0, y1, BANCHINA, cima, "muro")
    scatola("muro scala ovest", 23.5, 24.0, 17.0, 23.04, SALE, TERRAZZA + 1.0, "muro")
    for y0, y1, cima in muro_scala_est():  # terra a gradoni, sempre più bassa del muro che la tiene
        if y1 > 18.0:
            sotto, rimessa = max(y0, 18.0), FONDO_RIMESSA + 0.5  # accanto alla rimessa si ferma al suo muro
            for a, b, x in ((sotto, min(y1, rimessa), 29.0), (max(sotto, rimessa), y1, 30)):
                if b > a:
                    scatola("riempimento", 27.5, x, a, b, -1.5, min(cima - 0.3, TERRAZZA), "roccia")

    # fessure e vuoti accanto alle scale, trovati camminando in Godot
    scatola("muro scala ovest", 23.5, 24.0, 10.8, 15.56, -1.4, SALE + 1.0, "muro")
    scatola("soglia del sale", 23.5, 24.0, 15.56, 17.0, -1.4, SALE, "piano")
    for y0, y1, cima in ((25.4, 30.16, 14.7), (30.16, 33.0, 18.0), (42.0, 46.48, 21.0), (46.48, 49.0, 24.0)):
        scatola("muro scala a valle", 26.6, 27.0, y0, y1, TERRAZZA, cima, "muro")
    for y0, y1, cima in ((25.4, 30.16, 14.7), (30.16, 36.7, 18.0), (42.0, 46.48, 21.0), (46.48, 52.46, 24.0)):
        scatola("muro scala a monte", 29.5, 30.0, y0, y1, -1.5, cima, "muro")
    scatola("rupe est alta", 27, 31, 56, 66, -1.5, 34, "roccia")
    for x0, x1, cima in ((-0.1, 1.7, 5.6), (-1.6, -0.1, 6.6)):
        for y0 in (3.0, 4.8):
            da = max(x0, RIPIANO[1]) if y0 == 3.0 else max(x0, -0.42)  # verso il mare si apre sul ripiano, verso il paese sulla scala a giro
            scatola("muro scala della torre", da, x1, y0, y0 + 0.2, BANCHINA, cima, "muro")
    scatola("muro scala della torre", -1.6, -0.42, 4.8, 5.0, BANCHINA, 5.6, "muro")

    # fra la rimessa e la rupe resta un metro vuoto: un muro pieno lo chiude, trovato camminando sul PC
    scatola("muro accanto alla rimessa", 39.0, 40.2, 10.0, 10.5, -1.5, 6.3, "muro")

    # parapetti dove si cade
    for a in [(0, 9.5, 9.6, 10.0, BANCHINA), (5, 24, 17.6, 18.0, TERRAZZA), (5, 5.4, 18, 33, TERRAZZA), (27.0, 30, 22.6, 23.04, TERRAZZA),
              (29.5, 30, 23.04, 36.7, TERRAZZA), (5, 27, 33, 33.4, VELERIA), (30.6, 31, 36.7, 42, VELERIA),
              (1, 27, 49, 49.4, LOCANDA), (1, 1.4, 49.4, 51.0, LOCANDA), (1, 1.4, 53.0, 55, LOCANDA),
              (29.5, 48, 52.46, 52.86, LOCANDA)]:
        scatola("parapetto", *a[:4], a[4], a[4] + 1.0, "muro")

    # torre, gru, ponte, vela
    x, y, r, _ = TORRE
    o = 1 / math.cos(math.pi / 8)  # dal mezzo del lato allo spigolo
    cilindro("sperone", x, y, r + 2.0, r + 0.1, -1.5, 5.6, "roccia", 10)
    cilindro("torre", x, y, r * o, TORRE_COLLO * o, 5.6, TORRE_MENSOLE, "muro")
    cilindro("torre", x, y, TORRE_COLLO * o, (TORRE_GALLERIA - 0.1) * o, TORRE_MENSOLE, TORRE_PIANO - 0.4, "muro")
    cilindro("torre", x, y, TORRE_GALLERIA * o, TORRE_GALLERIA * o, TORRE_PIANO - 0.4, TORRE_PIANO, "muro")
    cilindro("lanterna", x, y, 0.46, 0.52, TORRE_PIANO, TORRE_PIANO + 1.1, "legno")

    def spigolo(i, ap, q):
        a = math.pi / 4 * (i - 0.5)
        return x + ap * o * math.cos(a), y + ap * o * math.sin(a), q

    for i in range(8):
        cx, cy, _ = spigolo(i, 3.18, 0)
        cilindro("colonna", cx, cy, 0.18, 0.18, TORRE_PIANO, TORRE_GRONDA - 0.1, "muro")
        # le falde sono otto lastre: sotto il colmo la telecamera ha posto
        v = [spigolo(i, 3.75, TORRE_GRONDA), spigolo(i + 1, 3.75, TORRE_GRONDA), (x, y, TORRE_COLMO)]
        maglia("cupola", [(a, b, c - d) for d in (0.12, 0) for a, b, c in v], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], "tetto")
        quota = 0.5 - VARCO / (2 * TORRE_GALLERIA * math.tan(math.pi / 8))
        for t0, t1 in ((0, quota), (1 - quota, 1)) if i == LATO_VARCO else ((0, 1),):
            v = []
            for q in (TORRE_PIANO, TORRE_PIANO + 1.0):
                for ap, t in ((TORRE_GALLERIA, t0), (TORRE_GALLERIA, t1), (TORRE_GALLERIA - 0.2, t1), (TORRE_GALLERIA - 0.2, t0)):
                    a, b = spigolo(i, ap, q), spigolo(i + 1, ap, q)
                    v.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(3)))
            maglia("balaustra della torre", v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "muro")
    x0, x1, y0, y1, z = RIPIANO
    scatola("ripiano della torre", x0, x1, y0, y1, -1.5, z, "piano")
    scatola("piede del ripiano", x1, 0, y0, y1, -1.5, BANCHINA, "piano")
    for a in ((x0, x1, y0, y0 + 0.25), (x1 - 0.25, x1, y0 + 0.25, y1), (x0, x0 + 0.25, y0 + 0.25, y0 + 0.75)):
        scatola("parapetto del ripiano", *a, z, z + 1.0, "muro")
    _scala_a_giro(maglia)
    scatola("soglia della torre", -2.3, -1.58, 3.2, 4.8, 3, 5.6, "piano")
    x, y, r, z = GRU
    cilindro("base della gru", x, y, r, r, BANCHINA, z, "muro", 20)
    x0, x1, y0, y1, z = PONTE
    for i in range(28):
        a = x0 + (x1 - x0) * i / 28
        cala = 0.6 * (1 - ((a - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
        scatola("asse del ponte", a, a + 0.49, y0, y1, z - cala - 0.08, z - cala, "legno")
        for yy in (y0, y1):
            scatola("corda del ponte", a, a + 0.5, yy - 0.03, yy + 0.03, z - cala + 1.0, z - cala + 1.06, "legno")
    for xx in (x0 - 0.8, x1):
        for yy in (y0 - 0.8, y1):
            scatola("pilone", xx, xx + 0.8, yy, yy + 0.8, z - 1, z + 2.4, "muro")
    trave("braccio della vela", (11, 37, 20.2), (3.0, 37, 20.8), 0.3, "legno")
    scatola("vela", 3.4, 8.2, 36.97, 37.03, 16.6, 20.4, "wren")

    # arco di mare e promontorio
    x0, x1, y0, y1 = ARCO
    n, luce, volta = 14, 5.5, 11.0
    # la galleria è in diagonale: dalla terrazza delle reti ci si vede il tramonto attraverso
    cx = 0.0
    prof = [(cx + luce * math.cos(math.pi * i / n), volta * math.sin(math.pi * i / n)) for i in range(n + 1)]
    bordo = [(x1, -1.5), (x1, 14), (x1 - 4, LOCANDA), (x0 + 1, LOCANDA), (x0 - 3, 12), (x0 - 3, -1.5)]
    contorno = [(cx + luce, -1.5)] + prof + [(cx - luce, -1.5)] + list(reversed(bordo))
    k = len(contorno)
    foro = k - len(bordo)
    v = [(a + (dx if i < foro else 0.0), yy, b) for yy, dx in ((y0 + 5, -16.5), (y1 - 4, -25.0)) for i, (a, b) in enumerate(contorno)]
    maglia("arco", v, [tuple(range(k)), tuple(reversed(range(k, 2 * k)))]
           + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], "roccia")
    for px, py in ((-20, 56), (-24, 53), (-17, 58), (-27, 57)):
        cilindro("tronco", px, py, 0.25, 0.15, LOCANDA, 28, "legno")
        cilindro("chioma", px + 1, py, 2.6, 1.0, 27, 29.4, "tetto", 9)

    # pergola, barche, oggetti
    for px in (2.4, 6, 9.6):
        for py in (49.8, 51.2):
            scatola("pergola", px - 0.09, px + 0.09, py - 0.09, py + 0.09, LOCANDA, 25.6, "legno")
    scatola("pergola", 2, 10, 49.5, 51.5, 25.6, 25.75, "tetto")
    barche(maglia, scatola)
    for nome, x0, x1, y0, y1, z, h, _ in OGGETTI:
        scatola(nome, x0, x1, y0, y1, z, z + h, "legno")

    # misura dei percorsi
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def raggio(o, d, lungo):
        ok, p, *_ = scena.ray_cast(dg, Vector(o), Vector(d), distance=lungo)
        return (p - Vector(o)).length if ok else lungo

    esiti = {}
    for nome, (principale, quota, punti) in PERCORSI.items():
        z, minimo, dove, salto, testa, lungo = quota, 99, None, 0, 99, 0
        profilo, primo = [], True
        for a, b in zip(punti, punti[1:]):
            a, b = Vector((*a, 0)), Vector((*b, 0))
            passi = max(1, int((b - a).length / 0.1))
            d = (b - a).normalized()
            lato = Vector((-d.y, d.x, 0))
            for i in range(passi + 1):
                p = a.lerp(b, i / passi)
                q = z + 1.2 - raggio((p.x, p.y, z + 1.2), (0, 0, -1), 6)
                if not primo:
                    salto = max(salto, abs(q - z))
                primo = False
                z = q
                profilo.append((round(lungo + (p - a).length, 2), round(z, 2)))
                testa = min(testa, raggio((p.x, p.y, z + 0.3), (0, 0, 1), 8) + 0.3)
                for h in (0.45, 1.1):
                    o = (p.x, p.y, z + h)
                    s, t = raggio(o, lato, 6), raggio(o, -lato, 6)
                    if s + t < minimo:
                        minimo, dove = s + t, (round(p.x, 1), round(p.y, 1))
            lungo += (b - a).length
        esiti[nome] = dict(principale=principale, minimo=round(minimo, 2), dove=dove, richiesto=MINIMO[principale],
                           gradino=round(salto, 3), altezza_libera=round(testa, 2), lunghezza=round(lungo, 1),
                           passa=bool(minimo >= MINIMO[principale] - 0.005 and salto <= 0.2 and testa >= 2.195), profilo=profilo)
    json.dump(esiti, open(uscita + "/percorsi.json", "w"), ensure_ascii=False, indent=1)
    for nome, e in esiti.items():
        print("OK " if e["passa"] else "NO ", nome, {k: v for k, v in e.items() if k != "profilo"})

    if not viste:
        return

    # viste
    scena.render.engine = "CYCLES"
    scena.cycles.device = "CPU"
    scena.cycles.samples = 24
    scena.cycles.use_denoising = False
    scena.render.resolution_x, scena.render.resolution_y = 1280, 720
    scena.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("cielo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.82, 0.9, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    scena.world = w
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy = 2.6
    sole.rotation_euler = (math.radians(48), 0, math.radians(-35))
    scena.collection.objects.link(sole)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scena.collection.objects.link(cam)
    scena.camera = cam

    def scatta(nome, da, verso, lente):
        cam.location = da
        cam.rotation_euler = (Vector(verso) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lente
        scena.render.filepath = f"{uscita}/{nome}.png"
        bpy.ops.render.render(write_still=True)

    def giocatore(nome, x, y, z, dx, dy, su=0.0):
        """Vista di gioco: telecamera 3,75 m dietro il punto (x, y, z), che guarda verso (dx, dy)."""
        d = Vector((dx, dy, 0)).normalized()
        lato = Vector((d.y, -d.x, 0))
        p = Vector((x, y, z))
        scatta(nome, p - d * 3.75 + lato * 0.4 + Vector((0, 0, 2.05)), p + d * 6 + lato * 0.4 + Vector((0, 0, 1.6 + su)), 24)

    scatta("insieme", (4, -46, 30), (13, 22, 9), 28)
    giocatore("g1-banchina", 25.8, 6.6, BANCHINA, -1, 0.12)
    giocatore("g2-porta", 25.6, 6.2, BANCHINA, 0, 1, 1.2)
    giocatore("g3-case", 23.6, 23.7, TERRAZZA, -1, 0.06)
    giocatore("a1-ponte", 3.0, 52.0, LOCANDA, -1, 0.0, -0.6)
    scatta("a2-arco", (5.9, 20.0, TERRAZZA + 1.9), (-19, 47, 14.5), 22)
    scatta("a3-promontorio", (-14.2, 46.4, LOCANDA + 1.8), (12, 21, 9.5), 26)


if __name__ == "__main__":
    costruisci(sys.argv[1])
