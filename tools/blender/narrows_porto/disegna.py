"""Pianta e sezione quotate del porto, in SVG, dalle misure di pianta.py e dai passaggi misurati.

    python disegna.py percorsi.json CARTELLA_DI_USCITA
"""
import json
import os
import sys

import pianta as P

S = 22  # pixel per metro
X0, X1, Y0, Y1 = -35.0, 49.0, -13.0, 67.0
TINTE = {0: "#e2cf9f", 3.5: "#d9d4ca", 6.7: "#cfc7ba", 10.5: "#d7c3b2", 13.7: "#cbb7a6", 17.0: "#bfcab4", 20.0: "#b3bfa8", 23.0: "#a9bcc6"}
CORTI = {"Rimessa delle barche": "Rimessa", "Loggia del pesce": "Loggia del pesce"}


def main(percorsi, uscita):
    dati = json.load(open(percorsi))
    larg, alt = (X1 - X0) * S, (Y1 - Y0) * S
    o = []

    def px(x):
        return (x - X0) * S

    def py(y):
        return (Y1 - y) * S

    def rett(x0, x1, y0, y1, colore, extra=""):
        o.append(f'<rect x="{px(x0):.1f}" y="{py(y1):.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}" fill="{colore}" {extra}/>')

    def testo(x, y, t, dim=22, peso=400, colore="#1b1a18", ancora="middle", fondo=True):
        alone = 'paint-order="stroke" stroke="#ffffffcc" stroke-width="5" stroke-linejoin="round"' if fondo else ""
        o.append(f'<text x="{px(x):.1f}" y="{py(y):.1f}" font-size="{dim}" font-weight="{peso}" fill="{colore}" text-anchor="{ancora}" {alone}>{t}</text>')

    rett(X0, X1, Y0, Y1, "#9cc4ca")
    rett(-2, X1, Y0, 0, TINTE[0])
    for a in ((9.5, X1, 10, Y1), (40, X1, 0, 10), (1, 9.5, 65.9, Y1)):
        rett(*a, "#8f8d88")
    o.append(f'<path d="M{px(-32)} {py(45)}L{px(-20)} {py(43.6)}L{px(-9)} {py(45)}L{px(-8)} {py(58)}L{px(-13)} {py(62.6)}L{px(-29)} {py(63)}L{px(-33)} {py(56)}Z" fill="#8f8d88"/>')
    rett(-29, -12, 46, 61, TINTE[23.0])
    o.append(f'<path d="M{px(-24.5)} {py(45)}V{py(62)}M{px(-13.5)} {py(45)}V{py(62)}" stroke="#4a4843" stroke-width="3" stroke-dasharray="10 9"/>')
    for nome, (x0, x1, y0, y1, z) in {**P.PIANI, **P.PIANEROTTOLI}.items():
        if nome != "Promontorio":
            rett(x0, x1, y0, y1, TINTE[z])
    x0, x1, y0, y1, _ = P.SCIVOLO
    rett(x0, x1, y0, y1, "#cdbf9f", 'stroke="#5b564e" stroke-width="2"')
    rett(36, 40, 0, 4, TINTE[3.5])
    for x, y, _z, verso, largo, n, _a, ped in P.SCALE.values():
        lungo = (n - 1) * ped
        if verso == "y":
            rett(x - largo / 2, x + largo / 2, y, y + lungo, "#f4f1ea", 'stroke="#5b564e" stroke-width="2"')
            for i in range(1, n - 1):
                o.append(f'<path d="M{px(x-largo/2):.1f} {py(y+i*ped):.1f}H{px(x+largo/2):.1f}" stroke="#8a857b" stroke-width="1.2"/>')
        else:
            a, b = (x - lungo, x) if verso == "-x" else (x, x + lungo)
            rett(a, b, y - largo / 2, y + largo / 2, "#f4f1ea", 'stroke="#5b564e" stroke-width="2"')
            for i in range(1, n - 1):
                o.append(f'<path d="M{px(a+i*ped):.1f} {py(y-largo/2):.1f}V{py(y+largo/2):.1f}" stroke="#8a857b" stroke-width="1.2"/>')
    aperti = ("Loggia del pesce", "Rimessa delle barche")
    for nome, (x0, x1, y0, y1, *_r) in P.EDIFICI.items():
        rett(x0, x1, y0, y1, "#fbf8f2" if nome in aperti else "#6f6259", 'stroke="#2b2926" stroke-width="7"')
        if nome in aperti:
            luci, larga = (4, 2.6) if nome.startswith("Loggia") else (2, 4.0)
            pila = ((x1 - x0) - luci * larga) / (luci + 1)
            for i in range(luci):
                a = x0 + pila + i * (pila + larga)
                rett(a, a + larga, y0 - 0.2, y0 + 0.2, "#fbf8f2")
        elif nome == "Veleria":
            rett(x1 - 0.18, x1 + 0.18, 38.4, 39.6, "#fff")
        else:
            c = (x0 + x1) / 2
            rett(c - 0.6, c + 0.6, y0 - 0.18, y0 + 0.18, "#fff")
    rett(23.3, 23.7, 15.75, 16.95, "#fff", 'stroke="#2b2926" stroke-width="2"')
    rett(23.5, 24, 10, 10.8, "#2b2926")
    rett(27, 29, 10, 10.8, "#2b2926")
    x, y, r, _ = P.TORRE
    o.append(f'<circle cx="{px(x)}" cy="{py(y)}" r="{(r+1.3)*S}" fill="#8f8d88"/><circle cx="{px(x)}" cy="{py(y)}" r="{r*S}" fill="#fbf8f2" stroke="#2b2926" stroke-width="7"/>')
    x, y, r, _ = P.GRU
    o.append(f'<circle cx="{px(x)}" cy="{py(y)}" r="{r*S}" fill="#efe9dd" stroke="#2b2926" stroke-width="5"/><path d="M{px(x+.3)} {py(y)}V{py(-3)}" stroke="#7a5a36" stroke-width="9"/><circle cx="{px(x+.3)}" cy="{py(-3)}" r="11" fill="#7a5a36"/>')
    x0, x1, y0, y1, _ = P.PONTE
    rett(x0, x1, y0, y1, "#c9a878", 'stroke="#5b4021" stroke-width="3"')
    rett(10, 17, -9.5, -7.2, "#b08d62", 'rx="24"')
    rett(2, 10, 49.5, 51.5, "#7f9a6a")
    for nome, x0, x1, y0, y1, *_r in P.OGGETTI:
        rett(x0, x1, y0, y1, "#b08d62", 'stroke="#5b4021" stroke-width="2"')

    nomi = list(P.PERCORSI)
    for n, nome in enumerate(nomi, 1):
        principale, _q, punti = P.PERCORSI[nome]
        d = "M" + "L".join(f"{px(a):.1f} {py(b):.1f}" for a, b in punti)
        o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{13 if principale else 9}" stroke-linejoin="round" stroke-linecap="round"/>')
        o.append(f'<path d="{d}" fill="none" stroke="{"#a3341f" if principale else "#1f5d8c"}" stroke-width="{8 if principale else 5}" stroke-linejoin="round" stroke-linecap="round" {"" if principale else "stroke-dasharray=" + chr(34) + "3 11" + chr(34)}/>')
    segni = {1: (27.75, -2.2), 2: (25.5, 19.6), 3: (17.3, 24.35), 4: (28.25, 28.0), 5: (28.25, 45.0), 6: (13.6, 52.65), 7: (39, 54.2),
             8: (12.6, 7.6), 9: (33.0, 14.2), 10: (16.5, 12.5), 11: (2.5, 5.2), 12: (3.6, 3.4), 13: (-6, 52)}
    for n, (x, y) in segni.items():
        c = "#a3341f" if P.PERCORSI[nomi[n - 1]][0] else "#1f5d8c"
        o.append(f'<circle cx="{px(x)}" cy="{py(y)}" r="19" fill="{c}" stroke="#fff" stroke-width="3"/><text x="{px(x)}" y="{py(y)+8}" font-size="23" font-weight="700" fill="#fff" text-anchor="middle">{n}</text>')

    for nome, (x0, x1, y0, y1, *_r) in P.EDIFICI.items():
        cy = {"Loggia del pesce": 14.4, "Rimessa delle barche": 11.2}.get(nome, (y0 + y1) / 2)
        testo((x0 + x1) / 2, cy, CORTI.get(nome, nome), 25, 700, "#1b1a18" if nome in aperti else "#fff", fondo=nome in aperti)
        if nome not in aperti:
            testo((x0 + x1) / 2, cy - 1.2, f"{x1-x0:.0f} × {y1-y0:.0f} m" if (x1 - x0) % 1 == 0 else f"{x1-x0:.1f} × {y1-y0:.0f} m".replace(".", ","), 20, 400, "#fff", fondo=False)
    testo(-4.5, 3.8, "Torre", 25, 700)
    testo(7.5, 4.4, "Gru", 25, 700)
    testo(33.5, -4, "Scivolo", 23, 700)
    testo(33.5, -5.1, "5 m, 14°", 20)
    testo(13.5, -8.7, "Barca", 22, 700, fondo=False)
    testo(-6, 54, "Ponte di corda, 14 m", 23, 700)
    testo(-20.5, 57.5, "Promontorio +23,0", 25, 700)
    testo(-19, 47, "arco di mare sotto", 20)
    testo(-22, 25, "Mare", 34, 700, "#23565f", fondo=False)
    testo(20, -4.6, "Spiaggia 0,0", 25, 700)
    testo(16.8, 1.0, "Banchina +3,5", 25, 700)
    testo(13.4, 21.2, "Terrazza delle reti +10,5", 25, 700)
    testo(15.5, 44.5, "Piano della veleria +17,0", 25, 700)
    testo(18.6, 50.2, "Piano della locanda +23,0", 25, 700)
    testo(6, 48.0, "pergola e tavoli", 19)
    testo(25.5, 16.0, "+6,7", 21, 700)
    testo(43.6, 55.0, "via terra", 22, 700)
    testo(40, 38, "Rupe", 30, 700, "#fff", fondo=False)
    a, b = px(-33), py(-10.5)
    o.append(f'<path d="M{a} {b}h{10*S}M{a} {b-9}v18M{a+5*S} {b-9}v18M{a+10*S} {b-9}v18" stroke="#1b1a18" stroke-width="4"/>')
    testo(-33, -9.4, "0", 20, fondo=False)
    testo(-23, -9.4, "10 m", 20, fondo=False)
    testa = f'xmlns="http://www.w3.org/2000/svg" font-family="Alegreya Sans, DejaVu Sans, sans-serif"'
    open(os.path.join(uscita, "pianta.svg"), "w").write(f'<svg {testa} viewBox="0 0 {larg:.0f} {alt:.0f}">' + "".join(o) + "</svg>")

    # sezione: la salita principale distesa, dalla spiaggia alla locanda
    tratti = ["Dalla spiaggia alla porta", "Dalla porta alle case", "Dalle case alla veleria", "Dalla veleria alla locanda"]
    pts, base = [], 0.0
    for t in tratti:
        pr = dati[t]["profilo"]
        pts += [(base + d, z) for d, z in pr]
        base += dati[t]["lunghezza"]
    k, mx, my = 22, 90, 40
    W, H = base * k + mx + 60, 26 * k + my + 60

    def q(d, z):
        return mx + d * k, H - 60 - z * k

    s = [f'<rect width="{W:.0f}" height="{H:.0f}" fill="#f1eee8"/>']
    for z, nome in ((0, "Spiaggia"), (3.5, "Banchina"), (6.7, "Deposito del sale"), (10.5, "Case"), (17, "Veleria"), (23, "Locanda")):
        _, yy = q(0, z)
        s.append(f'<path d="M{mx} {yy:.1f}H{W-20:.0f}" stroke="#b9b3a8" stroke-width="1.5" stroke-dasharray="6 7"/>')
        s.append(f'<text x="{mx-12}" y="{yy+7:.1f}" font-size="21" text-anchor="end">{str(z).replace(".", ",")}</text><text x="{mx+10}" y="{yy+(24 if z == 0 else -8):.1f}" font-size="21" font-weight="700" fill="#57534c">{nome}</text>')
    linea = " ".join(f"{a:.1f},{b:.1f}" for a, b in (q(*p) for p in pts))
    fine = q(pts[-1][0], 0)
    s.append(f'<polygon points="{linea} {fine[0]:.1f},{fine[1]:.1f} {mx},{fine[1]:.1f}" fill="#8f8d88" fill-opacity=".55"/><polyline points="{linea}" fill="none" stroke="#a3341f" stroke-width="6" stroke-linejoin="round"/>')
    s.append(f'<text x="{W/2:.0f}" y="{H-16:.0f}" font-size="21" text-anchor="middle">{base:.0f} m di cammino, 23 m di dislivello</text>')
    open(os.path.join(uscita, "sezione.svg"), "w").write(f'<svg {testa} viewBox="0 0 {W:.0f} {H:.0f}">' + "".join(s) + "</svg>")
    print("salita principale:", round(base, 1), "m")


if __name__ == "__main__":
    main(*sys.argv[1:3])
