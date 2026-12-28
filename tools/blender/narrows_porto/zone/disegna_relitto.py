"""Pianta dei livelli e sezioni del relitto in scala, tagliate dal grigio di relitto.py.

    python3 tools/blender/narrows_porto/zone/disegna_relitto.py USCITA.png

Le linee nere sono i solidi veri del livello: se cambia il grigio, basta rilanciare. Serve matplotlib.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon
from scipy.spatial import ConvexHull, QhullError

import relitto as R
import zone as Z

S = R.SCALA
ALTA, BASSA, CORTA, SALITA = "#c2410c", "#1d6fa5", "#2f7d32", "#7c3aed"
TINTE = {"legno": "#b98d5f", "roccia": "#a9adb0", "muro": "#d8d4cc", "sabbia": "#e2b93b"}


def locale(centro, gradi):
    c, s = np.cos(np.radians(gradi)), np.sin(np.radians(gradi))

    def f(v):
        x, y = v[:, 0] - centro[0], v[:, 1] - centro[1]
        return np.c_[x * c + y * s, -x * s + y * c, v[:, 2]]
    return f


POPPA, PRUA = locale(R.POPPA, R.GRADI_POPPA), locale(R.PRUA, R.GRADI_PRUA)


def taglio(v, asse, quota):
    d = v[:, asse] - quota
    sotto, sopra = v[d < 0], v[d >= 0]
    if not len(sotto) or not len(sopra):
        return None
    a, b = d[d < 0], d[d >= 0]
    t = (a[:, None] / (a[:, None] - b[None]))[..., None]
    punti = np.delete((sotto[:, None] + (sopra[None] - sotto[:, None]) * t).reshape(-1, 3), asse, 1)
    try:
        return punti[ConvexHull(punti).vertices]
    except QhullError:
        return None


def solidi():
    Z.relitto()
    for p in Z.pezzi:
        if "vertici" in p and p.get("materiale"):
            v = np.array(p["vertici"]).reshape(-1, 3)
            yield p["nome"], p["materiale"], np.c_[v[:, 0], -v[:, 2], v[:, 1]]


def disegna(ax, pezzi, in_nave, asse, quota, spec=1, dx=0.0, limiti=None, escludi=()):
    for nome, m, v in pezzi:
        if nome in escludi:
            continue
        s = taglio(in_nave(v), asse, quota)
        if s is None or (limiti and (s[:, 0].max() < limiti[0] or s[:, 0].min() > limiti[1])):
            continue
        ax.add_patch(Polygon(s * (1, spec) + (dx, 0), fc=TINTE[m], ec="#3b2a1a" if m == "legno" else "#55595c", lw=0.7))


def wren(ax, x, z, alta=1.75):
    ax.add_patch(Ellipse((x, z + alta * 0.42), 0.46, alta * 0.84, fc="#111827", ec="none", zorder=6))
    ax.add_patch(Circle((x, z + alta * 0.9), alta * 0.09, fc="#111827", ec="none", zorder=6))


def nota(ax, testo, dove, da=None, colore="#111827", **k):
    ax.annotate(testo, xy=dove if da is None else da, xytext=dove, fontsize=9, color=colore, ha="center", va="center", zorder=9,
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.2), arrowprops=dict(arrowstyle="-", color=colore, lw=0.8) if da is not None else None, **k)


def strada(ax, punti, colore, **k):
    a = np.array(punti, float)
    ax.plot(a[:, 0], a[:, 1], color=colore, lw=2.4, zorder=7, solid_capstyle="round", **k)
    ax.annotate("", xy=a[-1], xytext=a[-2], arrowprops=dict(arrowstyle="-|>", color=colore, lw=2.4), zorder=7)


def quota_o(ax, x0, x1, y, testo):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color="#111827", lw=0.9), zorder=8)
    ax.text((x0 + x1) / 2, y + 0.12, testo, ha="center", va="bottom", fontsize=8.5, zorder=8)


def quota_v(ax, x, z0, z1, testo):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color="#111827", lw=0.9), zorder=8)
    ax.text(x + 0.12, (z0 + z1) / 2, testo, ha="left", va="center", fontsize=8.5, zorder=8)


def numero(ax, x, y, n):
    ax.add_patch(Circle((x, y), 0.42, fc="#111827", ec="white", lw=1.2, zorder=10))
    ax.text(x, y, str(n), color="white", ha="center", va="center", fontsize=9, weight="bold", zorder=11)


def main():
    pezzi = [x for x in solidi() if "discesa" not in x[0].lower() and x[0] not in ("Secca", "contrafforte")]
    fig = plt.figure(figsize=(17, 25), facecolor="white")
    g = fig.add_gridspec(4, 2, height_ratios=[1.32, 1.22, 0.85, 0.72], hspace=0.1, wspace=0.08, left=0.03, right=0.985, top=0.94, bottom=0.055)
    fig.suptitle("Il relitto della secca: livelli e sezioni in scala (nave di %.0f m in due pezzi, quadretto = 1 m)" % R.LUNGA, fontsize=17, weight="bold", y=0.985)

    def nave(u, w):
        return np.array(R.p(u, w)[:2])

    def in_poppa(xy):
        return POPPA(np.array([[*xy, 0.0]]))[0][:2]

    def b(u, w):
        return in_poppa(R.q(u, w)[:2])

    def pianta(posto, titolo, z):
        ax = fig.add_subplot(posto)
        disegna(ax, pezzi, lambda v: POPPA(v) * (1, 1, 1), 2, z)
        ax.set_title(titolo, loc="left", fontsize=12.5, weight="bold")
        ax.set_xlim(-11.8, 26.2), ax.set_ylim(-9.5, 9.5 if z < 3 else 8.8)
        return ax

    c = [in_poppa(x[:2]) for x in R._massi_alti(Z)]
    basso = pianta(g[0, :], "1. Livello basso (taglio a 1,1 m sopra gli scogli): stiva e campo fra i due pezzi", 1.6)
    p = [(x * S, y * S) for x, y in ((-10.6, 0.95), (-6, 0.95), (-3.4, 0.9), (0.4, 1.3), (6.8, 0), (9, 0.85))]
    strada(basso, p + [(12.0 * S, 2.3)], BASSA)
    strada(basso, [(11.6 * S, 2.35 * S), (6.6 * S, 2.3 * S)], SALITA)
    strada(basso, [(5.2, -8.4), (3.6 * S, -5.6 * S), (2.0 * S, -4.75 * S), (2 * S, -3.0 * S)], SALITA)
    nota(basso, "porta segata nel fasciame\n1,3 x 2,1 m", (-9.0, 4.6), (-6.9 * S, 1.2 * S))
    nota(basso, "nasse dei pescatori", (-2.6, 5.4), (-1.6 * S, 2 * S))
    nota(basso, "macine da mulino:\nil carico che ha spezzato la nave", (-1.5, -7.2), (3.2 * S, -1.6 * S))
    nota(basso, "boccaporto, 3,6 m sopra", (-6.2, -5.6), (-4.9 * S, -1.2 * S), CORTA)
    nota(basso, "scogli da scalare\nfino al varco nella murata", (7.8, -7.6), (3.6 * S, -5.6 * S), SALITA)
    nota(basso, "ponte crollato: rampa", (8.4, 5.9), (9.0 * S, 2.6 * S), SALITA)
    nota(basso, "campo dello scontro: 9 x 12 m", (12.6, 7.9))
    basso.add_patch(Ellipse((12.4, 0.8), 6.5, 11.5, fc="none", ec="#b91c1c", lw=1.8, ls=(0, (6, 4)), zorder=5))
    for n, x in ((1, (-10.4, 2.1)), (2, (7.9 * S, -0.4)), (3, (5.0, -8.6))):
        numero(basso, *x, n)
    alto = pianta(g[1, :], "2. Livello alto (taglio a 5,2 m, poco sopra il ponte; prua disegnata a 2,9 m): ponte, cabina, strada dei salti", 5.2)
    disegna(alto, [x for x in pezzi if x[0] in ("fasciame", "argano", "ritto dell'argano", "dritto di prua", "asse di salita") or "prua" in x[0]], lambda v: np.where(POPPA(v)[:, :1] > 14, POPPA(v), 1e3), 2, 2.35)
    for x, y in c:
        alto.add_patch(Circle((x, y), 0.95, fc=TINTE["roccia"], ec="#55595c", lw=0.7))
    for bordo in (-1, 1):
        u = np.linspace(-2.4, 6.5, 30)
        alto.plot(u * S, [bordo * R.largo(x, 4.2) * S for x in u], color="#3b2a1a", lw=1.4)
    alto.plot([6.5 * S] * 2, [-R.largo(6.5, 4.2) * S, R.largo(6.5, 4.2) * S], color="#3b2a1a", lw=1.4, ls=":")
    x0, x1, y0, y1 = (k * S for k in R.BOCCAPORTO)
    alto.add_patch(Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fc="#cfe8cf", ec=CORTA, lw=2, hatch="|||"))
    alto.add_patch(Polygon([(-2.1 * S, -2.1 * S), (-1.4 * S, -2.1 * S), (-1.4 * S, 1.3 * S), (-2.1 * S, 1.3 * S)], fc="#8a5a2b", ec="#b91c1c", lw=2))
    strada(alto, [(3 * S, -1.6 * S), (6.3 * S, -2 * S), *c, b(-4, -1.6), b(0.4, 0)], ALTA)
    strada(alto, [(1.6 * S, -1.6 * S), (-1.0 * S, 0), (-3.4 * S, 0), (-4.7 * S, 0.3)], CORTA)
    alto.plot(*zip(b(1.6, 0.2), (2.15 * S, 1.43 * S), (-1.75 * S, -0.4 * S)), color="#111827", lw=1.0, ls="--", zorder=6)
    nota(alto, "l'argano di prua tira la fune\nche passa in alto sull'albero", (10.6, 7.4), b(-0.6, 1.4))
    nota(alto, "cima dell'albero caduta:\nchiude la cabina finché\nl'argano non la solleva", (1.2, 6.6), (-1.75 * S, 1.0 * S), "#b91c1c")
    nota(alto, "cassa e finestra", (-9.2, 4.6), (-6 * S, 1.3 * S))
    nota(alto, "grata: si apre\nsolo da qui dentro", (-8.6, -5.6), (-4.9 * S, -1.5 * S), CORTA)
    nota(alto, "tre salti di 1,9 m", (11.6, -6.9), tuple(c[0]), ALTA)
    nota(alto, "varco nella murata", (3.2, -6.4), (2 * S, -3.6 * S), SALITA)
    nota(alto, "scala al tetto\ndel cassero", (-4.6, 7.0), (-2.3 * S, 2.0 * S), SALITA)
    for n, x in ((4, b(0.3, -1.6)), (5, (-3.4 * S, 1.6 * S)), (6, (-3.6 * S, -1.2 * S))):
        numero(alto, *x, n)

    lungo = fig.add_subplot(g[2, :])
    escludi = ("scoglio di salita", "fune dell'argano", "puntello", "scoglio", "albero spezzato")
    disegna(lungo, pezzi, lambda v: np.where(POPPA(v)[:, :1] < 11.5, POPPA(v), 1e3), 1, 0.6 * S, escludi=escludi)
    # la prua e' girata di 25 gradi: tagliata sul suo asse e accostata alla distanza vera
    salto = 6.5 * S + 9.6 + 4.5 * S
    disegna(lungo, [x for x in pezzi if x[0] in ("fasciame", "argano", "ritto dell'argano", "dritto di prua", "testa intagliata") or "prua" in x[0]], lambda v: np.where(PRUA(v)[:, :1] > -5.2 * S, PRUA(v), 1e3), 1, 0.05, dx=salto)
    a0, a1 = POPPA(np.array([R.p(0.6, 0, 0.2), R.p(3.2, 2.4, 15.5)]))[:, [0, 2]]
    lungo.plot(*zip(a0, a1), color="#8a5a2b", lw=9, solid_capstyle="butt", zorder=2)
    for i, h in enumerate((3.0, 2.3)):
        x = 6.5 * S + 1.9 + 0.95 + i * 2.85
        lungo.add_patch(Polygon([(x - 1.28, 0.2), (x + 1.28, 0.2), (x + 0.95, h), (x - 0.95, h)], fc=TINTE["roccia"], ec="#55595c", lw=0.7))
    lungo.fill_between([-12, 32], [0.5, 0.5], [-0.8, -0.8], color=TINTE["roccia"], zorder=0)
    fune = [(salto + 1.6 * S, 3.4), (2.15 * S, 9.4), (-1.75 * S, 6.7)]
    lungo.plot(*zip(*fune), color="#111827", lw=1.0, ls="--")
    strada(lungo, [(-10.4, 0.62), (-7.0, 0.85), (6.9, 0.85), (7.8, 0.62)], BASSA)
    strada(lungo, [(11.0, 0.65), (6.7, 3.85), (1.8, 4.3)], SALITA)
    strada(lungo, [(3.2, 4.15), (6.3, 3.8), (7.8, 4.3), (9.3, 3.1), (10.9, 3.6), (12.2, 2.4), (14.4, 3.0), (16.6, 1.6), (salto + 0.4, 2.2)], ALTA)
    strada(lungo, [(0.0, 4.4), (-4.2, 4.85), (-4.75, 4.6), (-4.75, 0.9)], CORTA)
    for x, z in ((-8.2, 0.6), (-3.4, STIVA := R.STIVA), (-3.7, R.ponte(-3.7, 0)), (2.7, R.ponte(2.7, 0)), (salto - 1.0, R.ponte_di_prua(-1))):
        wren(lungo, x, z)
    quota_v(lungo, -1.6, STIVA, 4.1, "3,3 m")
    quota_v(lungo, -5.9, 5.0, 7.45, "2,5 m")
    quota_o(lungo, -7.2, 6.5, -0.55, "poppa 13,7 m"), quota_o(lungo, 6.5, 6.5 + 9.6, -0.55, "9,6 m"), quota_o(lungo, 16.1, salto + 6.9, -0.55, "prua 11,4 m")
    nota(lungo, "albero, fino a 15,5 m", (5.4, 9.6))
    nota(lungo, "tetto del cassero: vedetta", (-4.6, 9.4), (-4.6, 7.8))
    lungo.set_title("3. Sezione lunga (la prua, girata di 25 gradi, è raddrizzata)", loc="left", fontsize=12.5, weight="bold")
    lungo.set_xlim(-12, 28.8), lungo.set_ylim(-0.8, 10.4)

    for posto, u, titolo in ((g[3, 0], -3.7, "4. Sezione traversa a poppa: stiva sotto, cabina sopra"), (g[3, 1], 3.35, "5. Sezione traversa a mezza nave: stiva e ponte")):
        ax = fig.add_subplot(posto)
        disegna(ax, pezzi, POPPA, 0, u * S, escludi=("scoglio",))
        ax.fill_between([-9, 9], [0.5, 0.5], [-0.8, -0.8], color=TINTE["roccia"], zorder=0)
        wren(ax, 0.6, R.STIVA), wren(ax, 0.2 if u < 0 else 1.0, R.ponte(u, 0.2))
        largo_stiva, largo_ponte = R.largo(u, 1.0) * S - 0.35, R.largo(u, 5.0) * S - 0.1
        quota_o(ax, -largo_stiva, largo_stiva, 2.75, ("%.1f m a terra" % (2 * largo_stiva)).replace(".", ","))
        quota_o(ax, -largo_ponte, largo_ponte, R.ponte(u, 0) + 2.05, ("%.1f m" % (2 * largo_ponte)).replace(".", ","))
        ax.set_title(titolo, loc="left", fontsize=12.5, weight="bold")
        ax.set_xlim(-9, 9), ax.set_ylim(-0.8, 9.2)
    for ax in fig.axes:
        ax.set_aspect("equal")
        ax.set_xticks(range(int(ax.get_xlim()[0]), int(ax.get_xlim()[1]) + 1)), ax.set_yticks(range(int(ax.get_ylim()[0]), int(ax.get_ylim()[1]) + 1))
        ax.grid(color="#e5e7eb", lw=0.6), ax.set_axisbelow(True), ax.tick_params(length=0, labelsize=0, labelcolor="none")
        for lato in ax.spines.values():
            lato.set_color("#d1d5db")
    voci = ((BASSA, "strada bassa, attraverso la stiva"), (SALITA, "modi per salire"), (ALTA, "strada alta, a salti"), (CORTA, "cabina e scorciatoia"))
    fig.legend([plt.Line2D([], [], color=k, lw=3) for k, _ in voci], [t for _, t in voci], loc="upper center", ncol=4, fontsize=12, frameon=False, bbox_to_anchor=(0.5, 0.973))
    fig.text(0.03, 0.012, "1 porta segata: si entra in stiva e dalla grata si intravede la cabina.   2 uscita dalla spaccatura, verso il campo dello scontro.   3 salita dagli scogli, per chi li nota.\n"
             "4 argano di prua: solleva la cima caduta e libera la cabina.   5 cabina, con la ricompensa.   6 la grata aperta da dentro cala una scala: da qui in poi stiva e ponte sono collegati.   Figura nera: Wren, 1,75 m.", fontsize=11.5, linespacing=1.6)
    fig.savefig(sys.argv[1], dpi=110)


if __name__ == "__main__":
    main()
