"""Bordi vissuti: scheggiature e consumo sui blocchi di pietra, dentro il generatore che li costruisce.

Lavora sui punti locali di un blocco (0..misure) prima che `posa` li porti nel mondo, quindi si aggancia a
`pezzi_veri.blocco` senza modificarlo: nessuna texture, nessun materiale in più e, con la stessa griglia,
nessun triangolo in più. Il caso delle schegge è separato da quello del muro: le pietre restano dove sono.
"""

import numpy as np


def scheggia(p, misure, caso, forza, spigoli=None, profonda=0.055, lunga=0.16, davanti=((0, 1), (2, 1))):
    """Smussa a 45 gradi, con bordo irregolare, alcuni tratti di spigolo.

    `spigoli`: elenco di (asse che lo percorre, (lato dell'asse successivo, lato di quello dopo)), lati 0 o 1.
    `forza` da 0 a 1 decide quante schegge e quanto fonde. `davanti`: facce in vista come (asse, verso
    entrante), per staccare di netto anche qualche angolo.
    """
    p = np.array(p, float)
    m = np.asarray(misure, float)
    spigoli = spigoli or [(a, (i, j)) for a in range(3) for i in (0, 1) for j in (0, 1)]
    for _ in range(int(caso.poisson(2.6 * forza))):
        a, lati = spigoli[caso.integers(len(spigoli))]
        b, c = (a + 1) % 3, (a + 2) % 3
        # un colpo su tre cade sullo spigolo d'angolo: è lì che la pietra cede per prima
        centro = caso.choice((0.0, m[a])) if caso.random() < 0.35 else caso.uniform(0, m[a])
        mezza = caso.uniform(0.35, 1.0) * lunga
        fonda = caso.uniform(0.4, 1.0) * profonda * (0.4 + 0.6 * forza)
        fonda = min(fonda, 0.45 * min(m[b], m[c]))
        db = m[b] - p[:, b] if lati[0] else p[:, b]
        dc = m[c] - p[:, c] if lati[1] else p[:, c]
        forma = np.clip(1 - ((p[:, a] - centro) / mezza) ** 2, 0, 1)
        rotta = 1 + 0.35 * np.sin(p[:, a] * 71 + centro * 13) * np.sin(p[:, a] * 29 + 1.7)
        entra = np.clip(fonda * forma * rotta - db - dc, 0, None) / 2
        p[:, b] += -entra if lati[0] else entra
        p[:, c] += -entra if lati[1] else entra
    # angoli staccati di netto: si vedono da lontano più delle schegge lungo lo spigolo
    altro = 3 - davanti[0][0] - davanti[1][0]
    for _ in range(int(caso.random() < forza) + int(caso.random() < forza * 0.4)):
        lato = {davanti[0][0]: 0, davanti[1][0]: int(caso.integers(2)), altro: int(caso.integers(2))}
        lato[1] = 0 if 1 in (davanti[0][0], davanti[1][0]) else lato[1]
        verso = np.array([-1.0 if lato[i] else 1.0 for i in range(3)])
        dist = np.stack([m[i] - p[:, i] if lato[i] else p[:, i] for i in range(3)], 1)
        taglio = min(caso.uniform(0.8, 2.2) * profonda, 0.7 * m.min()) * (0.5 + 0.5 * forza)
        storto = caso.uniform(0.6, 1.5, 3)
        entra = np.clip(taglio - dist @ storto, 0, None) / (storto @ storto)
        p += entra[:, None] * storto * verso
    return p


def consuma_gradino(p, misure, centro_x, x0, consumo=0.04, mezzo_passo=0.34):
    """Pedata incavata e naso tondo dove si mette il piede. Locale: x lungo il gradino, y da 0 (naso) in dentro."""
    p = np.array(p, float)
    m = np.asarray(misure, float)
    dove = np.exp(-(((p[:, 0] + x0) - centro_x) / mezzo_passo) ** 2)
    alto = np.clip((p[:, 2] - (m[2] - 0.05)) / 0.05, 0, 1)
    naso = np.clip(1 - p[:, 1] / 0.14, 0, 1)
    p[:, 2] -= alto * dove * consumo * (0.45 + naso * 0.9)
    p[:, 1] += alto * dove * naso**2 * consumo * 0.8
    return p
