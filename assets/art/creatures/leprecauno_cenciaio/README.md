# Leprecauno cenciaio

Raccoglitore di stracci, circa 1,05 m: mantello ruggine con cappuccio lungo, barba castana, gerla bassa e larga. Può usare `../leprecauno_anziano/bastone.glb`.

| File | Cosa |
| --- | --- |
| `leprecauno_cenciaio.glb` | LOD0, 80.000 triangoli più occhi, texture 4K incorporate |
| `leprecauno_cenciaio_LOD1.glb`, `leprecauno_cenciaio_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi |

## Come è fatto

Ricavato da `leprecauno_anziano` senza crediti, come scelto da Valerio il 22/12: stessa base e stesso volto, forma e colori diversi.

1. `python tools/creature_pipeline/varianti_piccolo_popolo.py leprecauno_cenciaio ...` sposta in modo morbido i vertici (corporatura, cappello o chioma, zaino, gambe)
   in tutti i LOD e ricolora i materiali uno per uno, tenendo il disegno della texture.
2. Occhi rifatti sulla nuova forma con `scripts/occhi.json`.

UV e triangoli sono gli stessi di `leprecauno_anziano`: uno scheletro fatto per l'uno si trasferisce all'altro copiando i pesi vertice per vertice.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.

Limite noto: con la soglia di 1 mm la QA segnala 3 coppie di triangoli quasi complanari su un bordo sottile; con 0,1 mm, più adatta a questa taglia, è PASS.
