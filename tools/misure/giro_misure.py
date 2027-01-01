#!/usr/bin/env python3
"""Lancia in fila tutte le misure pronte, con un solo comando, e ne fa un unico riepilogo.

Uso, sul PC. Questa cartella va prima copiata fuori dalla copia di lavoro, che durante il giro cambia
versione:
  python giro_misure.py --godot <Godot console> --copia C:\\Dev\\casa-prova --uscita <cartella>

Le misure stanno in misure.json. Per ognuna: porta la copia sul suo commit, importa quello che
manca, aspetta che la scheda si raffreddi, la lancia e controlla che sia finita bene.
Se si ferma, lo stesso comando riparte dalla misura non finita: quelle riuscite sullo stesso commit
e con lo stesso driver non si rifanno (--da-capo le rifà tutte). Una misura fallita non ferma le
altre.

Non tocca il lavoro di nessuno: parte solo se nella copia sono cambiati soltanto file .import e
.uid, se nessun altro Godot è aperto e se sul disco c'è posto per tutto il giro con 6 GB di avanzo.
Non forza mai un cambio di versione e non cancella nulla da solo. Alla fine riporta la copia dov'era.

Se il posto manca: --spazio dice quanto serve e quanto si può liberare, senza toccare nulla;
--libera-importati toglie dalla copia le sole importazioni di versioni che non ci sono più, che
Godot sa rifare. Va data solo se Valerio è d'accordo.
"""

import argparse
import contextlib
import ctypes
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registro  # noqa: E402
import sensori  # noqa: E402

QUI = Path(__file__).resolve().parent
SPAZIO_MINIMO = 6 * 1024**3
FREDDA = 55  # °C a cui la scheda è di nuovo a riposo
TROPPO_CALDA = 88  # gradi: oltre, la misura si ferma
OGNI = 5  # secondi fra due letture della temperatura
PAUSA_MINIMA, PAUSA_MASSIMA = 60, 300  # s fra una misura e l'altra
IMPORTAZIONE = 3600  # s
DOPO = 2 * 3600  # s per il comando finale
GENERATI = (".import", ".uid")
# L'editor di Godot lo riscrive da sé. Durante il giro git fa finta di niente, senza toccarlo: anche le
# misure che controllano la copia per conto loro si fermerebbero.
RISCRITTO = "default_bus_layout.tres"
IMPORTATO = re.compile(r"imported/([^\"\n/]+-[0-9a-f]{32})")


class Fermo(Exception):
    """Non si può misurare: il messaggio dice perché e che cosa fare."""


def git(copia, *parole, dentro=None):
    fatto = subprocess.run(["git", "-C", str(copia), *parole], capture_output=True, text=True, encoding="utf-8", input=dentro)
    if fatto.returncode:
        raise Fermo(f"git {' '.join(parole)}: {fatto.stderr.strip()[-400:]}")
    return fatto.stdout


def lavoro_di_altri(stato):
    """I file cambiati che non sono generati da Godot, da `git status --porcelain`."""
    righe = [riga[3:].strip('"') for riga in stato.splitlines() if riga and not riga.startswith("??")]
    return [nome for nome in righe if not nome.endswith(GENERATI)]


def completa(copia, elenco=QUI / "percorsi.txt"):
    """In una copia parziale fa comparire i file che servono alle misure. Non ne toglie."""
    letto = subprocess.run(["git", "-C", str(copia), "config", "core.sparseCheckout"], capture_output=True, text=True, check=False)
    if letto.stdout.strip() != "true":
        return
    presenti = set(git(copia, "sparse-checkout", "list").splitlines())
    servono = [riga for riga in elenco.read_text(encoding="utf-8").splitlines() if riga and not riga.startswith("#")]
    mancano = [riga for riga in servono if riga not in presenti]
    if mancano:
        print(f"Aggiungo alla copia {len(mancano)} percorsi che servono alle misure.", flush=True)
        git(copia, "sparse-checkout", "add", "--stdin", dentro="\n".join(mancano) + "\n")


def spazio_che_serve(voci, esiti, driver):
    """I byte liberi che servono per finire il giro: l'avanzo più quello che lasciano le misure da fare."""
    restano = [voce for voce in voci if not gia_fatta(voce, esiti.get(voce["nome"]), driver)]
    return SPAZIO_MINIMO + sum(voce.get("spazio_gb", 0) for voce in restano) * 1024**3 if restano else 0


def importati_di_troppo(copia):
    """Le importazioni nella copia che nessun file .import di adesso nomina più."""
    usati = set()
    for foglio in copia.rglob("*.import"):
        if foglio.is_file() and ".godot" not in foglio.relative_to(copia).parts:
            usati.update(IMPORTATO.findall(foglio.read_text(encoding="utf-8", errors="replace")))
    trovati = []
    for file in (copia / ".godot" / "imported").glob("*"):
        nome = IMPORTATO.search("imported/" + file.name)
        if file.is_file() and nome and nome.group(1) not in usati:
            trovati.append(file)
    return trovati


def giga(byte):
    return f"{byte / 1024**3:.1f} GB"


def conto_dello_spazio(voci, copia, uscita, libera=False):
    """Dice quanto manca; con `libera` toglie le importazioni di troppo, solo dentro la copia."""
    if libera and altri_godot():
        raise Fermo("c'è un Godot aperto: chiudilo prima di liberare spazio")
    diario = uscita / "giro.json"
    esiti = json.loads(diario.read_text(encoding="utf-8")) if diario.exists() else {}
    troppi = importati_di_troppo(copia)
    peso = sum(file.stat().st_size for file in troppi)
    serve = spazio_che_serve(voci, esiti, (scheda() or {"driver": "sconosciuto"})["driver"])
    print(f"Liberi {giga(shutil.disk_usage(copia).free)}, ne servono {giga(serve)}.")
    print(f"Importazioni di versioni passate nella copia: {len(troppi)} file, {giga(peso)}.")
    if libera:
        for file in troppi:
            file.unlink()
        print(f"Tolte. Adesso liberi {giga(shutil.disk_usage(copia).free)}.")


def scheda():
    """Driver e temperatura della scheda, o None dove nvidia-smi non c'è."""
    try:
        letto = subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version,temperature.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=20, check=True,
        )
        driver, gradi = letto.stdout.strip().splitlines()[0].split(",")
        return {"driver": driver.strip(), "gradi": round(float(gradi))}
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None


@contextlib.contextmanager
def sveglio():
    """Finché dura il lavoro Windows non sospende il PC e non spegne lo schermo; poi torna com'era."""
    if sys.platform != "win32":
        yield
        return
    chiede = ctypes.windll.kernel32.SetThreadExecutionState
    chiede(0x80000003)  # continuo, sistema acceso, schermo acceso
    try:
        yield
    finally:
        chiede(0x80000000)


def altri_godot():
    if sys.platform != "win32":
        return []
    letto = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True, check=False)
    return [riga.split('","')[0].strip('"') for riga in letto.stdout.splitlines() if "godot" in riga.lower()]


def raffredda(minima=PAUSA_MINIMA, massima=PAUSA_MASSIMA):
    inizio = time.monotonic()
    time.sleep(minima)
    while time.monotonic() - inizio < massima:
        ora = scheda()
        if ora is None or ora["gradi"] <= FREDDA:
            break
        time.sleep(10)
    return time.monotonic() - inizio


def gia_fatta(voce, esito, driver):
    return bool(esito) and esito["riuscita"] and esito["commit"] == voce["commit"] and esito["driver"] == driver


def riempi(testo, valori):
    for nome, valore in valori.items():
        testo = testo.replace("{" + nome + "}", str(valore))
    return testo


def ferma(processo):
    """Ferma quello che il giro ha lanciato e i programmi aperti da lui, nessun altro."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/PID", str(processo.pid), "/T", "/F"], capture_output=True, check=False)
    else:
        processo.kill()
    processo.wait()


def lancia(comando, copia, registro, secondi):
    """Lancia e aspetta; oltre il tempo dato, o con la scheda troppo calda, ferma solo quello che ha lanciato."""
    inizio = time.monotonic()
    with registro.open("w", encoding="utf-8", errors="replace") as scrive:
        try:
            processo = subprocess.Popen(comando, cwd=copia, stdout=scrive, stderr=subprocess.STDOUT)
        except OSError as errore:
            return str(errore)
        while True:
            try:
                return processo.wait(timeout=OGNI)
            except subprocess.TimeoutExpired:
                ora = scheda()
            if ora and ora["gradi"] > TROPPO_CALDA:
                ferma(processo)
                return f"scheda a {ora['gradi']} °C"
            if time.monotonic() - inizio > secondi:
                ferma(processo)
                return "tempo scaduto"


def prepara(voce, copia, godot, uscita):
    if altri_godot():
        raise Fermo(f"c'è già un Godot aperto ({', '.join(altri_godot())}): chiudilo e rilancia")
    altri = lavoro_di_altri(git(copia, "status", "--porcelain", "--untracked-files=no"))
    if altri:
        raise Fermo(f"nella copia ci sono modifiche non salvate: {', '.join(altri[:5])}")
    if shutil.disk_usage(copia).free < SPAZIO_MINIMO:
        raise Fermo("sul disco restano meno di 6 GB")
    if git(copia, "rev-parse", "HEAD").strip() != git_commit(copia, voce):
        git(copia, "checkout", "--detach", voce["commit"])
    importa(copia, godot, uscita)


def importa(copia, godot, uscita):
    fine = lancia([godot, "--headless", "--path", str(copia), "--import"], copia, uscita / "importazione.log", IMPORTAZIONE)
    if fine != 0:
        raise Fermo(f"importazione non riuscita ({fine}): vedi importazione.log")


def dove(copia):
    """Il ramo su cui sta la copia, o il commit se è staccata."""
    ramo = git(copia, "rev-parse", "--abbrev-ref", "HEAD").strip()
    return git(copia, "rev-parse", "HEAD").strip() if ramo == "HEAD" else ramo


def rimetti(prima, copia, godot, uscita):
    """Riporta la copia dov'era: i collegamenti sul Desktop di Valerio aprono quella."""
    if dove(copia) == prima:
        return
    try:
        git(copia, "checkout", prima)
        importa(copia, godot, uscita)
    except Fermo as errore:
        print(f"ATTENZIONE: la copia non è tornata a {prima}: {errore}", flush=True)


def git_commit(copia, voce):
    """Il commit intero della voce, scaricato se nella copia manca."""
    try:
        return git(copia, "rev-parse", "--verify", voce["commit"] + "^{commit}").strip()
    except Fermo:
        git(copia, "fetch", "origin", voce["ramo"])
        return git(copia, "rev-parse", "--verify", voce["commit"] + "^{commit}").strip()


def misura(voce, copia, godot, uscita, pausa):
    """Una misura intera; restituisce che cosa è successo."""
    qui = uscita / voce["nome"]
    qui.mkdir(parents=True, exist_ok=True)
    stato = scheda() or {"driver": "sconosciuto", "gradi": None}
    esito = {"commit": voce["commit"], "driver": stato["driver"], "riuscita": False, "perche": ""}
    try:
        prepara(voce, copia, godot, qui)
        esito["pausa_s"] = round(raffredda(*pausa))
        esito["gradi_prima"] = (scheda() or stato)["gradi"]
        valori = {"godot": godot, "copia": copia, "uscita": qui, "python": sys.executable, "qui": QUI}
        attesi = [qui / nome for nome in voce["attesi"]]
        vecchi = {file: file.stat().st_mtime_ns for file in attesi if file.exists()}
        inizio = time.monotonic()
        with sensori.Sensori(qui / "sensori.csv"):
            codice = lancia([riempi(p, valori) for p in voce["comando"]], copia, qui / "registro.log", voce["minuti"] * 60)
        esito["sensori"] = sensori.riassumi(qui / "sensori.csv")
        esito["durata_s"] = round(time.monotonic() - inizio)
        esito["gradi_dopo"] = (scheda() or stato)["gradi"]
        mancano = [f.name for f in attesi if not f.exists() or vecchi.get(f) == f.stat().st_mtime_ns]
        if codice != 0:
            esito["perche"] = f"codice {codice}, vedi registro.log"
        elif mancano:
            esito["perche"] = "non ha scritto " + ", ".join(mancano)
        esito["riuscita"] = not esito["perche"]
        if esito["riuscita"]:
            per_il_registro(voce, attesi, uscita, esito["sensori"])
    except Fermo as errore:
        esito["perche"] = str(errore)
    return esito


def per_il_registro(voce, attesi, uscita, letti=None):
    """Il riassunto della misura per docs/misure/giri, da copiare nel repo (regola D-088)."""
    file = [f for f in attesi if f.name in ("costi.json", "cammino.json")]
    if not file:
        return
    nome = re.sub(r"[^a-z0-9-]+", "-", voce["nome"].lower())
    testa = {"id": f"{time.strftime('%Y-%m-%d')}-{nome}", "titolo": voce["titolo"], "commit": voce["commit"], "note": "–", "prove": bool(voce.get("prove"))}
    dati = [json.loads(f.read_text(encoding="utf-8")) for f in file]
    registro.salva(testa | registro.riassumi(dati) | ({"sensori": letti} if letti else {}), uscita / "registro")


def riepilogo(voci, esiti, uscita):
    righe = ["# Giro delle misure", "", "| Misura | Esito | Commit | Driver | Durata | Scheda prima e dopo |", "|---|---|---|---|---|---|"]
    for voce in voci:
        esito = esiti.get(voce["nome"])
        if esito is None:
            righe.append(f"| {voce['titolo']} | non ancora fatta | {voce['commit'][:9]} | – | – | – |")
            continue
        fine = "riuscita" if esito["riuscita"] else "**non riuscita:** " + esito["perche"]
        gradi = f"{esito.get('gradi_prima', '–')} → {esito.get('gradi_dopo', '–')} °C"
        righe.append(
            f"| {voce['titolo']} | {fine} | {esito['commit'][:9]} | {esito['driver']} | {esito.get('durata_s', '–')} s | {gradi} |"
        )
    for voce in voci:
        pagina = uscita / voce["nome"] / voce.get("pagina", "")
        if esiti.get(voce["nome"], {}).get("riuscita") and pagina.is_file():
            testo = pagina.read_text(encoding="utf-8").replace("\n#", "\n##")
            righe += ["", "---", "", "#" + testo.strip()]
    (uscita / "riepilogo.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


def giro(voci, copia, godot, uscita, da_capo=False, pausa=(PAUSA_MINIMA, PAUSA_MASSIMA)):
    uscita.mkdir(parents=True, exist_ok=True)
    diario = uscita / "giro.json"
    esiti = {} if da_capo or not diario.exists() else json.loads(diario.read_text(encoding="utf-8"))
    libero, serve = shutil.disk_usage(copia).free, spazio_che_serve(voci, esiti, (scheda() or {"driver": "sconosciuto"})["driver"])
    if libero < serve:
        raise Fermo(f"sul disco ci sono {giga(libero)} e per il giro ne servono {giga(serve)}: guarda --spazio")
    prima = dove(copia)
    coperto = RISCRITTO in lavoro_di_altri(git(copia, "status", "--porcelain", "--untracked-files=no"))
    if coperto:
        git(copia, "update-index", "--assume-unchanged", RISCRITTO)
    try:
        completa(copia)
        tutte(voci, esiti, copia, godot, uscita, pausa)
        rimetti(prima, copia, godot, uscita)
    finally:
        if coperto:
            git(copia, "update-index", "--no-assume-unchanged", RISCRITTO)
    riepilogo(voci, esiti, uscita)
    return all(esiti[voce["nome"]]["riuscita"] for voce in voci)


def tutte(voci, esiti, copia, godot, uscita, pausa):
    for numero, voce in enumerate(voci, 1):
        driver = (scheda() or {"driver": "sconosciuto"})["driver"]
        if gia_fatta(voce, esiti.get(voce["nome"]), driver):
            print(f"{numero}/{len(voci)} {voce['titolo']}: già fatta", flush=True)
            continue
        print(f"{numero}/{len(voci)} {voce['titolo']}: in corso, al massimo {voce['minuti']} minuti", flush=True)
        esiti[voce["nome"]] = esito = misura(voce, copia, godot, uscita, pausa)
        (uscita / "giro.json").write_text(json.dumps(esiti, indent=1, ensure_ascii=False), encoding="utf-8")
        riepilogo(voci, esiti, uscita)
        print("   " + ("riuscita" if esito["riuscita"] else "NON riuscita: " + esito["perche"]), flush=True)


def main():
    legge = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    legge.add_argument("--godot", required=True)
    legge.add_argument("--copia", required=True, type=Path)
    legge.add_argument("--uscita", required=True, type=Path)
    legge.add_argument("--solo", help="nomi delle misure da fare, separati da virgole")
    legge.add_argument("--da-capo", action="store_true")
    legge.add_argument("--spazio", action="store_true", help="dice solo quanto spazio serve e quanto se ne può liberare")
    legge.add_argument("--libera-importati", action="store_true", help="toglie le importazioni di versioni che non ci sono più")
    legge.add_argument("--poi", nargs=argparse.REMAINDER, help="per ultimo: un comando da lanciare a giro finito, a scheda fredda")
    legge.add_argument("--elenco", type=Path, default=QUI / "misure.json")
    dati = legge.parse_args()
    voci = json.loads(dati.elenco.read_text(encoding="utf-8"))
    if dati.solo:
        voci = [voce for voce in voci if voce["nome"] in dati.solo.split(",")]
    # "HEAD": la versione su cui sta già la copia, quella che si gioca. Nessun cambio di versione.
    for voce in voci:
        if voce["commit"] == "HEAD":
            voce["commit"] = git(dati.copia, "rev-parse", "HEAD").strip()
    uscita = dati.uscita.resolve()
    if uscita.is_relative_to(dati.copia.resolve()):
        legge.error("--uscita deve stare fuori dalla copia")
    if dati.spazio or dati.libera_importati:
        conto_dello_spazio(voci, dati.copia.resolve(), uscita, dati.libera_importati)
        return 0
    with sveglio():
        bene = giro(voci, dati.copia.resolve(), dati.godot, uscita, dati.da_capo)
        print(f"Riepilogo: {uscita / 'riepilogo.md'}", flush=True)
        if dati.poi:
            raffredda()
            fine = lancia(dati.poi, uscita, uscita / "poi.log", DOPO)
            print(f"Comando finale: {'riuscito' if fine == 0 else fine}, vedi {uscita / 'poi.log'}")
            bene = bene and fine == 0
    return 0 if bene else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Fermo as motivo:
        sys.exit(f"Non parto: {motivo}")
