#!/usr/bin/env python3
"""Tetto della memoria video di una scena: la PR che lo supera non passa, e si legge che cosa è cresciuto.

    godot --headless --path . res://tools/ci/scene_memory.tscn -- SCENA caricati.json
    python3 tools/ci/scene_memory.py caricati.json            confronta con l'elenco salvato
    python3 tools/ci/scene_memory.py caricati.json --scrivi   salva il nuovo elenco

Non serve una scheda video. Godot dice che cosa carica la scena e quanto pesano le mesh; il peso di
un'immagine si calcola da misura vera e formato, letti dal file e dal suo .import in git: in CI le
immagini importate sono ridotte e non direbbero il vero. Le immagini estratte dai .glb contano come
compresse (docs/tech/memoria-texture.md). Restano fuori ombre, schermo e immagini fatte dal codice:
quanto pesano e perché il tetto è quello è scritto nello stesso documento.
"""

import functools
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

MB = 1048576
ELENCO = Path("tools/ci/scene_memory.json")
# Sotto questa crescita una voce non si elenca (MB).
MINIMO = 0.1


def misura(dati: bytes) -> tuple[int, int, bool]:
    """Larghezza, altezza e presenza della trasparenza di PNG, WebP, JPEG o HDR."""
    if dati[:8] == b"\x89PNG\r\n\x1a\n":
        largo, alto = struct.unpack(">II", dati[16:24])
        return largo, alto, dati[25] in (4, 6)
    if dati[:4] == b"RIFF" and dati[8:12] == b"WEBP":
        tipo = dati[12:16]
        if tipo == b"VP8X":
            return (int.from_bytes(dati[24:27], "little") + 1,
                    int.from_bytes(dati[27:30], "little") + 1, bool(dati[20] & 16))
        if tipo == b"VP8L":
            bit = int.from_bytes(dati[21:25], "little")
            return (bit & 0x3FFF) + 1, (bit >> 14 & 0x3FFF) + 1, bool(bit >> 28 & 1)
        largo, alto = struct.unpack("<HH", dati[26:30])
        return largo & 0x3FFF, alto & 0x3FFF, False
    if dati[:2] == b"\xff\xd8":
        i = 2
        while i < len(dati):
            segno, lungo = dati[i + 1], struct.unpack(">H", dati[i + 2:i + 4])[0]
            if 0xC0 <= segno <= 0xCF and segno not in (0xC4, 0xC8, 0xCC):
                alto, largo = struct.unpack(">HH", dati[i + 5:i + 9])
                return largo, alto, False
            i += 2 + lungo
    if dati[:2] == b"#?":
        alto, largo = re.search(rb"-Y (\d+) \+X (\d+)", dati).groups()
        return int(largo), int(alto), False
    raise ValueError("formato non riconosciuto (puntatore LFS non scaricato?)")


def nel_glb(modello: Path) -> dict[str, bytes]:
    """Le immagini chiuse dentro un .glb: {nome: byte}."""
    dati = modello.read_bytes()
    lungo = struct.unpack("<I", dati[12:16])[0]
    capo, trovate = json.loads(dati[20:20 + lungo]), {}
    for i, voce in enumerate(capo.get("images", [])):
        if "bufferView" in voce:
            vista = capo["bufferViews"][voce["bufferView"]]
            da = 28 + lungo + vista.get("byteOffset", 0)
            trovate[voce.get("name", str(i))] = dati[da:da + vista["byteLength"]]
    return trovate


@functools.cache
def _archivio() -> subprocess.Popen:
    """Un solo git aperto per tutte le letture: uno per file costa un minuto."""
    return subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def in_git(percorso: str) -> str:
    """Il testo di un file nell'ultimo commit, vuoto se non c'è."""
    git = _archivio()
    git.stdin.write(f"HEAD:{percorso}\n".encode())
    git.stdin.flush()
    capo = git.stdout.readline().split()
    if len(capo) != 3 or not capo[2].isdigit():
        return ""
    return git.stdout.read(int(capo[2]) + 1).decode("utf-8", "replace")


def originale(percorso: Path) -> bytes:
    """I byte dell'immagine come sta in git: la CI riduce sul posto i file *_T_*, anche quelli versionati."""
    oid = re.search(r"^oid sha256:(\w+)", in_git(str(percorso))[:200], re.M)
    if oid:
        oggetto = Path(".git/lfs/objects") / oid[1][:2] / oid[1][2:4] / oid[1]
        if oggetto.is_file():
            return oggetto.read_bytes()
    return percorso.read_bytes()


def regole(percorso: str) -> dict[str, str]:
    """Le voci del .import in git, non di quello su disco: la CI vi scrive un limite di misura."""
    return dict(r.split("=", 1) for r in in_git(f"{percorso}.import").splitlines() if "=" in r)


def peso(largo: int, alto: int, trasparente: bool, voci: dict[str, str]) -> int:
    """Byte sulla scheda video di un'immagine importata con queste voci."""
    limite = int(voci.get("process/size_limit", 0))
    if limite and max(largo, alto) > limite:
        scala = limite / max(largo, alto)
        largo, alto = max(1, int(largo * scala)), max(1, int(alto * scala))
    modo = voci.get("compress/mode", "2")
    fette = 1
    if "slices/horizontal" in voci:
        righe, colonne = int(voci["slices/vertical"]), int(voci["slices/horizontal"])
        fette, largo, alto = righe * colonne, largo // colonne, alto // righe
        if modo in ("2", "4"):  # Godot porta le fette compresse alla potenza di due che le contiene
            largo, alto = 1 << (largo - 1).bit_length(), 1 << (alto - 1).bit_length()
    blocco = 0
    if modo in ("2", "4"):
        # BC7 e BC5 (normali) e BC3 (trasparenza) 16 byte ogni 4 x 4 pixel, BC1 8.
        ricco = voci.get("compress/high_quality", "true") == "true"
        blocco = 16 if ricco or trasparente or voci.get("compress/normal_map") == "1" else 8
    totale = 0
    while True:
        totale += -(-largo // 4) * -(-alto // 4) * blocco if blocco else largo * alto * 4
        if max(largo, alto) == 1 or voci.get("mipmaps/generate", "true") != "true":
            return totale * fette
        largo, alto = max(1, largo // 2), max(1, alto // 2)


def conta(caricati: dict) -> dict[str, float]:
    """MB per file: immagini e modelli. Un modello porta con sé le immagini che ha dentro: secondo
    l'ordine di importazione Godot le tiene nella scena o in file a parte, e qui non deve contare."""
    voci: dict[str, float] = {}
    modelli = {Path(n.removeprefix("res://")) for n in caricati["meshes"] if n.endswith(".glb")}
    dentro = {m: nel_glb(m) for m in sorted(modelli)}
    estratte = {f"{m.with_suffix('')}_{nome}" for m, immagini in dentro.items() for nome in immagini}
    for nome in caricati["textures"]:
        percorso = Path(nome.removeprefix("res://"))
        if str(percorso.with_suffix("")) not in estratte:
            voci[str(percorso)] = peso(*misura(originale(percorso)), regole(str(percorso))) / MB
    for modello, immagini in dentro.items():
        for nome, dati in immagini.items():
            voci[f"{modello} ({nome})"] = peso(*misura(dati), {}) / MB
    for nome, parti in caricati["meshes"].items():
        percorso = nome.removeprefix("res://") or "(mesh fatte dal codice)"
        voci[percorso] = voci.get(percorso, 0.0) + sum(parti.values()) / MB
    return {n: round(v, 2) for n, v in sorted(voci.items()) if v >= 0.005}


def confronta(prima: dict[str, float], dopo: dict[str, float]) -> list[tuple[float, str]]:
    """Le voci cresciute, dalla più pesante: (MB in più, nome)."""
    cresciute = [(v - prima.get(n, 0.0), n) for n, v in dopo.items()]
    return sorted((c for c in cresciute if c[0] >= MINIMO), key=lambda c: (-c[0], c[1]))


def main(args: list[str]) -> int:
    dopo = conta(json.loads(Path(args[0]).read_text(encoding="utf-8")))
    salvato = json.loads(ELENCO.read_text(encoding="utf-8"))
    tetto, prima = salvato["tetto_mb"], salvato["voci"]
    totale = sum(dopo.values())
    if "--scrivi" in args:
        salvato["voci"] = dopo
        ELENCO.write_text(json.dumps(salvato, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Memoria video della scena: {totale:.0f} MB, tetto {tetto} MB "
          f"(elenco salvato: {sum(prima.values()):.0f} MB)")
    for quanto, nome in confronta(prima, dopo):
        print(f"  +{quanto:.1f} MB  {nome}{'' if nome in prima else '  (nuovo)'}")
    tolte = sum(v for n, v in prima.items() if n not in dopo)
    if tolte:
        print(f"  -{tolte:.1f} MB di voci che non si caricano più")
    if totale > tetto:
        print(f"::error::La scena supera il tetto di memoria video di {totale - tetto:.0f} MB. "
              "Le voci cresciute sono qui sopra; che cosa fare è in docs/tech/memoria-texture.md.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
