#!/usr/bin/env python3
"""Il registro unico delle prove fatte sul PC (regola di Valerio, 29/12/2026).

    python3 tools/misure/registro.py aggiungi <costi.json o cammino.json ...> --id 2026-12-30-porto \\
        --titolo "Porto, voce per voce" --commit abc1234 [--prove] [--note "..."]
    python3 tools/misure/registro.py genera

`aggiungi` riassume i file di un giro in docs/misure/giri/<id>.json; `genera` rifà
docs/misure/REGISTRO.md da tutti i giri: stato di oggi, classifica di ciò che pesa e confronto con
i giri precedenti, in QHD e Full HD. Con --prove le voci sono cambi provati (guadagno), non
elementi tolti (costo), e non entrano nella classifica. giro_misure.py prepara il riassunto da sé.
"""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
CARTELLA = RADICE / "docs" / "misure"
INTERO = "tutto acceso"
RISOLUZIONI = {"2560 × 1440": "QHD", "1920 × 1080": "FHD"}
LUCI = {"narrows_noon": "giorno", "narrows_dusk": "tramonto"}
PUNTI = {
    "x-12.0_y23.0_z-52.0_verso90": "A rupe",
    "x3.9_y23.0_z-52.1_verso93": "B rupe",
    "x25.5_y5.0_z-12.9_verso180": "C porta",
    "x19.0_y3.5_z-4.2_verso90": "D banchina",
}
# Voci che non tolgono un elemento del gioco: rifanno il lavoro o cambiano la risoluzione.
A_PARTE = ("tre quarti dei pixel", "FSR 2 qualità (67%)", "tutta la riva", "fondale fuori dalle ombre", "posti in più per le ombre")


def media(valori):
    return sum(valori) / len(valori)


def riassumi(dati):
    """Da uno o più costi.json o cammino.json le righe del registro."""
    viste, voci, cammino = [], [], []
    gradi, mhz = [], []
    for uno in dati:
        ris = RISOLUZIONI.get(uno.get("misura"), uno.get("misura"))
        for riga in uno.get("percorsi", []):
            cammino.append(
                {"ris": ris, "luce": LUCI.get(riga["luce"], riga["luce"])}
                | {k: riga[k] for k in ("percorso", "passaggio", "medio_ms", "p95_ms", "p99_ms", "massimo_ms", "scatti", "oltre_16_7", "oltre_33_3", "memoria_mb")}
            )
            gradi.append(riga.get("gradi", 0))
            mhz.append(riga.get("mhz", 0))
        gruppi = defaultdict(lambda: defaultdict(list))
        for riga in uno.get("righe", []):
            gruppi[riga["luce"], riga["punto"]][riga["voce"]].append(riga)
            gradi.append(riga.get("gradi", 0))
            mhz.append(riga.get("mhz", 0))
        for (luce, punto), per_voce in gruppi.items():
            if INTERO not in per_voce:
                continue
            dove = {"vista": PUNTI.get(punto, punto), "luce": LUCI.get(luce, luce), "ris": ris}
            intero = media([r["gpu_ms"] for r in per_voce[INTERO]])
            memoria = max(r["memoria_mb"] for r in per_voce[INTERO])
            viste.append(dove | {"ms": round(intero, 2), "memoria_mb": round(memoria)})
            for voce, righe in per_voce.items():
                if voce != INTERO:
                    risparmio = intero - media([r["gpu_ms"] for r in righe])
                    voci.append(dove | {"voce": voce, "risparmio_ms": round(risparmio, 2)})
    temperature = {}
    if any(gradi):
        temperature = {"gradi_max": max(gradi), "mhz_min": min(m for m in mhz if m > 0)}
    return {"viste": viste, "voci": voci, "cammino": cammino} | temperature


def leggi(cartella=CARTELLA):
    giri = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((cartella / "giri").glob("*.json"))]
    return sorted(giri, key=lambda g: g["id"])


def numero(valore, segno=False):
    return f"{valore:{'+' if segno else ''}.2f}".replace(".", ",")


def tabella(testa, righe):
    return ["| " + " | ".join(testa) + " |", "|" + "---|" * len(testa)] + ["| " + " | ".join(r) + " |" for r in righe]


def stato_di_oggi(giri):
    """L'ultimo valore di ogni vista, luce e risoluzione."""
    ultimo = {}
    for giro in giri:
        for v in giro.get("viste", []):
            ultimo[v["vista"], v["luce"], v["ris"]] = (v, giro["id"])
    righe = []
    for vista, luce in sorted({(k[0], k[1]) for k in ultimo}):
        riga = [vista, luce]
        for ris in ("QHD", "FHD"):
            if (vista, luce, ris) in ultimo:
                v, _ = ultimo[vista, luce, ris]
                riga += [numero(v["ms"]), str(round(1000 / v["ms"]))]
            else:
                riga += ["–", "–"]
        memoria = [ultimo[k][0].get("memoria_mb") for k in ((vista, luce, "QHD"), (vista, luce, "FHD")) if k in ultimo]
        riga.append(str(memoria[0]) if memoria and memoria[0] else "–")
        riga.append(max(ultimo[k][1] for k in ultimo if k[:2] == (vista, luce)))
        righe.append(riga)
    return tabella(["Vista", "Luce", "QHD ms", "QHD fps", "FHD ms", "FHD fps", "Memoria MB", "Giro"], righe)


def classifica(giri, ris):
    """Per ogni elemento, la misura più recente di quanto costa: media sulle viste e punto peggiore."""
    ultima = {}
    for giro in giri:
        if giro.get("prove"):
            continue
        per_voce = defaultdict(list)
        for v in giro.get("voci", []):
            if v["ris"] == ris and v["voce"] not in A_PARTE:
                per_voce[v["voce"]].append(v)
        for voce, valori in per_voce.items():
            ultima[voce] = (valori, giro["id"])
    righe = []
    for voce, (valori, giro) in ultima.items():
        peggio = max(valori, key=lambda v: v["risparmio_ms"])
        righe.append((media([v["risparmio_ms"] for v in valori]), voce, peggio, giro))
    righe.sort(key=lambda r: r[0], reverse=True)
    return tabella(
        ["#", "Elemento", "Media ms", "Massimo ms", "Dove", "Giro"],
        [[str(i), voce, numero(m), numero(p["risparmio_ms"]), f"{p['vista']}, {p['luce']}", giro] for i, (m, voce, p, giro) in enumerate(righe, 1)],
    )


def confronto(giri, ris):
    """Ogni vista in fila nei giri, con lo scarto dal giro precedente che l'ha misurata."""
    con = [g for g in giri if any(v["ris"] == ris for v in g.get("viste", []))]
    valori = {(v["vista"], v["luce"], g["id"]): v["ms"] for g in con for v in g["viste"] if v["ris"] == ris}
    righe = []
    for vista, luce in sorted({k[:2] for k in valori}):
        riga, prima = [f"{vista}, {luce}"], None
        for g in con:
            ora = valori.get((vista, luce, g["id"]))
            if ora is None:
                riga.append("–")
                continue
            riga.append(numero(ora) if prima is None else f"{numero(ora)} ({numero(ora - prima, segno=True)})")
            prima = ora
        righe.append(riga)
    return tabella(["Vista (ms)"] + [g["id"] for g in con], righe)


SENSORI = (
    ("gpu_gradi", "GPU °C"), ("cpu_gradi", "CPU °C"), ("gpu_uso", "GPU %"), ("cpu_uso", "CPU %"), ("gpu_watt", "GPU W"),
    ("gpu_mhz", "GPU MHz"), ("cpu_mhz", "CPU MHz"), ("gpu_memoria_mb", "Memoria video MB"), ("ram_mb", "RAM MB"),
)


def coppia(valore):
    return f"{valore['media']:.0f} / {valore['max']:.0f}" if valore else "–"


def pagina(giri):
    righe = [
        "# Registro delle misure sul PC",
        "",
        "Generato da `python3 tools/misure/registro.py genera`: non si scrive a mano. Regola in [REGOLE.md](../REGOLE.md).",
        "",
        "PC di riferimento: GTX 1660 Super, Godot 4.7.2 Forward+. Traguardo: 16,7 ms (60 fps) in QHD nei punti peggiori (D-086).",
        "I ms sono di scheda video; gli fps sono 1000 diviso quei ms, non fotogrammi contati.",
        "Due giri si confrontano vista per vista: stessa scena, stesso punto, stessa luce. Cambiano anche il commit, la temperatura e la polvere nel PC: leggi la colonna dei limiti.",
        "Le misure di prima del 29/12 (altre terre, spesso in Full HD e in altre viste) restano nelle [schede delle tecniche](../TECNICHE.md) e non sono confrontabili con queste.",
        "",
        "## Giri",
        "",
    ]
    righe += tabella(
        ["Giro", "Che cosa", "Commit", "Temperatura massima", "Limiti di confronto"],
        [[g["id"], g["titolo"], g.get("commit", "–"), f"{g['gradi_max']:.0f} °C" if g.get("gradi_max") else "non annotata", g.get("note", "–")] for g in giri],
    )
    con_sensori = [g for g in giri if g.get("sensori")]
    if con_sensori:
        righe += ["", "## Temperature, uso e consumo", "", "Media / massimo mentre la scheda video lavora (uso oltre il 50%). «–»: non registrato.", ""]
        righe += tabella(["Giro", *(nome for _, nome in SENSORI)], [[g["id"], *(coppia(g["sensori"].get(c)) for c, _ in SENSORI)] for g in con_sensori])
    righe += ["", "## Dove siamo", ""] + stato_di_oggi(giri)
    for ris in ("QHD", "FHD"):
        con_voci = any(v["ris"] == ris for g in giri if not g.get("prove") for v in g.get("voci", []))
        if con_voci:
            righe += ["", f"## Che cosa pesa di più, {ris}", "", "Togliendo un elemento alla volta; vale la misura più recente di ciascuno. Le voci si sovrappongono: non si sommano.", ""] + classifica(giri, ris)
    for ris in ("QHD", "FHD"):
        righe += ["", f"## Confronto fra i giri, {ris}", "", "Fra parentesi lo scarto dal giro precedente: negativo è meglio.", ""] + confronto(giri, ris)
    prove = [(g, v) for g in giri if g.get("prove") for v in g.get("voci", [])]
    if prove:
        per = defaultdict(list)
        for g, v in prove:
            per[g["id"], v["ris"], v["voce"]].append(v["risparmio_ms"])
        righe += ["", "## Cambi provati", "", "Positivo: il cambio fa risparmiare. «Come prima» rimette il lavoro vecchio: negativo è ciò che il gioco risparmia oggi.", ""]
        righe += tabella(["Giro", "Ris.", "Cambio", "Media ms", "Min", "Max"], [[i, ris, voce, numero(media(x)), numero(min(x)), numero(max(x))] for (i, ris, voce), x in per.items()])
    for g in giri:
        if g.get("riassunto"):
            righe += ["", f"## {g['titolo']} ({g['id']})", ""] + g["riassunto"]
    cammino = [(g, c) for g in giri for c in g.get("cammino", [])]
    righe += ["", "## Regolarità camminando", ""]
    if cammino:
        righe += tabella(
            ["Giro", "Ris.", "Luce", "Percorso", "Passaggio", "Medio", "p95", "p99", "Massimo", "Scatti"],
            [[g["id"], c["ris"], c["luce"], c["percorso"], c["passaggio"], *(numero(c[k]) for k in ("medio_ms", "p95_ms", "p99_ms", "massimo_ms")), str(c["scatti"])] for g, c in cammino],
        )
    else:
        righe.append("Nessun giro ancora. La prova è `tools/godot/harbour_walk.tscn`.")
    return "\n".join(righe) + "\n"


def salva(voce, cartella=CARTELLA):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[a-z0-9-]*", voce["id"]):
        raise ValueError(f"id non valido (data e nome, minuscole): {voce['id']}")
    (cartella / "giri").mkdir(parents=True, exist_ok=True)
    testo = json.dumps(voce, ensure_ascii=False, indent=1)
    (cartella / "giri" / f"{voce['id']}.json").write_text(testo + "\n", encoding="utf-8")


def main():
    parole = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    comandi = parole.add_subparsers(dest="comando", required=True)
    nuovo = comandi.add_parser("aggiungi")
    nuovo.add_argument("file", nargs="+", type=Path)
    nuovo.add_argument("--id", required=True)
    nuovo.add_argument("--titolo", required=True)
    nuovo.add_argument("--commit", default="–")
    nuovo.add_argument("--note", default="–")
    nuovo.add_argument("--prove", action="store_true")
    comandi.add_parser("genera")
    args = parole.parse_args()
    if args.comando == "aggiungi":
        dati = [json.loads(f.read_text(encoding="utf-8")) for f in args.file]
        testa = {"id": args.id, "titolo": args.titolo, "commit": args.commit, "note": args.note, "prove": args.prove}
        salva(testa | riassumi(dati))
    (CARTELLA / "REGISTRO.md").write_text(pagina(leggi()), encoding="utf-8")


if __name__ == "__main__":
    main()
