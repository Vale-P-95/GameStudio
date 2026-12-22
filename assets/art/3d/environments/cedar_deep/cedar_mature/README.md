# Cedro maturo (`cedar_mature`): albero ripetibile di Cedar Deep, v2 (21/12/2026)

Cedro del bosco, ripetuto in scatter. Sostituisce la prima versione (base Hunyuan 3.0 da una sola vista, chioma stretta
a lamelle piatte), che non era stata unita.

| | |
|---|---|
| Fonte | tavola ortografica a 4 viste `muse_image_2_0` (job 1e5576e1-7ed0-494b-a205-26ddf62a0797), dal cedro maturo di `assets/art/concept/environments/cedar-deep-elementi-ripetibili-sheet.jpg` |
| Base 3D | Hunyuan 3.1 da 4 viste, PBR, 500.000 facce (job 2cc88459-5274-4333-aa99-2d62f4102276); GLB grezzo fuori dal repo |
| Misure | alto 18,0 m, chioma 8,4 m; scala reale (1 unità = 1 m), origine alla base del tronco (z = 0) |
| LOD0 / LOD1 / LOD2 | 24.000 / 7.200 / 1.778 triangoli, texture 4K / 2K / 2K (LOD2 con UV e texture proprie) incluse nel GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Export | export Godot e check_export PASS sui tre LOD; QA profilo game PASS |
| Colore | ΔE00 della sagoma rispetto alla vista frontale della tavola: 5,5 prima, 1,7 dopo |

Prompt completo: `assets/ai-generated/prompts/cedro-maturo-v2-2026-12-21.md`.

## Come è fatto

1. Tavola a 4 viste (fronte, sinistra, retro, destra) dello stesso albero, divisa in quattro immagini, una per vista.
2. Base Hunyuan 3.1 dalle quattro viste: la chioma ha i lobi a ventaglio della tavola su tutti i lati.
3. Pipeline creature con `pipeline/cedar_mature.toml`: 24.000 triangoli, perché a 8.000 i ventagli diventavano
   blocchi spigolosi; bake 4K dalla base.
4. Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1`, `--forza-l 0.9` poi `1`). È una
   correzione uniforme su tutta la texture, quindi non lascia bordi.
5. `scripts/lod2_remesh.py`: il Decimate della pipeline si fermava a circa 5.200 triangoli per il LOD2 (la chioma ha
   molte piccole maniglie). Il LOD2 passa per un Remesh voxel da 0,18 m e un Decimate a 1.800 triangoli; le UV si
   riportano dal LOD0 e la base torna a z = 0.
5b. `scripts/rebake_lod2.py` (22/12/2026): le UV riportate dal LOD0 sul remesh stiravano la texture a strisce, visibili da
   vicino nello scatter di Cedar Deep. Il LOD2 ha ora UV sue (smart project) e texture 2K cotte dal LOD0 (BC, R, AO per
   emissione, normal in tangente). Prima e dopo: `production/qa/evidence/environments/cedro-maturo-lod2-uv-2026-12-22.jpg`.
6. LOD1 esportato con le texture ridotte a 2K (il LOD2 ha le sue a 2K, vedi 5b) (regola "solo file finali su GitHub").
7. Render in stile C con il contorno seppia sottile #4A3021: `render/`.

Confronto con la tavola: `production/qa/evidence/environments/cedro-maturo-v2-confronto-2026-12-21.jpg`.

## Scostamenti onesti

- La chioma è un po' più stretta della tavola (8,4 m contro circa 9,5 m in proporzione).
- I ventagli di aghi sono masse lisce con il bordo smerlato: da molto vicino non si vedono aghi singoli, come nel concept.
- Il render di controllo automatico della pipeline (passo 10) si è fermato sulla macchina cloud; i render di controllo
  sono quelli in stile C di `render/`.
