# Tronco di deriva di Stillmere (`stillmere_driftwood`): elemento ripetibile (21/12/2026)

Dalla tavola `assets/art/concept/environments/stillmere-elementi-ripetibili-sheet.jpg` (riquadro 0.022,0.743,0.263,0.922).
Base Hunyuan 3.0 da una vista (job c464c701-5685-4123-9e6a-7533a8057e2a, già pagata). Il file scaricato con estensione
.glb era in realtà uno zip con OBJ, MTL e texture: è stato aperto e convertito in GLB prima della pipeline.

| | |
|---|---|
| Misure | alto 0,6 m, lungo circa 2,9 m; scala reale, origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 6.000 / 1.800 / 600 triangoli, texture 4K / 2K / 1K dentro i GLB |
| Colore | ΔE00 della sagoma sulla tavola: 7,0 prima, 0,4 dopo (`colore_dal_concept.py`, due passate) |
| Export | QA profilo game e check export PASS |

Render in stile C con il contorno seppia sottile in `render/`; confronto in
`production/qa/evidence/environments/stillmere-tronco-deriva-2026-12-21.jpg`.
