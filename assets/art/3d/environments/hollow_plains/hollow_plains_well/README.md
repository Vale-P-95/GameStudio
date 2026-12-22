# Pozzo di pietra con argano (`hollow_plains_well`): elemento ripetibile di Hollow Plains (22/12/2026)

Dalla tavola `assets/art/concept/environments/hollow-plains-elementi-ripetibili-sheet.jpg` (riquadro 0.56,0.355,0.716,0.66 in frazioni).
Base Higgsfield Hunyuan 3.1 (500k facce, PBR) da una vista (file `hf_…_fbb5d283-8c2a-48ba-9b78-e7ebdb909350.glb`, voce "Basi 3D elementi ripetibili Hollow Plains ed Eight Vales" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 1,7 m in cima all'argano, parapetto di 1,6 m di diametro; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 12.000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola: 4,6 prima, 0,9 dopo la correzione |

## Come è fatto

- Pipeline creature con `pipeline/hollow_plains_well.toml`, bake 4K sulla CPU.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile (palette `hollowplains`): `render/`.

Confronto con la tavola: `production/qa/evidence/environments/hollow-plains-eight-vales-elementi-2026-12-22.jpg`.

## Note

- Il secchio sta dentro la bocca del pozzo, appeso alla corda, e da fuori si vede poco: è così nella base.
