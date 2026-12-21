# Cedro maturo (`cedar_mature`): albero ripetibile (21/12/2026)

Cedro del bosco, ripetuto in scatter, dalla tavola `assets/art/concept/environments/cedar-deep-elementi-ripetibili-sheet.jpg`.
La base è una Hunyuan 3.0 (job 5c4ecf00-0898-4b41-ba0f-229501305681); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | alto 27,1 m, chioma 18 m; scala reale, origine alla base del tronco (z = 0) |
| LOD0 / LOD1 / LOD2 | 1.500 / 416 / 102 triangoli |
| Materiale | uno solo; texture 4K (BC, N, R, AO) |
| Export | check export e QA (profilo game) PASS sui tre LOD |

## Come è fatto

1. Pipeline creature con `pipeline/cedar_mature.toml`, target 1.500 tris.
2. `scripts/ombre_viola_in_verde.py`: la tavola dipinge in blu-viola le ombre sotto i rami, e Hunyuan le aveva cotte
   come macchie viola sugli aghi. Quei texel tornano al verde scuro: in gioco l'ombra la fa la luce.
3. Colore: `tools/environment/colore_dal_concept.py`, in due passate, la seconda con `--forza 1 --forza-l 0.8`. Sono
   correzioni uniformi su tutta la texture. ΔE00 della sagoma: 6,7 prima, 5,0 dopo.
4. `scripts/lod_decimati.py`: i LOD della pipeline erano rimasti a 1.288 triangoli. La chioma a lamelle è piena di
   piccole maniglie, e il Decimate non scende sotto quella soglia.
   - **LOD1:** Remesh voxel da 0,35 m e Decimate a 416 tris. Le UV si riportano dal LOD0 con Data Transfer. Il tronco
     sottile si perdeva, quindi si aggiunge un fusto.
   - **LOD2:** tre palchi di coni, con i raggi misurati sul LOD0, più il tronco. Le UV si riportano dal LOD0 nello
     stesso modo. La sagoma resta leggibile da lontano.
5. `scripts/appoggia_a_terra.py --modo trasla`: tutti i LOD stavano 0,1 m sopra lo zero.
6. Render in stile C con il contorno seppia #4A3021 sottile: `render/`.

Confronto con la tavola: `production/qa/evidence/environments/alberi-ripetibili-2026-12-21.jpg`.

## Scostamenti onesti

- **ΔE00 5,0:** il verde resta più saturo e più scuro della tavola. Portarlo più in basso con una correzione uniforme
  sbiadirebbe il tronco rosso.
- **Sagoma:** è più stretta di quella della tavola (Hunyuan ha fatto i rami corti). Le lamelle della chioma sono
  piatte e da vicino si vede il taglio netto.
- **UV dei LOD1 e LOD2:** il QA segnala che sono sovrapposte quasi al 100%. Sono riportate dal LOD0 e non servono per
  il bake.
