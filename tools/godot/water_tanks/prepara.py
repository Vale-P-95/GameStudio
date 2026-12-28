"""Prepara le vasche di prova dell'acqua: scarica i cieli, misura sole e luna, calcola le onde.

    python3 tools/godot/water_tanks/prepara.py

Scrive in `cieli/` (fuori da git) i cieli a 2K di Poly Haven, CC0, e `vasche.json` con la luce di
ognuno; accanto a questo file `vasca_mare.bin`, la mappa delle onde della vasca, fatta con lo stesso
calcolo del porto (tools/blender/narrows_porto/mare.py). Servono numpy, scipy e opencv.
"""

import json
import math
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

QUI = Path(__file__).resolve().parent
CIELI = QUI / "cieli"
sys.path.insert(0, str(QUI.parents[1] / "blender/narrows_porto"))
import mare  # serve la cartella aggiunta sopra

FONTE = "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/%s_2k.hdr"
LATO = 64  # caselle da un metro
PELO = 0.0  # quota dell'acqua (m)
# La vasca (m), come in water_tank.gd: lunga in x, le onde entrano da ovest
OVEST, EST, NORD, SUD = -24.0, 14.0, -6.0, 6.0
FONDO, RAMPA = -2.4, -2.0
CIMA = 0.6
SOLE = 14.0  # quante volte il chiaro medio: sopra, la foto e' sole e lo fa una luce a parte


def luce(voce):
    """Direzione, forza e colore del sole (o della luna) nella foto, e il guadagno di esposizione."""
    file = CIELI / f"{voce['cielo']}.hdr"
    if not file.exists():
        richiesta = urllib.request.Request(FONTE % voce["cielo"], headers={"User-Agent": "water-tanks/1.0"})
        file.write_bytes(urllib.request.urlopen(richiesta).read())
    foto = cv2.imread(str(file), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float64)
    alto, largo = foto.shape[:2]
    chiaro = foto @ [0.2126, 0.7152, 0.0722]
    fascia = chiaro[int(alto * 0.35) : int(alto * 0.65)]
    guadagno = voce["chiaro"] / math.exp(np.log(fascia + 1e-6).mean())
    tetto = SOLE * voce["chiaro"] / guadagno
    v = (np.arange(alto) + 0.5) / alto * math.pi
    passo = (np.sin(v) * (math.pi / alto) * (2 * math.pi / largo))[:, None]
    # la luce sta nel cerchio di 6 gradi attorno al punto piu' chiaro del cielo
    cielo = cv2.GaussianBlur(chiaro[: alto // 2], (0, 0), 3)
    j, i = np.unravel_index(cielo.argmax(), cielo.shape)
    uu, vv = np.meshgrid((np.arange(largo) + 0.5) / largo * 2 * math.pi, v)
    verso = np.stack([np.sin(vv) * np.sin(uu), np.cos(vv), -np.sin(vv) * np.cos(uu)], -1)
    vicino = verso @ verso[j, i] > math.cos(math.radians(6))
    oltre = np.maximum(foto - tetto * foto / np.maximum(chiaro, 1e-9)[..., None], 0) * vicino[..., None]
    lux = (oltre * passo[..., None]).sum((0, 1)) * guadagno / math.pi
    forza = float(lux @ [0.2126, 0.7152, 0.0722])
    if not voce.get("sole", True):
        forza = 0.0
    colore = lux / lux.max() if forza > 1e-4 else np.ones(3)
    return dict(
        voce,
        guadagno=round(guadagno, 5),
        tetto=round(SOLE * voce["chiaro"], 3),
        sole_colonna=round((i + 0.5) / largo, 4),
        sole_gradi=round(90 - math.degrees(v[j]), 1),
        sole_forza=round(forza, 3),
        sole_colore=[round(float(c), 3) for c in colore],
    )


PALI = [(-19.0, 2.6, 0.18), (-15.5, 2.6, 0.18), (-12.0, 2.6, 0.18), (-8.5, 2.6, 0.18), (-16.5, NORD + 0.35, 0.18)]


def fondale(x, _z):
    salita = np.clip((x - RAMPA) / (EST - RAMPA), 0, 1)
    return FONDO + (CIMA - FONDO) * salita


def onde():
    mare.LATO, mare.ANGOLO = LATO, (-32.0, -32.0)
    x, z = mare.griglia()
    fondo = fondale(x, z)
    pieno = (z < NORD) | (z > SUD) | (x > EST)
    prof = PELO - fondo
    c, cg = mare.velocita(prof)
    t, ordine = mare.arrivo(c, pieno, x, z)
    e = mare.energia(t, ordine, cg)
    alto = np.sqrt(np.maximum(e, 0) / np.maximum(cg, 0.3))
    buono = np.isfinite(t)
    spinta = 0.22 * alto / np.maximum(mare.ROTTURA * np.maximum(prof, 0.0), 0.02)
    rotta = np.clip((spinta - 0.75) / 0.5, 0, 1) * np.clip(alto / 0.5, 0, 1)
    sponda = mare.ndimage.distance_transform_edt(~pieno) < 1.6
    rotta = np.maximum(rotta, sponda * 0.55 * np.clip(alto, 0, 1))
    riva = mare.RISALITA * np.sqrt(np.clip(e / cg[LATO // 2, 0], 0, 1))
    basso = np.minimum(alto, mare.ROTTURA * np.maximum(prof, 0) / 0.22)
    alto = np.where(prof < 0.8, np.maximum(basso, riva), alto)
    campi = [mare.riempi(np.where(buono, a, 0), buono) for a in (t, alto, rotta)] + [fondo]
    dati = np.stack(campi, -1)
    dati[..., 0] -= dati[..., 0].min()
    (QUI / "vasca_mare.bin").write_bytes(dati.astype("<f2").tobytes())
    (QUI / "vasca_sponde.bin").write_bytes(mare.sponde(ostacoli, 512, (-32.0, -32.0), 64.0, PALI))


def ostacoli(x, z):
    """Muri, gradini fuori dall'acqua e blocco, come in water_tank.gd. La rampa e' una riva."""
    muro = (z < NORD) | (z > SUD) | (x < -24.0)
    gradini = (x > -11.0) & (x < -9.25) & (z < NORD + 1.6)
    blocco = (x > -6.2) & (x < -4.6) & (z > -1.6) & (z < 0.0)
    return muro | gradini | blocco


def main():
    CIELI.mkdir(exist_ok=True)
    (CIELI / ".gdignore").touch()
    onde()
    vasche = [luce(v) for v in json.loads((QUI / "cieli.json").read_text())["vasche"]]
    (CIELI / "vasche.json").write_text(json.dumps(vasche, indent="\t", ensure_ascii=False) + "\n")
    for v in vasche:
        print(v["nome"], v["sole_colonna"], v["sole_gradi"], v["sole_forza"], v["sole_colore"], v["guadagno"])


if __name__ == "__main__":
    main()
