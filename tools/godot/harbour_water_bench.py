"""Misura e filma il mare del porto, prima e dopo, con un comando solo.

Uso, da una copia di lavoro senza modifiche:
    python tools/godot/harbour_water_bench.py GODOT CARTELLA [--prova] [--senza-film]

1. controlla tutto cio' che puo' fermarlo a meta' (versione di Godot, copia pulita, file di prima);
2. importa quel che manca;
3. misura il mare di adesso, tutto e senza le sue parti, e Wren che attraversa l'acqua;
4. mette al loro posto i soli file dell'acqua di PRIMA, misura di nuovo, li riporta com'erano;
5. filma la camminata di giorno e al tramonto (camminata.avi).

Scrive le due misure in CARTELLA/dopo e CARTELLA/prima, e il confronto in CARTELLA/confronto.md.
I file dell'acqua tornano a posto anche se lo si interrompe. Se il computer si spegne nel mezzo, li
rimette il lancio seguente, o subito: python tools/godot/harbour_water_bench.py --rimetti
--prova arriva in fondo in fretta, con immagini piccole e pochi fotogrammi: i suoi numeri non contano.
"""

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
VERSIONE = "4.7.2"
SCENA = "res://tools/godot/harbour_water_bench.tscn"
# Il mare com'era prima di questo lavoro. Un commit e non un ramo: i rami uniti spariscono.
PRIMA = "f1f5605683d65c5db0786c7bdf695972a4bdf1ed"
ACQUA = [
    "assets/art/shaders/harbour_sea.gdshader",
    "assets/art/shaders/harbour_waves.gdshaderinc",
    "src/levels/narrows_porto/greybox.gdshader",
    "src/levels/narrows_porto/harbour_sea.gd",
    "src/levels/narrows_porto/harbour_swell.gd",
    "src/levels/narrows_porto/data/porto_mare.bin",
]
LIMITE = 900  # s, oltre qualcosa si e' fermato
LIMITE_IMPORT = 3 * 3600
RIPETE_GODOT = (".import", ".uid")  # file che Godot riscrive da se' quando importa


def git(*parole, dentro=None):
    return subprocess.run(["git", *parole], check=True, capture_output=True, input=dentro, cwd=RADICE).stdout


def esegui(comando, limite):
    """Lancia e aspetta. Se ci si ferma prima, chiude anche i processi aperti da quello lanciato."""
    print("lancio:", subprocess.list2cmdline(comando), flush=True)
    with subprocess.Popen(comando, cwd=RADICE) as processo:
        try:
            esito = processo.wait(limite)
        except BaseException:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(processo.pid)], check=False)
            processo.kill()
            processo.wait()
            raise
    if esito:
        sys.exit(f"Godot si e' chiuso con errore {esito}.")


def lancia(a, uscita, atteso, *altro, prima=()):
    atteso.unlink(missing_ok=True)  # Godot chiude senza errore anche quando uno script si rompe
    comando = [a.godot, "--path", ".", "--rendering-method", "forward_plus", "--windowed"]
    comando += ["--resolution", "320x180" if a.prova else "1920x1080", *prima, SCENA, "--"]
    esegui([*comando, uscita.as_posix(), *altro, *(["--quick"] if a.prova else [])], LIMITE)
    if not atteso.is_file() or not atteso.stat().st_size:
        sys.exit(f"Godot ha finito senza scrivere {atteso}: l'errore e' qui sopra.")


def acqua_di_prima():
    """I file dell'acqua nel commit PRIMA. Quelli grandi stanno in LFS e si chiedono a lui."""
    cerca = ["git", "cat-file", "-e", PRIMA + "^{commit}"]
    if subprocess.run(cerca, cwd=RADICE, capture_output=True, check=False).returncode:
        git("fetch", "origin", PRIMA)
    trovati = {}
    for nome in ACQUA:
        dati = git("show", f"{PRIMA}:{nome}")
        if dati.startswith(b"version https://git-lfs"):
            dati = git("lfs", "smudge", dentro=dati)
        if dati.startswith(b"version https://git-lfs"):
            sys.exit(f"LFS non scarica {nome} di prima.")
        trovati[nome] = dati
    return trovati


def riserva():
    """Dove aspettano i file di adesso mentre al loro posto ci sono quelli di prima."""
    return Path(os.fsdecode(git("rev-parse", "--absolute-git-dir").strip())) / "harbour_water_bench"


def scrivi(nome, dati):
    # tutto o niente, anche se la corrente va via nel mezzo
    vicino = RADICE / (nome + ".tmp")
    vicino.write_bytes(dati)
    os.replace(vicino, RADICE / nome)


def metti_prima(di_prima):
    cartella = riserva()
    nuova = cartella.with_suffix(".tmp")
    shutil.rmtree(nuova, ignore_errors=True)
    nuova.mkdir()
    for i, nome in enumerate(ACQUA):
        (nuova / str(i)).write_bytes((RADICE / nome).read_bytes())
    nuova.rename(cartella)
    for nome, dati in di_prima.items():
        scrivi(nome, dati)


def rimetti(di_prima):
    """Riporta i file di adesso. Non tocca quelli cambiati da qualcun altro nel frattempo."""
    cartella = riserva()
    if not cartella.is_dir():
        return
    altrui = []
    for i, nome in enumerate(ACQUA):
        adesso, ora = (cartella / str(i)).read_bytes(), (RADICE / nome).read_bytes()
        if ora == di_prima[nome]:
            scrivi(nome, adesso)
        elif ora != adesso:
            altrui.append(nome)
        (RADICE / (nome + ".tmp")).unlink(missing_ok=True)
    if altrui:
        sys.exit(f"Cambiati da altri, non li tocco: {', '.join(altrui)}. Quelli giusti sono in {cartella}")
    shutil.rmtree(cartella)
    print("File dell'acqua rimessi a posto.", flush=True)


def controlla(a):
    a.godot = shutil.which(a.godot) or sys.exit(f"Non trovo Godot: {a.godot}")
    a.godot = str(Path(a.godot).resolve())
    versione = subprocess.run([a.godot, "--version"], capture_output=True, text=True, check=False).stdout.strip()
    if not versione.startswith(VERSIONE):
        sys.exit(f"Serve Godot {VERSIONE}, questo e' {versione or 'muto'}.")
    righe = os.fsdecode(git("status", "--porcelain", "--untracked-files=no")).splitlines()
    sporchi = [r for r in righe if not r.strip().strip('"').endswith(RIPETE_GODOT)]
    if sporchi:
        elenco = "\n".join(sporchi[:10])
        sys.exit(f"La copia ha modifiche non salvate, non parto ({len(sporchi)} file):\n{elenco}")


def interrotto(segnale, _quadro):
    raise KeyboardInterrupt(segnale)


def confronto(cartella):
    prima, dopo = (json.loads((cartella / n / "harbour_water_bench.json").read_text(encoding="utf-8")) for n in ("prima", "dopo"))
    righe = [
        f"# Mare del porto, prima e dopo ({dopo['gpu']}, {dopo['resolution']})",
        "",
        "Millisecondi della scheda video (mediana) e memoria video in MB.",
        "",
        "| Vista | Senza mare | Prima | Dopo | Memoria prima | Memoria dopo |",
        "|---|---|---|---|---|---|",
    ]
    for vista, casi in dopo["views"].items():
        a, b = prima["views"][vista]["mare_intero"], casi["mare_intero"]
        righe.append(
            f"| {vista} | {casi['mare_nascosto']['gpu_ms']} | {a['gpu_ms']} | {b['gpu_ms']} "
            f"| {a['video_mb']} | {b['video_mb']} |"
        )
    for luce, b in dopo["walk"].items():
        a = prima["walk"][luce]
        righe.append(
            f"| Wren in acqua, {luce} | | {a['gpu_ms']} | {b['gpu_ms']} | {a['video_mb']} | {b['video_mb']} |"
        )
    righe += ["", "Quanto costa ogni parte (ms in meno senza di lei, o in piu' per pioggia e barile):", ""]
    for vista, casi in dopo["views"].items():
        intero = casi["mare_intero"]["gpu_ms"]
        parti = [f"{n} {c['gpu_ms'] - intero:+.2f}" for n, c in casi.items() if not n.startswith("mare_")]
        righe.append(f"- {vista}: {', '.join(parti)}")
    (cartella / "confronto.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("godot", nargs="?")
    p.add_argument("cartella", nargs="?", type=Path)
    p.add_argument("--senza-film", action="store_true")
    p.add_argument("--prova", action="store_true")
    p.add_argument("--rimetti", action="store_true")
    a = p.parse_args()
    if not a.rimetti and a.cartella is None:
        p.error("servono GODOT e CARTELLA")
    for nome in ("SIGTERM", "SIGBREAK"):  # il secondo e' la finestra chiusa, su Windows
        if hasattr(signal, nome):
            signal.signal(getattr(signal, nome), interrotto)
    di_prima = acqua_di_prima()
    rimetti(di_prima)
    if a.rimetti:
        return
    controlla(a)
    a.cartella = a.cartella.resolve()
    dopo, prima = a.cartella / "dopo", a.cartella / "prima"
    for cartella in (dopo, prima):
        cartella.mkdir(parents=True, exist_ok=True)

    esegui([a.godot, "--headless", "--path", ".", "--import"], LIMITE_IMPORT)
    lancia(a, dopo, dopo / "harbour_water_bench.json", prima=["--disable-vsync"])
    try:
        metti_prima(di_prima)
        lancia(a, prima, prima / "harbour_water_bench.json", "--brief", prima=["--disable-vsync"])
    finally:
        signal.signal(signal.SIGINT, signal.SIG_IGN)  # un secondo Ctrl+C non lo ferma a meta'
        rimetti(di_prima)
        signal.signal(signal.SIGINT, signal.default_int_handler)
    confronto(a.cartella)
    if not a.senza_film:
        film = a.cartella / "camminata.avi"
        passo = ["--fixed-fps", "10" if a.prova else "60", "--write-movie", film.as_posix()]
        lancia(a, dopo, film, "--film", prima=passo)
    print(f"Finito: {a.cartella}")


if __name__ == "__main__":
    main()
