"""Le superfici nuove del porto: sedici materiali, due immagini ciascuno, più le trame e le maschere comuni.

    python3 superfici.py SCANSIONI RILIEVI MASCHERE USCITA [nome ...]

SCANSIONI: scansioni CC0 di Poly Haven (elenco in FONTI, con NOME_diff/nor/rough/disp), RILIEVI: uscita di rilievi.py (Blender),
MASCHERE: uscita di tools/art/material_maker/harbour_masks.py. Zero crediti.

Ogni materiale è NOME_ca.webp (colore, altezza in alfa) e NOME_nr.webp (normale x e y, ruvidità, occlusione in alfa):
quattro informazioni per immagine, così a 2048 pesa 10,7 MB contro i 48 di colore, normali e orm a 4096.
La grana fine viene da tre trame comuni, ripetute fitte dallo shader superficie_porto.
La vena del legno corre lungo V, come negli altri legni del porto.
"""

import glob
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import fft
from scipy.ndimage import gaussian_filter, map_coordinates

Image.MAX_IMAGE_PIXELS = None
FONTI = {
    "assi_mare": "beam_wall_01", "assi_calpestate": "weathered_planks", "trave_vecchia": "old_planks_02",
    "legno_marcio": "wood_trunk_wall", "corteccia_vite": "japanese_cedar_bark", "muro_rosa": "rough_plaster_broken",
    "granito": "worn_rock_natural_01", "blocchi_pilone": "worn_rock_natural_01", "ardesia_vecchia": "lichen_rock",
    "ferro_forgiato": "rust_coarse_01", "tela_cerata": "hessian_230", "fango": "brown_mud_03", "roccia_viva": "quarry_wall_02",
}


def G(a, s):
    """Sfocatura che si ripete; quelle larghe passano dalle frequenze, molto più svelte."""
    sy, sx = (s, s) if np.isscalar(s) else s
    if max(sy, sx) <= 4:
        return gaussian_filter(a, (sy, sx), mode="wrap")
    h, w = a.shape
    ky = np.exp(-2 * (np.pi * sy * np.fft.fftfreq(h)) ** 2)[:, None].astype(np.float32)
    kx = np.exp(-2 * (np.pi * sx * np.fft.rfftfreq(w)) ** 2)[None].astype(np.float32)
    return fft.irfft2(fft.rfft2(a.astype(np.float32)) * ky * kx, s=(h, w))


def rumore(seme, scala, lato, ripido=1.8, stira=(1, 1)):
    """Rumore che si ripete, uniforme fra 0 e 1. stira: (lungo V, lungo U) per allungare le macchie."""
    f = fft.rfft2(np.random.default_rng(seme).standard_normal((lato, lato), np.float32))
    k = np.hypot(np.fft.fftfreq(lato)[:, None] * lato * stira[0], np.fft.rfftfreq(lato)[None] * lato * stira[1])
    f *= 1 / (1 + (k / scala) ** ripido)
    f[0, 0] = 0
    n = fft.irfft2(f, s=(lato, lato)).astype(np.float32)
    campione = np.sort(n[::8, ::8].ravel())
    return np.interp(n, campione, np.linspace(0, 1, campione.size)).astype(np.float32)


def S(n, a, b):
    t = np.clip((n - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lum(c):
    return c @ np.array([0.30, 0.59, 0.11], np.float32)


def mix(a, b, q):
    return a * (1 - q[..., None]) + np.asarray(b, np.float32) * q[..., None]


def tavolozza(g, *toni):
    """Dal chiaroscuro ai colori: toni = (valore, (r, g, b)) in ordine."""
    v = [t[0] for t in toni]
    return np.stack([np.interp(g, v, [t[1][i] for t in toni]) for i in range(3)], -1).astype(np.float32)


def scansione(nome, grande=False):
    """colore, normale x e y (verso OpenGL), ruvidità, altezza: otto canali fra 0 e 1, normali fra -1 e 1."""
    fine, strati = "4" if grande else "", []
    for parte in ("diff", "nor", "rough", "disp"):
        f = Image.open(glob.glob(f"{DA}/{nome}_{parte}{fine}.*")[0])
        a = np.asarray(f, np.float32)
        a = a / (65535 if a.max() > 255 else 255)
        if parte in ("rough", "disp"):
            a = a[..., 0] if a.ndim == 3 else a
            strati.append(a[..., None])
        else:
            strati.append(a[..., :3] if parte == "diff" else a[..., :2] * 2 - 1)
    lati = {s.shape[0] for s in strati}
    assert len(lati) == 1, (nome, lati)
    return np.concatenate(strati, -1)


def gira(a):
    """Un quarto di giro: le normali girano con l'immagine."""
    b = np.rot90(a).copy()
    b[..., 3], b[..., 4] = -a_rot(a, 4), a_rot(a, 3)
    return b


def a_rot(a, i):
    return np.rot90(a[..., i])


def specchia(a):
    b = a[:, ::-1].copy()
    b[..., 3] *= -1
    return b


def misura(a, alto, largo):
    b = [np.asarray(Image.fromarray(a[..., i]).resize((largo, alto), Image.LANCZOS)) for i in range(a.shape[-1])]
    return np.stack(b, -1)


def dentro_le_assi(a, larga, bordo=0.11, sfumo=40):
    """Accosta solo il dentro delle tavole della scansione, senza i giunti, finché riempie `larga` pixel; la vena è lungo V."""
    n = a.shape[1]
    buio = lum(a[..., :3]).mean(0) + 0.6 * a[..., 6].mean(0)
    fondo = buio - gaussian_filter(buio, n / 24, mode="wrap")
    fondo = gaussian_filter(fondo, 2.0, mode="wrap")
    giunti, resto = [], fondo.copy()
    while resto.min() < 0.28 * fondo.min() and len(giunti) < 14:
        i = int(resto.argmin())
        giunti.append(i)
        resto[np.arange(i - n // 22, i + n // 22) % n] = 0
    giunti.sort()
    pezzi, i, fatto = [], 0, 0
    while fatto < larga + sfumo:
        k = i % len(giunti)
        p, q = giunti[k], giunti[(k + 1) % len(giunti)]
        q += n if q <= p else 0
        t = (q - p) * bordo
        pezzo = a[:, np.arange(int(p + t), int(q - t)) % n]
        i += 1
        if pezzo.shape[1] < sfumo * 3:
            continue
        giro = i > len(giunti)
        pezzo = np.roll(specchia(pezzo) if giro else pezzo, int((i * 0.381) % 1 * n), 0)
        pezzi.append(pezzo)
        fatto += pezzo.shape[1] - sfumo
    totale = sum(p.shape[1] - sfumo for p in pezzi)
    fuori = np.zeros((n, totale, a.shape[-1]), np.float32)
    rampa = np.linspace(0, 1, sfumo, dtype=np.float32)[None, :, None]
    x = 0
    for p in pezzi:
        peso = np.ones((1, p.shape[1], 1), np.float32)
        peso[:, :sfumo], peso[:, -sfumo:] = rampa, rampa[:, ::-1]
        fuori[:, np.arange(x, x + p.shape[1]) % totale] += p * peso
        x += p.shape[1] - sfumo
    # ogni tavola aveva la sua tinta e la sua bombatura: restano vena e nodi
    medio = np.stack([G(fuori[..., i], (n / 5, 42)) for i in range(a.shape[-1])], -1)
    return np.where(np.arange(a.shape[-1]) < 3, fuori / np.maximum(medio, 0.03), fuori - medio)


def spacchi(seme, lato, quanti, lunghi=6, largo=1.0):
    """Fessure lungo la vena, una per una: a fuso, che serpeggiano poco e si aprono nel mezzo. Da 0 a 1.
    quanti: fessure lunghe per piastrella; lunghi: in quante parti del lato sta la più lunga."""
    caso = np.random.default_rng(seme)
    fuori = np.zeros((lato, lato), np.float32)
    for _ in range(int(quanti)):
        n = int(lato / lunghi * caso.uniform(0.25, 1.0))
        t = np.linspace(0, 1, n)
        x = caso.random() * lato + lato / 2048 * (14 * np.sin(t * caso.uniform(2, 7) + caso.uniform(0, 6)) + np.cumsum(caso.normal(0, 0.45, n)))
        mezzo = largo * lato / 2048 * caso.uniform(0.7, 3.2) * np.sin(np.pi * t) ** 0.7 * (1 + 0.35 * np.sin(t * 40 + caso.uniform(0, 6)))
        y = (int(caso.integers(lato)) + np.arange(n)) % lato
        for dx in range(-7, 8):
            col = np.floor(x).astype(int) + dx
            copre = np.clip(mezzo + 0.5 - np.abs(col + 0.5 - x), 0, 1).astype(np.float32)
            np.maximum.at(fuori, (y, col % lato), copre)
    return fuori


def pendenza(alto):
    return (np.roll(alto, 1, 1) - np.roll(alto, -1, 1)) * 0.5, (np.roll(alto, -1, 0) - np.roll(alto, 1, 0)) * 0.5


def cavo(alto, *giri):
    """Occlusione dall'altezza in pixel: quanto un punto sta sotto ciò che ha intorno."""
    o = np.ones_like(alto)
    for r in giri:
        o *= 1 - 0.55 * np.clip((G(alto, r) - alto) / (r * 0.45), 0, 1)
    return o


# Segni troppo riconoscibili delle scansioni, coperti col legno accanto: (centro x, centro y, mezzi lati, da quanto più in basso)
TOPPE = {"assi_calpestate": [(0.79, 0.485, 0.075, 0.11, 0.215), (0.134, 0.225, 0.035, 0.045, 0.10)]}


def rammenda(nome, dati):
    l = dati.shape[0]
    y, x = np.mgrid[0:l, 0:l].astype(np.float32) / l
    for cx, cy, rx, ry, giu in TOPPE.get(nome, []):
        dentro = 1 - S(np.maximum(abs(x - cx) / rx, abs(y - cy) / ry), 0.80, 1.0)
        dati = mix(dati, np.roll(dati, -round(giu * l), 0), dentro)
    return dati


def salva(nome, colore, alto, nx, ny, ruvido, ao, lato=2048):
    """alto: fra 0 e 1. Le normali tengono solo x e y; z la rifà lo shader."""
    lungo = np.sqrt(nx * nx + ny * ny + 1)
    ca = np.concatenate([colore, np.clip(alto, 0, 1)[..., None]], -1)
    nr = np.stack([nx / lungo * 0.5 + 0.5, ny / lungo * 0.5 + 0.5, ruvido, ao], -1)
    ca, nr = rammenda(nome, ca), rammenda(nome, nr)
    for coda, dati, q in (("ca", ca, 92), ("nr", nr, 95)):
        f = Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
        if f.width != lato:
            f = Image.merge("RGBA", [b.resize((lato, lato), Image.LANCZOS) for b in f.split()])
        f.save(f"{A}/{nome}_{coda}.webp", quality=q, alpha_quality=95, method=4, exact=True)
    print(nome, lato, "colore", (colore.reshape(-1, 3).mean(0) * 255).round(), flush=True)


def pareggia(a):
    return np.clip(0.5 + (a - a.mean()) / (a.std() * 6), 0, 1)


def legno(nome, grande, ruotato, toni, contrasto, fessure, seme, forza=1.0, in_piu=None, lato=2048, larga=None):
    """Ogni legno: vena vera di una scansione, tavolozza nostra, spacchi e rilievo propri."""
    a = scansione(FONTI[nome], grande)
    a = gira(a) if ruotato else a
    a = dentro_le_assi(a, larga or lato)
    meta = a.shape[0] // 2 if grande else a.shape[0]
    if grande:  # mezza altezza di una scansione da 2 m: si richiude sfumando i due capi
        s = 260
        r = np.linspace(0, 1, s, dtype=np.float32)[:, None, None]
        b = a[: meta + s].copy()
        b[:s] = b[:s] * r + b[meta : meta + s] * (1 - r)
        a = b[:meta]
    a = misura(a, lato, lato)
    g = lum(a[..., :3])
    g = 0.5 + np.clip(g - 1, -0.40, 0.24) * contrasto
    n = rumore(seme, 5, lato, 1.8, (3, 1))
    fibra = rumore(seme + 1, 300, lato, 1.6, (30, 1)) - 0.5
    crepe = np.maximum(spacchi(seme + 2, lato, fessure * 130, 1.6, 1.25), 0.75 * spacchi(seme + 5, lato, fessure * 1100, 7, 0.5))
    c = tavolozza(g + (n - 0.5) * 0.16 + fibra * 0.14, *toni)
    alto = 0.55 + np.clip(a[..., 6], -0.3, 0.3) * 0.5 + (g - 0.5) * 0.35 + fibra * 0.10 - crepe * 0.5
    px, py = pendenza(G(-crepe * 5.0 + fibra * 1.6 + (g - 0.5) * 3.0, 0.7))
    nx, ny = (a[..., 3] * 1.1 + px) * forza, (a[..., 4] * 1.1 + py) * forza
    ruvido = np.clip(0.82 + np.clip(a[..., 5], -0.2, 0.2) * 0.6 + (n - 0.5) * 0.08 + crepe * 0.1, 0.3, 1)
    c *= (1 - 0.72 * crepe)[..., None]
    dati = dict(c=c, alto=alto, nx=nx, ny=ny, ruvido=ruvido, crepe=crepe, n=n, g=g, lato=lato)
    if in_piu:
        in_piu(dati)
    salva(nome, dati["c"], dati["alto"], dati["nx"], dati["ny"], dati["ruvido"], (1 - 0.6 * crepe) * cavo(dati["alto"] * 8, 3, 14), lato)


def assi_mare():
    """Assi ingrigite da sale e sole. 1 m."""
    legno("assi_mare", False, True, [(0.0, (0.20, 0.185, 0.17)), (0.35, (0.43, 0.41, 0.385)), (0.55, (0.57, 0.55, 0.52)), (1.0, (0.76, 0.745, 0.71))], 1.5, 0.30, 11, 1.25)


def assi_calpestate():
    """Assi di camminamento: bruno grigie, lucide sulla vena dura dove si passa. 1 m."""

    def passi(d):
        strusci = rumore(31, 60, d["lato"], 1.7, (1, 2))
        dura = S(d["g"], 0.5, 0.7)
        d["c"] = mix(d["c"], (0.52, 0.44, 0.34), dura * 0.35)
        d["ruvido"] -= 0.20 * dura
        d["alto"] += 0.08 * dura
        ammacca = S(strusci, 0.90, 0.98)
        d["c"] *= (1 - 0.18 * ammacca)[..., None]
        px, py = pendenza(-ammacca * 3)
        d["nx"] += px
        d["ny"] += py

    legno("assi_calpestate", True, False, [(0.0, (0.13, 0.10, 0.075)), (0.4, (0.33, 0.275, 0.215)), (0.6, (0.44, 0.38, 0.305)), (1.0, (0.62, 0.55, 0.45))], 1.5, 0.20, 21, 1.15, passi)


def trave_vecchia():
    """Travi di quercia squadrate ad ascia: colpi concavi di traverso, spacchi lunghi. 1,2 m."""

    def ascia(d):
        l = d["lato"]
        caso = np.random.default_rng(41)
        y, x = np.mgrid[0:l, 0:l].astype(np.float32)
        alto = np.full((l, l), 9.0, np.float32)
        storta = (rumore(42, 4, l) - 0.5) * 60
        for riga in range(15):
            for col in range(7):
                cy, cx = (riga + caso.uniform(-0.35, 0.35)) * l / 15, (col + caso.uniform(-0.3, 0.3) + 0.5 * (riga % 2)) * l / 7
                dy = (y + storta - cy + l / 2) % l - l / 2
                dx = (x - cx + l / 2) % l - l / 2
                a = caso.uniform(-0.35, 0.10)
                u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
                alto = np.minimum(alto, (u / (l * 0.100)) ** 2 + (v / (l * 0.058)) ** 2 + 0.25 * v / (l * 0.058) + caso.uniform(0, 0.35))
        alto = G(np.minimum(alto, 1.8), 2.5)
        px, py = pendenza(alto * 17)
        d["nx"] += px
        d["ny"] += py
        d["alto"] += (alto - alto.mean()) * 0.16
        d["c"] *= (0.90 + 0.14 * np.clip(alto, 0, 1.6))[..., None]

    legno("trave_vecchia", True, False, [(0.0, (0.085, 0.062, 0.045)), (0.4, (0.255, 0.195, 0.145)), (0.6, (0.36, 0.285, 0.215)), (1.0, (0.55, 0.455, 0.36))], 1.5, 0.34, 40, 1.0, ascia)


def legno_marcio():
    """Legno fradicio del relitto: nero bruno, rotto a cubetti, con la fibra che si sfalda. 0,8 m."""

    def marcio(d):
        l = d["lato"]
        traverso = np.maximum(0, 1 - np.abs(rumore(51, 60, l, 2.1, (1, 9)) - 0.5) / 0.018) * S(rumore(52, 6, l), 0.45, 0.62)
        tenero = S(rumore(53, 7, l, 1.7, (4, 1)), 0.60, 0.80)
        d["c"] = mix(d["c"], (0.36, 0.26, 0.16), tenero * 0.55)
        d["c"] *= (1 - 0.65 * traverso)[..., None]
        sfalda = rumore(54, 120, l, 1.5, (9, 1)) * tenero
        d["alto"] += -0.35 * traverso - 0.22 * tenero + 0.20 * sfalda
        px, py = pendenza(G(-traverso * 4 - tenero * 10 + sfalda * 5, 0.8))
        d["nx"] += px
        d["ny"] += py
        d["ruvido"] += 0.08

    legno("legno_marcio", True, False, [(0.0, (0.045, 0.035, 0.028)), (0.4, (0.135, 0.105, 0.082)), (0.6, (0.205, 0.165, 0.13)), (1.0, (0.40, 0.335, 0.265))], 1.2, 0.42, 50, 1.2, marcio)


def corteccia_vite():
    """Tronco di vite vecchia: strisce di corteccia che si staccano. 0,5 m, 1024."""
    a = scansione("japanese_cedar_bark")
    a = misura(a, 1024, 1024)
    g = lum(a[..., :3])
    g = 0.5 + (g / G(g, 60) - 1) * 0.9
    strisce = rumore(61, 26, 1024, 1.9, (9, 1))
    bordo = spacchi(62, 1024, 170, 2.5, 3.2)
    c = tavolozza(g + (strisce - 0.5) * 0.4, (0, (0.10, 0.075, 0.055)), (0.5, (0.335, 0.27, 0.21)), (1, (0.57, 0.495, 0.41)))
    c *= (1 - 0.6 * bordo)[..., None]
    px, py = pendenza(G(strisce * 9 - bordo * 5, 0.8))
    alto = 0.3 + strisce * 0.4 + (g - 0.5) * 0.4 - bordo * 0.25
    salva("corteccia_vite", c, alto, a[..., 3] * 1.2 + px, a[..., 4] * 1.2 + py, 0.88 + 0 * g, cavo(alto * 14, 3, 12), 1024)


def muro_rosa():
    """L'intonaco sotto il rosa: calce e sabbia, con la malta di fondo dove manca. Il rosa lo stende lo shader. 2 m."""
    a = scansione("rough_plaster_broken")
    g = lum(a[..., :3])
    piano = np.clip(g / G(g, 90) - 1, -0.4, 0.4)
    fondo = S(-a[..., 6] + G(a[..., 6], 120), 0.015, 0.05)
    l = g.shape[0]
    grana = rumore(71, 420, l, 1.5) - 0.5
    macchia = rumore(72, 5, l)
    c = tavolozza(0.5 + piano * 0.9 + grana * 0.16 + (macchia - 0.5) * 0.25, (0, (0.44, 0.40, 0.345)), (0.5, (0.68, 0.64, 0.57)), (1, (0.84, 0.81, 0.75)))
    sasso = rumore(73, 130, l, 2.4)
    malta = tavolozza(0.5 + piano + grana * 0.25 + (sasso - 0.5) * 0.35, (0, (0.27, 0.245, 0.21)), (0.5, (0.45, 0.415, 0.36)), (1, (0.63, 0.59, 0.52)))
    c = mix(c, 0, fondo) + malta * fondo[..., None]
    px, py = pendenza(grana * 2.2 + sasso * fondo * 3)
    alto = pareggia(a[..., 6]) * 0.7 + 0.15 + grana * 0.1
    salva("muro_rosa", c, alto, a[..., 3] * 1.1 + px, a[..., 4] * 1.1 + py, 0.90 + 0.05 * grana, cavo(a[..., 6] * 60, 4, 16))


def granuli(seme, lato, scuro, chiaro):
    """Cristalli del granito: feldspato chiaro, quarzo grigio, mica nera. Valore di tono e rilievo."""
    from scipy.spatial import cKDTree

    caso = np.random.default_rng(seme)
    punti = caso.random((140000, 2)) * lato
    y, x = np.mgrid[0:lato, 0:lato].astype(np.float32)
    sx, sy = (rumore(seme + 1, 260, lato) - 0.5) * 7, (rumore(seme + 2, 260, lato) - 0.5) * 7
    chi = cKDTree(punti, boxsize=lato).query(np.stack([(y + sy).ravel() % lato, (x + sx).ravel() % lato], 1), workers=-1)[1]
    tipo = caso.random(140000)
    valore = np.where(tipo < scuro, caso.uniform(0.05, 0.25, 140000), np.where(tipo > 1 - chiaro, caso.uniform(0.75, 1.0, 140000), caso.uniform(0.40, 0.62, 140000)))
    v = valore[chi].reshape(lato, lato).astype(np.float32)
    return G(v, 0.7)


def granito():
    """Pietra di base: granito beige grigio sbozzato, mangiato dal sale. 1,5 m."""
    a = scansione("worn_rock_natural_01")
    l = a.shape[0]
    grani, largo = granuli(81, l, 0.10, 0.16), rumore(84, 4, l)
    g = lum(a[..., :3])
    g = np.clip(g / G(g, 80) - 1, -0.4, 0.4)
    c = tavolozza(grani * 0.62 + 0.19 + g * 0.8, (0.1, (0.20, 0.185, 0.165)), (0.5, (0.475, 0.455, 0.42)), (0.9, (0.69, 0.67, 0.625)))
    c = mix(c, c * np.array([1.05, 0.97, 0.87], np.float32), S(largo, 0.5, 0.9) * 0.7)
    alveoli = S(rumore(85, 60, l, 2.6), 0.95, 1.0)  # il sale scava alveoli da un centimetro
    c *= (1 - 0.35 * alveoli)[..., None]
    px, py = pendenza(G(grani, 1) * 1.1 - G(alveoli, 1.5) * 3.5)
    alto = pareggia(a[..., 6]) * 0.75 + 0.15 - alveoli * 0.25 + (grani - 0.5) * 0.08
    salva("granito", c, alto, a[..., 3] * 1.15 + px, a[..., 4] * 1.15 + py, 0.86 - 0.18 * S(grani, 0.7, 1.0) + 0.05 * alveoli, cavo(alto * 18, 3, 12))


def blocchi_pilone():
    """Blocchi dei piloni: granito scuro lavorato a punta, file di colpi obliqui. 1,5 m."""
    a = np.roll(gira(scansione("worn_rock_natural_01")), (700, 300), (0, 1))
    l = a.shape[0]
    grani = granuli(91, l, 0.20, 0.09)
    y, x = np.mgrid[0:l, 0:l].astype(np.float32)
    storta = (rumore(92, 7, l, 2.4) - 0.5) * 26
    fila = (x + y + storta) / l * 46  # 46 file intere per lato: continua sul bordo
    passo = np.abs(fila % 1 - 0.5) * 2
    colpo = np.clip(1 - passo / 0.62, 0, 1) * S(rumore(93, 60, l, 2.0), 0.18, 0.55) * S(rumore(94, 5, l), 0.10, 0.45)
    colpo = G(colpo, 1.6)
    tono = rumore(95, 4, l)
    c = tavolozza(grani * 0.5 + 0.25 + colpo * 0.10, (0.1, (0.13, 0.13, 0.125)), (0.5, (0.385, 0.375, 0.35)), (0.9, (0.60, 0.585, 0.55)))
    c = mix(c, c * np.array([0.99, 0.96, 0.88], np.float32), S(tono, 0.45, 0.85))
    px, py = pendenza(G(grani, 1) * 1.2 - colpo * 11)
    alto = pareggia(a[..., 6]) * 0.35 + 0.45 - colpo * 0.35
    salva("blocchi_pilone", c, alto, a[..., 3] * 0.9 + px, a[..., 4] * 0.9 + py, 0.84 - 0.15 * S(grani, 0.7, 1.0), cavo(-colpo * 6, 3, 9))


def ardesia_vecchia():
    """Lastre vecchie di tetto: spacco a gradini sottili, grigio azzurro e violetto. Lichene e muschio li mette lo shader. 1,5 m."""
    a = scansione("lichen_rock")
    l = a.shape[0]
    base = 0.72 * rumore(101, 3, l, 2.6, (1, 1.6)) + 0.28 * rumore(102, 10, l, 2.5, (1, 1.6)) + 0.02 * rumore(103, 90, l, 1.6)
    gradini = base * 5
    dentro = gradini % 1
    scalino = np.floor(gradini) + S(dentro, 0.0, 0.05)
    alto = G(scalino.astype(np.float32), 0.8)
    velo = (rumore(104, 90, l, 1.9, (1, 3)) - 0.5) * 0.7
    tinta = rumore(105, 4, l)
    c = tavolozza(0.5 + velo * 0.35 + (rumore(106, 11, l) - 0.5) * 0.35, (0, (0.15, 0.165, 0.185)), (0.5, (0.275, 0.295, 0.325)), (1, (0.43, 0.45, 0.475)))
    c = mix(c, c * np.array([1.09, 0.98, 1.01], np.float32), S(tinta, 0.55, 0.85))
    c = mix(c, c * np.array([1.18, 1.04, 0.82], np.float32), S(rumore(107, 7, l), 0.78, 0.95) * 0.8)  # ferro che affiora
    px, py = pendenza(alto * 3.2 + velo * 1.8)
    salva("ardesia_vecchia", c * (0.94 + 0.10 * S(dentro, 0, 0.3))[..., None], alto / alto.max() * 0.8 + 0.1 + velo * 0.08, a[..., 3] * 0.10 + px, a[..., 4] * 0.10 + py, 0.60 + velo * 0.16, cavo(alto * 2, 3, 9))


def ferro_forgiato():
    """Ferro battuto sul mare: facce di martello, squame di ruggine. Alfa alta dove il ferro è nudo. 0,5 m, 1024."""
    a = misura(scansione("rust_coarse_01"), 1024, 1024)
    l = 1024
    caso = np.random.default_rng(111)
    y, x = np.mgrid[0:l, 0:l].astype(np.float32)
    martello = np.full((l, l), 9.0, np.float32)
    for cy, cx, r, su in caso.random((150, 4)):
        dy, dx = (y - cy * l + l / 2) % l - l / 2, (x - cx * l + l / 2) % l - l / 2
        martello = np.minimum(martello, (dx * dx + dy * dy) / (42 + 40 * r) ** 2 + su * 0.5)
    martello = G(np.minimum(martello, 1.5), 2)
    creste = S(martello, 0.55, 1.15)  # fra un colpo e l'altro resta l'acqua: lì comincia la ruggine
    chiazze, squame = rumore(112, 3, l, 2.0), rumore(113, 60, l, 1.7)
    ruggine = S(chiazze * 0.80 + creste * 0.16 + (squame - 0.5) * 0.22, 0.50, 0.95) * 0.85
    g = lum(a[..., :3])
    g = g / G(g, 40) - 1
    grana, striscio = rumore(114, 240, l, 1.5) - 0.5, rumore(116, 150, l, 1.6, (1, 9)) - 0.5
    nudo = tavolozza(0.55 - creste * 0.28 + grana * 0.10 + striscio * 0.22 + (rumore(117, 7, l) - 0.5) * 0.5, (0, (0.15, 0.148, 0.15)), (0.5, (0.275, 0.272, 0.275)), (1, (0.44, 0.435, 0.43)))
    rosso = tavolozza(0.5 + g * 0.7 + grana * 0.2 + (rumore(115, 12, l) - 0.5) * 0.7, (0, (0.125, 0.085, 0.065)), (0.5, (0.225, 0.145, 0.100)), (1, (0.335, 0.215, 0.140)))
    c = nudo * (1 - ruggine[..., None]) + rosso * ruggine[..., None]
    px, py = pendenza(G(martello, 3.5) * 9 + G(ruggine, 2) * 1.6 + ruggine * G(squame, 1) * 2)
    px, py = px + a[..., 3] * 0.35 * ruggine, py + a[..., 4] * 0.35 * ruggine
    salva("ferro_forgiato", c, 1 - ruggine, px, py, 0.46 + 0.14 * creste + 0.36 * ruggine + striscio * 0.10, cavo(martello * 6, 5, 14), l)


def ferro_rugginoso():
    """Ferro lasciato al mare: croste che si alzano a strati, bruno scuro dove sono cadute, arancio dove la ruggine è fresca. 0,5 m, 1024."""
    l = 1024
    larghe, medie, fini = rumore(141, 4, l, 3.0), rumore(142, 12, l, 2.8), rumore(143, 90, l, 1.6)
    spesso = larghe * 0.62 + medie * 0.34 + fini * 0.04
    strati = sum(S(spesso, t, t + 0.018) for t in (0.36, 0.46, 0.55, 0.64)) / 4  # ogni crosta finisce con un gradino netto
    orlo = np.clip(strati - G(strati, 5), 0, 1) * 4
    bolle = S(rumore(144, 42, l, 2.2), 0.78, 0.95)
    fresca, colata = rumore(145, 5, l, 2.8), rumore(146, 30, l, 1.7, (9, 1))
    t = 0.18 + strati * 0.34 + (fresca - 0.5) * 0.55 + (colata - 0.5) * 0.25 + (fini - 0.5) * 0.10 + orlo * 0.10
    c = tavolozza(t, (0, (0.125, 0.100, 0.088)), (0.35, (0.215, 0.145, 0.108)), (0.65, (0.305, 0.190, 0.125)), (1, (0.410, 0.265, 0.160)))
    px, py = pendenza(strati * 9 + bolle * 2.2 + G(medie, 2) * 7 + fini * 2.2)
    salva("ferro_rugginoso", c, 0.2 + strati * 0.6, px, py, 0.93 - 0.10 * (1 - strati), cavo(strati * 7, 3, 9), l)


def tela_cerata():
    """Tela di vela cerata ocra: ferzi da 60 cm cuciti a due file di punti, fili grossi, cera opaca. 1,2 m. La trama è grana_tela."""
    l = 2048
    y, x = np.mgrid[0:l, 0:l].astype(np.float32) * 1200 / l  # millimetri
    # il filo di canapa non è mai uguale: righe fini nei due versi, che da lontano dicono tessuto
    fili = (rumore(121, 260, l, 1.2, (60, 1)) + rumore(122, 260, l, 1.2, (1, 60)) - 1) * 0.5
    grossi = S(rumore(123, 300, l, 1.3, (70, 1)), 0.80, 0.95) + S(rumore(124, 300, l, 1.3, (1, 70)), 0.80, 0.95)
    d = (x + 300) % 600 - 300  # distanza dalla cucitura più vicina
    sormonto = S(d, -19, -17) * (1 - S(d, 17, 19))  # i due teli si sovrappongono per 3,6 cm
    punti = np.zeros((l, l), np.float32)
    for lato in (-13, 13):
        t = (y + lato * 0.2) % (1200 / 133) - 4.5
        punti = np.maximum(punti, (1 - S(abs(d - lato - t * 0.25), 0.7, 1.5)) * (1 - S(abs(t), 2.6, 3.5)))
    tira = np.exp(-((abs(d) - 22) / 9) ** 2) * rumore(125, 40, l, 1.6, (1, 3))  # la cucitura arriccia la tela
    onda, cera = rumore(126, 4, l, 2.8), rumore(127, 7, l)
    piega = np.exp(-(((rumore(128, 3, l, 3.0) - 0.5) / 0.03) ** 2)) * S(rumore(129, 5, l), 0.45, 0.8)  # righe di piegatura, cera rotta
    c = tavolozza(0.5 + (cera - 0.5) * 0.35 + fili * 0.55 + grossi * 0.08 + piega * 0.16 + sormonto * 0.05, (0, (0.285, 0.225, 0.145)), (0.5, (0.455, 0.370, 0.240)), (1, (0.625, 0.535, 0.385)))
    c *= (1 - 0.22 * np.exp(-((abs(d) - 20) / 3) ** 2) - 0.12 * tira)[..., None]
    c = mix(c, (0.60, 0.54, 0.43), punti * 0.8)
    px, py = pendenza(onda * 26 + G(piega, 2) * 2.2 + sormonto * 2.2 + tira * 5 + G(punti, 1) * 2.4 + fili * 1.6 + grossi * 0.9)
    salva("tela_cerata", c, 0.45 + fili * 0.4 + sormonto * 0.1, px, py, 0.84 + 0.10 * (cera - 0.5) - 0.06 * piega, cavo(sormonto * 2 + tira * 4, 4, 14))


def canapa_grossa():
    """Gomena di tre legnoli, modellata in Blender. 0,16 m: una ripetizione gira attorno a una cima da 5 cm. Lunga lungo U. 1024."""
    d = np.load(f"{RIL}/gomena.npy")
    l = d.shape[0]
    z = d[..., 0] / 0.16 * l
    filo, pelo = d[..., 1], d[..., 2]
    fibra = rumore(131, 260, l, 1.4, (1, 14)) - 0.5
    g = np.clip((d[..., 0] - np.percentile(d[..., 0], 2)) / 0.022, 0, 1)
    c = tavolozza(0.28 + 0.42 * g + (filo - 0.5) * 0.26 + fibra * 0.30, (0, (0.15, 0.105, 0.06)), (0.5, (0.47, 0.375, 0.245)), (1, (0.74, 0.635, 0.46)))
    c = mix(c, (0.76, 0.67, 0.50), pelo * 0.6)
    px, py = pendenza(z * 0.55 + fibra * 2.5)
    salva("canapa_grossa", c, g, np.clip(px, -1.8, 1.8), np.clip(py, -1.8, 1.8), 0.90 + 0 * g, np.clip(0.35 + 0.65 * S(g, 0.0, 0.6), 0, 1), l)


def denti_di_cane():
    """Balani modellati in Blender, da stendere sopra qualunque materiale: l'alfa dice dove c'è il guscio. 0,4 m, 1024."""
    d = np.load(f"{RIL}/denti.npy")
    l = d.shape[0]
    c_e, z = S(d[..., 0], 0.00005, 0.0004), d[..., 0] / 0.4 * l
    caso, parte = d[..., 1], d[..., 2]
    righe = rumore(141, 200, l, 1.5) - 0.5
    c = tavolozza(0.34 + np.clip(d[..., 0] / 0.007, 0, 1) * 0.42 + (caso - 0.5) * 0.30 + righe * 0.25, (0, (0.27, 0.245, 0.195)), (0.5, (0.60, 0.565, 0.49)), (1, (0.84, 0.81, 0.745)))
    c = mix(c, (0.075, 0.07, 0.06), S(parte, 1.35, 1.9))
    c = mix(c, c * np.array([0.92, 0.95, 0.80], np.float32), S(rumore(142, 7, l), 0.55, 0.85) * 0.8)
    px, py = pendenza(G(z, 0.6) + righe * 0.8)
    salva("denti_di_cane", c, c_e * (0.45 + 0.55 * np.clip(d[..., 0] / 0.006, 0, 1)), np.clip(px, -2, 2), np.clip(py, -2, 2), 0.78 - 0.1 * righe, np.clip(cavo(z, 3, 8) * (1 - 0.5 * S(parte, 1.4, 2)), 0, 1), l)


def fango():
    """Fango della bassa marea: limo scuro, umido nelle conche. 1,5 m, 1024."""
    a = misura(scansione("brown_mud_03"), 1024, 1024)
    g = lum(a[..., :3])
    g = g / G(g, 50) - 1
    conca = pareggia(a[..., 6])
    c = tavolozza(0.5 + g * 0.9 + (conca - 0.5) * 0.4, (0, (0.085, 0.075, 0.06)), (0.5, (0.235, 0.21, 0.17)), (1, (0.42, 0.385, 0.32)))
    salva("fango", c, conca, a[..., 3] * 1.1, a[..., 4] * 1.1, 0.30 + 0.5 * S(conca, 0.35, 0.65), cavo(conca * 22, 4, 14), 1024)


def roccia_viva():
    """Scoglio a strati, grigio bruno con quarzo. 1,8 m."""
    a = scansione("quarry_wall_02")
    g = lum(a[..., :3])
    g = g / G(g, 110) - 1
    conca = pareggia(a[..., 6])
    tinta = a[..., :3] / lum(a[..., :3])[..., None].clip(0.02)
    c = tavolozza(0.48 + g * 0.55 + (conca - 0.5) * 0.3, (0, (0.15, 0.14, 0.125)), (0.5, (0.385, 0.365, 0.33)), (1, (0.69, 0.665, 0.61))) * (0.6 + 0.4 * tinta)
    salva("roccia_viva", c, conca, a[..., 3] * 1.3, a[..., 4] * 1.3, 0.72 + 0.2 * (1 - S(g, 0.1, 0.5)), cavo(conca * 30, 4, 16))


def comuni():
    """Le trame fitte e le maschere comuni a tutti."""
    l = 1024
    vena = rumore(201, 210, l, 1.5, (16, 1)) - 0.5
    pori = S(rumore(202, 170, l, 2.2, (12, 1)), 0.90, 0.98)
    grani = granuli(205, l, 0.15, 0.15) - 0.5
    sabbia = rumore(204, 330, l, 1.3) - 0.5
    t = misura(scansione("hessian_230"), l // 2, l // 2)
    t = np.tile(t, (2, 2, 1))
    tg = lum(t[..., :3])
    tg = tg / G(tg, 30) - 1
    for nome, alto, tono, nx, ny in (("legno", vena * 3 - pori * 3, vena * 0.9 - pori * 0.5, 0, 0), ("pietra", grani * 2 + sabbia * 2.6, grani * 0.35 + sabbia * 0.45, 0, 0), ("tela", tg * 0, tg * 0.55, t[..., 3] * 1.1, t[..., 4] * 1.1)):
        px, py = pendenza(alto)
        px, py = px + nx, py + ny
        r = np.sqrt(px * px + py * py + 1)
        f = np.stack([px / r * 0.5 + 0.5, py / r * 0.5 + 0.5, np.clip(0.5 + tono * 0.5, 0, 1)], -1)
        Image.fromarray((f * 255 + 0.5).astype(np.uint8)).save(f"{A}/grana_{nome}.webp", quality=95, method=4)
    for nome in ("segni", "scaglie"):
        Image.open(f"{MAS}/porto_{nome}.png").save(f"{A}/{nome}.webp", quality=93, alpha_quality=93, method=4, exact=True)
    print("trame e maschere")


TUTTI = [assi_mare, assi_calpestate, trave_vecchia, legno_marcio, corteccia_vite, muro_rosa, granito, blocchi_pilone, ardesia_vecchia,
         ferro_forgiato, ferro_rugginoso, tela_cerata, canapa_grossa, denti_di_cane, fango, roccia_viva, comuni]

if __name__ == "__main__":
    DA, RIL, MAS, A = sys.argv[1:5]
    Path(A).mkdir(parents=True, exist_ok=True)
    for f in TUTTI:
        if len(sys.argv) < 6 or f.__name__ in sys.argv[5:]:
            f()
