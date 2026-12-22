# Fata tonda della ninfea

Fata robusta, circa 34 cm: foglia rossastra che ricade ai bordi, vestito più stretto di petali bianchi e rosa, occhi lilla, ali lunghe.

| File | Cosa |
| --- | --- |
| `fata_tonda_ninfea.glb` | LOD0, 60.000 triangoli più occhi e quattro ali, texture 4K incorporate |
| `fata_tonda_ninfea_LOD1.glb`, `fata_tonda_ninfea_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi e ali |

## Come è fatto

Ricavato da `fata_tonda` senza crediti, come scelto da Valerio il 22/12: stessa base e stesso volto, forma e colori diversi.

1. `python tools/creature_pipeline/varianti_piccolo_popolo.py fata_tonda_ninfea ...` sposta in modo morbido i vertici (corporatura, cappello o chioma, zaino, gambe)
   in tutti i LOD e ricolora i materiali uno per uno, tenendo il disegno della texture.
2. Occhi e ali rifatti sulla nuova forma con `scripts/occhi.json` e `scripts/ali.json`.

UV e triangoli sono gli stessi di `fata_tonda`: uno scheletro fatto per l'uno si trasferisce all'altro copiando i pesi vertice per vertice.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.
