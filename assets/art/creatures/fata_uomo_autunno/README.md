# Fata uomo d'autunno

Uomo delle canne in autunno, circa 40 cm più le corna: due rami con foglie d'acero e bacche rosse, chioma rossa bassa e larga, tunica ocra fino al ginocchio, ali larghe in punta come i semi d'acero.

| File | Cosa |
| --- | --- |
| `fata_uomo_autunno.glb` | LOD0, 60.000 triangoli più occhi e quattro ali, più gli accessori, texture 4K incorporate |
| `fata_uomo_autunno_LOD1.glb`, `fata_uomo_autunno_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `fata_uomo_autunno_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point, Dance), texture 4K in JPEG |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi e ali |

## Come è fatto

Ricavato da `fata_uomo` senza crediti, come scelto da Valerio il 22/12: stessa base, ma volto, postura, vestiti, accessori e colori diversi. Si riconosce anche dalla sola sagoma.

1. `python tools/creature_pipeline/varianti_piccolo_popolo.py fata_uomo_autunno ...` sposta in modo morbido i vertici (volto, postura, corporatura, barba e vestiti)
   in tutti i LOD e ricolora i materiali uno per uno, tenendo il disegno della texture.
2. Occhi e ali rifatti sulla nuova forma con `scripts/occhi.json` e `scripts/ali.json`.
3. Accessori propri costruiti in Blender con `tools/creature_pipeline/blender/accessori_piccolo_popolo.py`: i due rami con foglie e bacche. Sono un oggetto a parte, `fata_uomo_autunno_Accessori`,
   agganciato al corpo e con il suo atlante a 2K. Il riferimento delle misure è `scripts/forma_riferimento.json`.

UV e triangoli sono gli stessi di `fata_uomo`: uno scheletro fatto per l'uno si trasferisce all'altro copiando i pesi vertice per vertice.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.

QA (`blender-asset-qa`, profilo game, soglia 0,1 mm adatta a questa taglia): corpo PASS. Gli accessori sono pezzi accostati e in parte infilati l'uno
nell'altro (petali, foglie, corde, monete), con UV condivise tra i pezzi uguali: le segnalazioni di sovrapposizione su `fata_uomo_autunno_Accessori` sono volute.
