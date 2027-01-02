#!/usr/bin/env python3
"""Avvisa quando due lavori si scontrano, prima di iniziare o di unire.

Legge e basta: interroga GitHub con `gh api` e git in sola lettura, non fa
fetch, non scarica file LFS, non scrive niente.

    radar.py conflitti                 richieste aperte che toccano gli stessi file
    radar.py conflitti FILE...         chi sta già toccando questi file
    radar.py conflitti --mio           lo stesso per i file cambiati nel tuo ramo
    radar.py numeri                    numeri di decisione ripetuti
    radar.py rami                      documenti diversi tra main e il ramo di gioco

Uscita: 0 tutto libero, 1 c'è qualcuno sui tuoi file (solo con FILE o --mio),
2 controllo non riuscito (non vuol dire «nessun problema»).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path

REPO = "Vale-P-95/GameStudio"
RAMO_GIOCO = "claude/project-thread-so3ybj"
ELENCO = Path("/mnt/project-files/blocchi/elenco.md")
DURATA_BLOCCO = timedelta(hours=24)
# Gli errori non hanno più numeri da contendersi: sono un file ciascuno in docs/errori/.
REGISTRI = {"docs/DECISIONS.md": "D"}
DOCUMENTI_COMUNI = [
    "CLAUDE.md",
    "docs/REGOLE.md",
    "docs/PROGETTO.md",
    "docs/COORDINATION.md",
    "docs/DECISIONS.md",
    "docs/ERRORI.md",
]
# Dal più grave: i primi due non si possono fondere a mano.
CATEGORIE = ["modelli e luci", "scena del porto", "scene e risorse", "codice", "altro", "documenti"]


class ErroreRadar(Exception):
    pass


@dataclass
class Richiesta:
    numero: int
    titolo: str
    ramo: str
    base: str
    sha: str
    aggiornata: datetime
    file: dict[str, str] = field(default_factory=dict)  # percorso -> patch
    commit: set[str] = field(default_factory=set)


@dataclass
class Blocco:
    file: str
    chi: str
    ramo: str
    motivo: str
    dal: datetime
    scade: datetime

    def copre(self, percorso: str) -> bool:
        return percorso == self.file or fnmatch.fnmatchcase(percorso, self.file)

    def di(self, richiesta: Richiesta) -> bool:
        return self.ramo in (richiesta.ramo, f"#{richiesta.numero}")


# --- lettura da GitHub e git -------------------------------------------------


def esegui(comando: list[str]) -> str:
    try:
        esito = subprocess.run(comando, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as errore:
        raise ErroreRadar(f"{comando[0]}: {errore}") from errore
    if esito.returncode != 0:
        raise ErroreRadar(f"{' '.join(comando[:3])}: {esito.stderr.strip()[:300]}")
    return esito.stdout


def api(percorso: str, grezzo: bool = False):
    comando = ["gh", "api", f"repos/{REPO}/{percorso}"]
    if grezzo:
        comando += ["-H", "Accept: application/vnd.github.raw+json"]
    testo = esegui(comando)
    return testo if grezzo else json.loads(testo)


def pagine(percorso: str) -> list:
    """Tutte le pagine, una alla volta: `--paginate` può fermarsi in silenzio."""
    unite: list = []
    separatore = "&" if "?" in percorso else "?"
    for pagina in range(1, 31):
        parte = api(f"{percorso}{separatore}per_page=100&page={pagina}")
        unite += parte
        if len(parte) < 100:
            break
    return unite


def leggi_data(testo: str) -> datetime:
    data = datetime.fromisoformat(testo.strip().replace("Z", "+00:00"))
    return data if data.tzinfo else data.replace(tzinfo=timezone.utc)


def richieste_aperte() -> list[Richiesta]:
    return [
        Richiesta(
            p["number"],
            p["title"],
            p["head"]["ref"],
            p["base"]["ref"],
            p["head"]["sha"],
            leggi_data(p["updated_at"]),
        )
        for p in pagine("pulls?state=open")
    ]


def completa(richiesta: Richiesta) -> None:
    for f in pagine(f"pulls/{richiesta.numero}/files"):
        richiesta.file[f["filename"]] = f.get("patch", "")
        if f.get("previous_filename"):
            richiesta.file.setdefault(f["previous_filename"], "")
    richiesta.commit = {c["sha"] for c in pagine(f"pulls/{richiesta.numero}/commits")}


def carica(richieste: list[Richiesta]) -> None:
    with ThreadPoolExecutor(max_workers=8) as gruppo:
        list(gruppo.map(completa, richieste))


def file_del_ramo() -> tuple[list[str], str]:
    git = ["git", "--no-optional-locks"]
    ramo = esegui(git + ["rev-parse", "--abbrev-ref", "HEAD"]).strip()
    base = esegui(git + ["merge-base", f"origin/{RAMO_GIOCO}", "HEAD"]).strip()
    cambiati = esegui(git + ["diff", "--name-only", "--no-renames", base]).splitlines()
    nuovi = esegui(git + ["ls-files", "--others", "--exclude-standard"]).splitlines()
    return sorted(set(cambiati + nuovi)), ramo


# --- analisi -----------------------------------------------------------------


def categoria(percorso: str) -> str:
    nome = percorso.lower()
    if nome.endswith((".glb", ".blend", ".exr", ".hdr", ".lmbake")):
        return "modelli e luci"
    if nome.endswith("narrows_zone.tscn"):
        return "scena del porto"
    if nome.endswith((".tscn", ".tres", ".scn", ".res")):
        return "scene e risorse"
    if nome.endswith((".gd", ".gdshader", ".gdshaderinc", ".py", ".sh", ".yml")):
        return "codice"
    if nome.endswith(".md") or nome.startswith("docs/"):
        return "documenti"
    return "altro"


def si_blocca(percorso: str) -> bool:
    return categoria(percorso) in CATEGORIE[:2]


def combacia(percorso: str, cercato: str) -> bool:
    """Il file cercato può essere un percorso, una cartella o un modello con `*`."""
    return (
        percorso.startswith(cercato.rstrip("/") + "/")
        or fnmatch.fnmatchcase(percorso, cercato)
        or percorso == cercato
    )


def contiene(a: Richiesta, b: Richiesta) -> bool:
    """Vero se `a` porta già dentro il lavoro di `b` (unione di gruppo o pila)."""
    return b.sha in a.commit or a.base == b.ramo


def scontri(richieste: list[Richiesta]) -> list[tuple[Richiesta, Richiesta, list[str]]]:
    trovati = []
    for a, b in combinations(sorted(richieste, key=lambda r: r.numero), 2):
        if contiene(a, b) or contiene(b, a):
            continue
        comuni = sorted(a.file.keys() & b.file.keys(), key=lambda f: (CATEGORIE.index(categoria(f)), f))
        if comuni:
            trovati.append((a, b, comuni))
    return sorted(trovati, key=lambda s: (CATEGORIE.index(categoria(s[2][0])), -len(s[2])))


def leggi_elenco(testo: str) -> tuple[list[Blocco], list[str]]:
    blocchi: list[Blocco] = []
    avvisi: list[str] = []
    for numero, riga in enumerate(testo.splitlines(), 1):
        if not riga.startswith("|"):
            continue
        celle = [c.strip().strip("`").strip() for c in riga.strip().strip("|").split("|")]
        if celle[0] == "File" or set(celle[0]) <= {"-", ":"} and celle[0]:
            continue
        if len(celle) != 6 or not all(celle[:5]):
            avvisi.append(f"riga {numero} dell'elenco incompleta, non conta: {riga.strip()}")
            continue
        try:
            dal = leggi_data(celle[4])
            scade = leggi_data(celle[5]) if celle[5] else dal + DURATA_BLOCCO
        except ValueError:
            avvisi.append(f"riga {numero} dell'elenco con data illeggibile, non conta: {riga.strip()}")
            continue
        blocchi.append(Blocco(celle[0], celle[1], celle[2], celle[3], dal, scade))
    return blocchi, avvisi


def attivi(blocchi: list[Blocco], adesso: datetime) -> list[Blocco]:
    return [b for b in blocchi if adesso < b.scade]


def fuori_posto(richieste: list[Richiesta], blocchi: list[Blocco]) -> list[str]:
    """Richieste che toccano un file segnato a nome di un altro."""
    avvisi = []
    for r in richieste:
        for percorso in sorted(r.file):
            sopra = [b for b in blocchi if b.copre(percorso)]
            if sopra and not any(b.di(r) for b in sopra):
                avvisi.append(f"#{r.numero} tocca {percorso}, segnato a «{sopra[0].chi}» ({sopra[0].ramo})")
    return avvisi


def senza_proprietario(richieste: list[Richiesta], blocchi: list[Blocco]) -> dict[int, list[str]]:
    trovati = {}
    for r in richieste:
        liberi = [f for f in sorted(r.file) if si_blocca(f) and not any(b.copre(f) for b in blocchi)]
        if liberi:
            trovati[r.numero] = liberi
    return trovati


def doppi_blocchi(blocchi: list[Blocco]) -> list[str]:
    avvisi = []
    for a, b in combinations(blocchi, 2):
        if a.ramo != b.ramo and (a.copre(b.file) or b.copre(a.file)):
            avvisi.append(f"{a.file} è segnato due volte: «{a.chi}» e «{b.chi}»")
    return avvisi


def righe_numerate(testo: str, lettera: str) -> list[tuple[str, str]]:
    schema = re.compile(rf"^\|\s*({lettera}-\d+)\s*\|(.*)$")
    trovate = (schema.match(riga) for riga in testo.splitlines())
    return [(m[1], m[2].strip()) for m in trovate if m]


def ripetuti(righe: list[tuple[str, str]]) -> dict[str, int]:
    conta: dict[str, int] = {}
    for numero, _ in righe:
        conta[numero] = conta.get(numero, 0) + 1
    return {n: c for n, c in conta.items() if c > 1}


def voce(testo: str, lettera: str) -> tuple[str, ...]:
    """Di che cosa parla una riga: resta uguale se cambia solo lo stato o il rimedio."""
    celle = testo.split("|")[: 3 if lettera == "E" else 2]
    return tuple(c.strip()[:40] for c in celle)


def numeri_nuovi(patch: str, lettera: str) -> dict[str, str]:
    """Numeri che la richiesta aggiunge (non quelli di una riga solo modificata)."""
    aggiunte = "\n".join(r[1:] for r in patch.splitlines() if r.startswith("+"))
    tolte = "\n".join(r[1:] for r in patch.splitlines() if r.startswith("-"))
    vecchi = {n for n, _ in righe_numerate(tolte, lettera)}
    return {n: t for n, t in righe_numerate(aggiunte, lettera) if n not in vecchi}


def numeri_contesi(
    richieste: list[Richiesta], percorso: str, lettera: str, nel_gioco: list[tuple[str, str]]
) -> list[str]:
    usati: dict[str, set[tuple[str, ...]]] = {}
    for numero, testo in nel_gioco:
        usati.setdefault(numero, set()).add(voce(testo, lettera))
    nuovi: dict[str, list[tuple[Richiesta, str]]] = {}
    avvisi = []
    for r in richieste:
        if percorso not in r.file:
            continue
        if not r.file[percorso]:
            avvisi.append(f"#{r.numero}: {percorso} cambiato troppo per leggerlo, controlla a mano")
        for numero, testo in numeri_nuovi(r.file[percorso], lettera).items():
            nuovi.setdefault(numero, []).append((r, testo))
    for numero, voci in sorted(nuovi.items()):
        for r, testo in voci:
            if numero in usati and voce(testo, lettera) not in usati[numero]:
                avvisi.append(f"{numero}: #{r.numero} lo usa, ma nel ramo di gioco c'è già")
        for (a, testo_a), (b, testo_b) in combinations(voci, 2):
            if voce(testo_a, lettera) != voce(testo_b, lettera) and not contiene(a, b) and not contiene(b, a):
                avvisi.append(f"{numero}: lo usano sia #{a.numero} sia #{b.numero}")
    return avvisi


# --- comandi -----------------------------------------------------------------


def elenco_corto(voci: list[str], quante: int = 4) -> str:
    resto = f" e altri {len(voci) - quante}" if len(voci) > quante else ""
    return ", ".join(voci[:quante]) + resto


def recenti(richieste: list[Richiesta], giorni: int, adesso: datetime) -> list[Richiesta]:
    return [r for r in richieste if adesso - r.aggiornata <= timedelta(days=giorni)]


def carica_elenco(percorso: Path, adesso: datetime) -> tuple[list[Blocco], list[str]]:
    if not percorso.is_file():
        return [], [f"elenco dei blocchi non trovato ({percorso}): blocchi NON controllati"]
    blocchi, avvisi = leggi_elenco(percorso.read_text(encoding="utf-8"))
    scaduti = len(blocchi) - len(attivi(blocchi, adesso))
    if scaduti:
        avvisi.append(f"{scaduti} righe dell'elenco sono scadute: si possono cancellare")
    return attivi(blocchi, adesso), avvisi


def chi_tocca(percorsi: list[str], mio: str, args, adesso: datetime) -> int:
    richieste = richieste_aperte()
    carica(richieste)
    blocchi, avvisi = carica_elenco(args.elenco, adesso)
    proprie = [r for r in richieste if r.ramo == mio]
    altre = [r for r in richieste if r not in proprie and not any(contiene(p, r) for p in proprie)]
    occupato = False
    for avviso in avvisi:
        print(f"ATTENZIONE: {avviso}")
    for percorso in percorsi:
        segnato = [
            b
            for b in blocchi
            if (b.copre(percorso) or combacia(b.file, percorso))
            and b.ramo != mio
            and not any(b.di(p) for p in proprie)
        ]
        toccati = {r.numero: [f for f in r.file if combacia(f, percorso)] for r in altre}
        aperte = [r for r in altre if toccati[r.numero]]
        for b in segnato:
            occupato = True
            print(f"BLOCCATO {percorso}: «{b.chi}» ({b.ramo}), {b.motivo}, fino al {b.scade:%d/%m %H:%M} UTC")
        # I registri li toccano quasi tutti: si contano, non fermano.
        if categoria(percorso) == "documenti":
            if aperte:
                print(f"nota     {percorso}: anche in {len(aperte)} richieste aperte")
            continue
        for r in sorted(aperte, key=lambda r: r.aggiornata, reverse=True):
            occupato = True
            ferma = "" if recenti([r], args.giorni, adesso) else f" (ferma dal {r.aggiornata:%d/%m})"
            # Per una cartella vale il file più delicato fra quelli toccati.
            grave = min((categoria(f) for f in toccati[r.numero]), key=CATEGORIE.index)
            print(f"OCCUPATO {percorso} [{grave}]: #{r.numero} {r.titolo}{ferma}")
    if not occupato:
        print(f"Libero: nessun altro sui {len(percorsi)} file controllati (registri esclusi).")
    return 1 if occupato else 0


def conflitti(args, adesso: datetime) -> int:
    if args.mio:
        percorsi, mio = file_del_ramo()
        if not percorsi:
            print(f"Il ramo {mio} non ha file cambiati rispetto al ramo di gioco.")
            return 0
        return chi_tocca(percorsi, mio, args, adesso)
    if args.file:
        return chi_tocca([f.removeprefix("res://").removeprefix("./") for f in args.file], "", args, adesso)

    tutte = richieste_aperte()
    scelte = tutte if args.tutte else recenti(tutte, args.giorni, adesso)
    carica(scelte)
    blocchi, avvisi = carica_elenco(args.elenco, adesso)
    trovati = scontri(scelte)
    ferme = len(tutte) - len(scelte)
    print(
        f"Richieste aperte: {len(tutte)}. Controllate: {len(scelte)}"
        + (f" (le altre {ferme} sono ferme da più di {args.giorni} giorni: --tutte)" if ferme else "")
    )

    gravi = [(a, b, c) for a, b, c in trovati if categoria(c[0]) != "documenti"]
    print(f"\n== Stessi file in due lavori ({len(gravi)} coppie) ==")
    for a, b, comuni in gravi:
        veri = [f for f in comuni if categoria(f) != "documenti"]
        print(f"#{a.numero} e #{b.numero} [{categoria(veri[0])}]: {elenco_corto(veri)}")
    if gravi:
        numeri = sorted({r.numero for a, b, _ in gravi for r in (a, b)})
        for r in scelte:
            if r.numero in numeri:
                print(f"   #{r.numero} {r.titolo}")

    conta: dict[str, int] = {}
    for r in scelte:
        for f in r.file:
            conta[f] = conta.get(f, 0) + 1
    contesi = sorted((f for f in conta if conta[f] > 1), key=lambda f: (-conta[f], f))
    if contesi:
        print("\n== File più contesi ==")
        for f in contesi[:8]:
            print(f"{conta[f]:3} richieste  {f}")

    print("\n== Elenco di chi usa modelli e scena ==")
    for avviso in avvisi + doppi_blocchi(blocchi):
        print(f"ATTENZIONE: {avviso}")
    for avviso in fuori_posto(scelte, blocchi):
        print(f"FUORI POSTO: {avviso}")
    for numero, liberi in senza_proprietario(scelte, blocchi).items():
        print(f"SENZA RIGA: #{numero} tocca {elenco_corto(liberi, 3)}")
    print(f"Righe valide adesso: {len(blocchi)}.")
    return 0


def numeri(args, adesso: datetime) -> int:
    richieste = richieste_aperte()
    scelte = richieste if args.tutte else recenti(richieste, args.giorni, adesso)
    carica(scelte)
    for percorso, lettera in REGISTRI.items():
        righe = righe_numerate(api(f"contents/{percorso}?ref={RAMO_GIOCO}", grezzo=True), lettera)
        doppi = ripetuti(righe)
        print(f"== {percorso} ==")
        print(f"Nel ramo di gioco: {len({n for n, _ in righe})} numeri, {len(doppi)} ripetuti.")
        if doppi:
            print("Ripetuti: " + ", ".join(sorted(doppi, key=lambda n: int(n[2:]))))
        for avviso in numeri_contesi(scelte, percorso, lettera, righe):
            print(f"CONTESO: {avviso}")
        tutti = [int(n[2:]) for n, _ in righe]
        tutti += [int(n[2:]) for r in scelte for n in numeri_nuovi(r.file.get(percorso, ""), lettera)]
        if tutti:
            print(f"Primo numero libero: {lettera}-{max(tutti) + 1}")
    return 0


def sha_del_file(percorso: str, ramo: str) -> str | None:
    try:
        return api(f"contents/{percorso}?ref={ramo}")["sha"]
    except ErroreRadar as errore:
        if "404" in str(errore):
            return None
        raise


def rami(args, adesso: datetime) -> int:
    diversi = 0
    for percorso in DOCUMENTI_COMUNI:
        principale, gioco = sha_del_file(percorso, "main"), sha_del_file(percorso, RAMO_GIOCO)
        if principale == gioco:
            stato = "uguale" if gioco else "manca in tutti e due"
        else:
            diversi += 1
            stato = (
                "manca in main" if not principale else "manca nel ramo di gioco" if not gioco else "DIVERSO"
            )
        print(f"{percorso:24} {stato}")
    print(f"{diversi} documenti diversi tra main e {RAMO_GIOCO}.")
    return 0


def main(argomenti: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("comando", choices=["conflitti", "numeri", "rami"])
    parser.add_argument("file", nargs="*", help="solo per conflitti: i file che stai per toccare")
    parser.add_argument("--mio", action="store_true", help="i file cambiati nel tuo ramo")
    parser.add_argument("--tutte", action="store_true", help="anche le richieste ferme")
    parser.add_argument("--giorni", type=int, default=3, help="oltre questi giorni una richiesta è ferma (3)")
    parser.add_argument("--elenco", type=Path, default=ELENCO, help="elenco dei blocchi")
    args = parser.parse_args(argomenti)
    if args.comando != "conflitti" and (args.file or args.mio):
        parser.error("file e --mio valgono solo per conflitti")
    comandi = {"conflitti": conflitti, "numeri": numeri, "rami": rami}
    try:
        return comandi[args.comando](args, datetime.now(timezone.utc))
    except (ErroreRadar, json.JSONDecodeError) as errore:
        print(f"CONTROLLO NON RIUSCITO: {errore}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
