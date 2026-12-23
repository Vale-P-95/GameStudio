#!/usr/bin/env python3
"""Scorta degli oggetti Git LFS per la CI, tenuta in artifact "lfs-store".

La cache di Actions si ferma a 10 GB per repository e non basta per LFS più
import: veniva cancellata e ogni giro riscaricava tutto da LFS. Gli artifact
non hanno quel limite e non consumano la banda LFS.

  lfs_store.py restore   mette in .git/lfs gli oggetti di .lfs-oids.txt presenti negli artifact
  lfs_store.py stage     raccoglie in .lfs-new quelli che negli artifact ancora non ci sono
"""

import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

NOME = "lfs-store"
OGGETTI = Path(".git/lfs/objects")
PRESENTI = Path(".lfs-store-oids")


def percorso(oid: str) -> Path:
    return OGGETTI / oid[:2] / oid[2:4] / oid


def voluti() -> set[str]:
    return {r.split()[0] for r in Path(".lfs-oids.txt").read_text().splitlines() if r}


class _SenzaRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def chiama(url: str):
    richiesta = urllib.request.Request(url, headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}"})
    return urllib.request.build_opener(_SenzaRedirect).open(richiesta, timeout=120)


def artifact() -> list[dict]:
    base = f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/repos/{os.environ['GITHUB_REPOSITORY']}"
    voci, pagina = [], 1
    while True:
        with chiama(f"{base}/actions/artifacts?name={NOME}&per_page=100&page={pagina}") as r:
            lotto = json.load(r)["artifacts"]
        voci += [a for a in lotto if not a["expired"]]
        if len(lotto) < 100:
            return voci
        pagina += 1


def scarica(url: str, dove: Path) -> None:
    # L'API risponde con un redirect a un indirizzo firmato, che rifiuta l'intestazione di GitHub.
    try:
        chiama(url).close()
        raise RuntimeError("redirect atteso")
    except urllib.error.HTTPError as e:
        if e.code != 302:
            raise
        firmato = e.headers["Location"]
    with urllib.request.urlopen(firmato, timeout=300) as r, dove.open("wb") as f:
        while blocco := r.read(1 << 22):
            f.write(blocco)


def restore() -> None:
    mancanti = {o for o in voluti() if not percorso(o).exists()}
    trovati: set[str] = set()
    zip_tmp = Path(".lfs-store.zip")
    for a in artifact():
        if not mancanti:
            break
        try:
            scarica(a["archive_download_url"], zip_tmp)
            with zipfile.ZipFile(zip_tmp) as z:
                for info in z.infolist():
                    oid = Path(info.filename).name
                    if oid not in mancanti:
                        continue
                    destinazione = percorso(oid)
                    destinazione.parent.mkdir(parents=True, exist_ok=True)
                    provvisorio = destinazione.with_suffix(".part")
                    impronta = hashlib.sha256()
                    with z.open(info) as origine, provvisorio.open("wb") as f:
                        while blocco := origine.read(1 << 22):
                            impronta.update(blocco)
                            f.write(blocco)
                    if impronta.hexdigest() == oid:
                        provvisorio.replace(destinazione)
                        mancanti.discard(oid)
                        trovati.add(oid)
                    else:
                        provvisorio.unlink()
        except Exception as e:  # La scorta è un risparmio: se manca, scarica git lfs pull.
            print(f"::warning::artifact {a['id']} non usato: {e}")
        finally:
            zip_tmp.unlink(missing_ok=True)
    PRESENTI.write_text("".join(f"{o}\n" for o in sorted(trovati)))
    print(f"dalla scorta: {len(trovati)}, ancora mancanti: {len(mancanti)}")


def stage() -> None:
    gia = set(PRESENTI.read_text().split()) if PRESENTI.exists() else set()
    nuovi = [o for o in voluti() - gia if percorso(o).is_file()]
    cartella = Path(".lfs-new")
    cartella.mkdir(exist_ok=True)
    for oid in nuovi:
        os.link(percorso(oid), cartella / oid)
    print(f"da aggiungere alla scorta: {len(nuovi)}")
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
        f.write(f"nuovi={len(nuovi)}\n")


if __name__ == "__main__":
    {"restore": restore, "stage": stage}[sys.argv[1]]()
