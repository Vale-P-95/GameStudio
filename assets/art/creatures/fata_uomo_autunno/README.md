# Fata uomo d'autunno

Uomo delle canne in autunno, circa 40 cm: chioma rossa bassa e larga, foglie ocra, fascia crema, occhi ambra e ali più larghe.

| File | Cosa |
| --- | --- |
| `fata_uomo_autunno.glb` | LOD0, 60.000 triangoli più occhi e quattro ali, texture 4K incorporate |
| `fata_uomo_autunno_LOD1.glb`, `fata_uomo_autunno_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi e ali |

## Come è fatto

Ricavato da `fata_uomo` senza crediti, come scelto da Valerio il 22/12: stessa base e stesso volto, forma e colori diversi.

1. `python tools/creature_pipeline/varianti_piccolo_popolo.py fata_uomo_autunno ...` sposta in modo morbido i vertici (corporatura, cappello o chioma, zaino, gambe)
   in tutti i LOD e ricolora i materiali uno per uno, tenendo il disegno della texture.
2. Occhi e ali rifatti sulla nuova forma con `scripts/occhi.json` e `scripts/ali.json`.

UV e triangoli sono gli stessi di `fata_uomo`: uno scheletro fatto per l'uno si trasferisce all'altro copiando i pesi vertice per vertice.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.
