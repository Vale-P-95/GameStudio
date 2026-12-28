"""Prepara la prova del cielo del porto: scarica i cieli veri e ne misura sole ed esposizione.

    python3 tools/godot/harbour_sky/prepara.py [2k|4k]

Scrive in `cieli/` (fuori da git) le foto a 360 gradi di Poly Haven, CC0, e `condizioni.json`.
La misura del sole e' quella delle vasche dell'acqua. Servono numpy, scipy e opencv.
"""

import json
import sys
from pathlib import Path

import cv2

QUI = Path(__file__).resolve().parent
CIELI = QUI / "cieli"
sys.path.insert(0, str(QUI.parent / "water_tanks"))
import prepara as vasche  # serve la cartella aggiunta sopra


def aria(voce):
    """Luce media del cielo basso, da 2 a 12 gradi: il colore che prende la foschia."""
    foto = cv2.imread(str(CIELI / f"{voce['cielo']}.hdr"), cv2.IMREAD_UNCHANGED)[..., ::-1]
    alto = foto.shape[0]
    fascia = foto[int(alto * (0.5 - 12 / 180)) : int(alto * (0.5 - 2 / 180))]
    return dict(voce, aria=[round(float(c) * voce["guadagno"], 3) for c in fascia.mean((0, 1))])


def main():
    vasche.CIELI = CIELI
    misura = sys.argv[1] if len(sys.argv) > 1 else "2k"
    vasche.FONTE = f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{misura}/%s_{misura}.hdr"
    CIELI.mkdir(exist_ok=True)
    (CIELI / ".gdignore").touch()
    voci = [aria(vasche.luce(v)) for v in json.loads((QUI / "cieli.json").read_text())["condizioni"]]
    (CIELI / "condizioni.json").write_text(json.dumps(voci, indent="\t", ensure_ascii=False) + "\n")
    for v in voci:
        print(v["nome"], v["sole_colonna"], v["sole_gradi"], v["sole_forza"], v["sole_colore"], v["guadagno"])


if __name__ == "__main__":
    main()
