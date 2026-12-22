# Leprecauno da fiera

Venditore da fiera, circa 1 m al cappello e 1,26 m con la tenda: una tenda a spicchi rossi e crema con le monete che pendono, montata sulla botte dietro il cilindro. Naso lungo, baffi a manubrio, busto dritto all'indietro, panciotto prugna.

| File | Cosa |
| --- | --- |
| `leprecauno_fiera.glb` | LOD0, 80.000 triangoli più occhi, più gli accessori, texture 4K incorporate |
| `leprecauno_fiera_LOD1.glb`, `leprecauno_fiera_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `leprecauno_fiera_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point), texture 4K in JPEG |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi |

## Come è fatto

Ricavato da `leprecauno_panciuto` senza crediti, come scelto da Valerio il 22/12: stessa base, ma volto, postura, vestiti, accessori e colori diversi. Si riconosce anche dalla sola sagoma.

1. `python tools/creature_pipeline/varianti_piccolo_popolo.py leprecauno_fiera ...` sposta in modo morbido i vertici (volto, postura, corporatura, barba e vestiti)
   in tutti i LOD e ricolora i materiali uno per uno, tenendo il disegno della texture.
2. Occhi rifatti sulla nuova forma con `scripts/occhi.json`.
3. Accessori propri costruiti in Blender con `tools/creature_pipeline/blender/accessori_piccolo_popolo.py`: la tenda da fiera con il palo e dieci monete, più i baffi a manubrio, modellati ciocca per ciocca (venti ciocche affusolate). Sono un oggetto a parte, `leprecauno_fiera_Accessori`,
   agganciato al corpo e con il suo atlante a 2K. Il riferimento delle misure è `scripts/forma_riferimento.json`.

UV e triangoli sono gli stessi di `leprecauno_panciuto`: uno scheletro fatto per l'uno si trasferisce all'altro copiando i pesi vertice per vertice.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.

QA (`blender-asset-qa`, profilo game, soglia 0,1 mm adatta a questa taglia): corpo PASS. Gli accessori sono pezzi accostati e in parte infilati l'uno
nell'altro (petali, foglie, corde, monete), con UV condivise tra i pezzi uguali: le segnalazioni di sovrapposizione su `leprecauno_fiera_Accessori` sono volute.
