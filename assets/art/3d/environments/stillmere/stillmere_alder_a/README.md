# Ontano di Stillmere (`stillmere_alder_a`): albero ripetibile (21/12/2026)

Ontano della riva, ripetuto in scatter, dalla tavola `assets/art/concept/environments/stillmere-elementi-ripetibili-sheet.jpg`.
La base è una Hunyuan 3.0 (job 1378d24b-daf6-4d7e-8705-54a8d6250734); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | alto 9,0 m, chioma 6,1 m; scala reale (1 unità = 1 m), origine alla base del tronco (z = 0) |
| LOD0 / LOD1 / LOD2 | 1.500 / 600 / 198 triangoli |
| Materiale | uno solo; texture 4K (BC, N, R, AO) |
| Export | check export e QA (profilo game) PASS sui tre LOD |

## Come è fatto

1. Pipeline creature con `pipeline/stillmere_alder_a.toml` (target 1.500 tris, LOD 0,4 e 0,13).
2. Colore: `tools/environment/colore_dal_concept.py`, misurato sulla sagoma del render rispetto alla tavola. È una
   correzione uniforme su tutta la texture, quindi non lascia bordi. ΔE00 della sagoma dopo la correzione: 1,0.
3. `scripts/appoggia_a_terra.py`: i LOD decimati perdevano la punta delle radici e restavano sospesi (LOD1 a 0,16 m,
   LOD2 a 0,37 m). Lo script stira solo il fusto, sotto il 30% dell'altezza, fino a z = 0, e la chioma resta ferma.
4. Render in stile C con il contorno seppia #4A3021 sottile: `render/`.

Confronto con la tavola: `production/qa/evidence/environments/alberi-ripetibili-2026-12-21.jpg`.

## Scostamenti onesti

- La chioma ha meno lobi del disegno: con 1.500 triangoli la pipeline tiene le masse grandi.
- LOD2: la chioma è un blocco unico e il fusto si assottiglia in una punta. Va bene da lontano.
