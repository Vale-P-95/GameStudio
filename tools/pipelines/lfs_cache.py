#!/usr/bin/env python3
"""Cache condivisa degli oggetti Git LFS in /mnt/project-files/lfs-cache.

Uso, dalla radice di un clone:
  lfs_cache.py prendi [percorsi...]   copia dalla cache in .git/lfs gli oggetti richiesti
  lfs_cache.py aggiungi               mette in cache gli oggetti di .git/lfs che mancano

Ogni aggiunta scrive un tar e un indice propri (index-*.txt), così due sessioni
che aggiungono insieme non si sovrascrivono. Dopo `prendi` eseguire
`git lfs checkout`.
"""

import hashlib
import subprocess
import sys
import tarfile
import time
import uuid
from pathlib import Path

CACHE = Path("/mnt/project-files/lfs-cache")
TAR_LIMIT = 400_000_000


def indice() -> dict[str, tuple[str, str]]:
    """Restituisce {oid: (tar, percorso nel tar)} unendo tutti gli indici."""
    voci = {}
    for f in sorted(CACHE.glob("index*.txt")):
        for riga in f.read_text().splitlines():
            parti = riga.split()
            if len(parti) == 3:
                voci[parti[0]] = (parti[1], parti[2])
    return voci


def percorso(oid: str) -> str:
    return f"{oid[:2]}/{oid[2:4]}/{oid}"


def prendi(radice: Path, percorsi: list[str]) -> None:
    comando = ["git", "lfs", "ls-files", "-l"]
    if percorsi:
        comando += ["-I", ",".join(percorsi)]
    righe = subprocess.check_output(comando, cwd=radice, text=True).splitlines()
    voluti = {r.split()[0] for r in righe}
    oggetti = radice / ".git/lfs/objects"
    voci = indice()
    per_tar: dict[str, set[str]] = {}
    mancanti = 0
    for oid in voluti:
        if (oggetti / percorso(oid)).exists():
            continue
        if oid in voci:
            per_tar.setdefault(voci[oid][0], set()).add(voci[oid][1])
        else:
            mancanti += 1
    for nome, membri in sorted(per_tar.items()):
        with tarfile.open(CACHE / nome) as tar:
            tar.extractall(oggetti, [m for m in tar if m.name.removeprefix("./") in membri], filter="data")
    print(f"dalla cache: {sum(map(len, per_tar.values()))}, da scaricare da GitHub: {mancanti}")


def aggiungi(radice: Path) -> None:
    voci = indice()
    nuovi = []
    for f in (radice / ".git/lfs/objects").glob("??/??/*"):
        if len(f.name) != 64 or f.name in voci:
            continue
        with f.open("rb") as h:
            if hashlib.file_digest(h, "sha256").hexdigest() == f.name:
                nuovi.append(f)
    gruppi, peso = [[]], 0
    for f in sorted(nuovi):
        dim = f.stat().st_size
        if gruppi[-1] and peso + dim > TAR_LIMIT:
            gruppi.append([])
            peso = 0
        gruppi[-1].append(f)
        peso += dim
    for gruppo in filter(None, gruppi):
        sigla = f"{time.strftime('%m%d-%H%M')}-{uuid.uuid4().hex[:6]}"
        nome = f"lfs-{sigla}.tar"
        with tarfile.open(CACHE / nome, "w") as tar:
            for f in gruppo:
                tar.add(f, arcname=percorso(f.name))
        # L'indice si scrive dopo il tar: chi legge non vede voci incomplete.
        (CACHE / f"index-{sigla}.txt").write_text(
            "".join(f"{f.name} {nome} {percorso(f.name)}\n" for f in gruppo)
        )
    print(f"aggiunti {len(nuovi)} oggetti, {sum(f.stat().st_size for f in nuovi) / 1e9:.2f} GB")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("prendi", "aggiungi"):
        sys.exit(__doc__)
    radice = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    if sys.argv[1] == "prendi":
        prendi(radice, sys.argv[2:])
    else:
        aggiungi(radice)
