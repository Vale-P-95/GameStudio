# Massi muschiosi (gruppo) (`cedar_deep_boulders`): elemento ripetibile di Cedar Deep (21/12/2026)

Dalla tavola `assets/art/concept/environments/cedar-deep-elementi-ripetibili-sheet.jpg` (riquadro 0.772,0.485,0.978,0.695 in frazioni).
Base Hunyuan 3.0 da una vista (job b6c1e6f5…, voce "Basi 3D elementi ripetibili" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 1,6 m; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 6000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola dopo la correzione: 1,4 |

## Come è fatto

- Pipeline creature con `pipeline/cedar_deep_boulders.toml`, bake 4K sulla CPU.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- `scripts/isole_a_terra.py`: il masso piccolo galleggiava di 1,8 cm, ora poggia a terra.
- `scripts/ombre_viola.py`: la tavola dipinge in viola le ombre sotto i massi e la base le aveva cotte nella texture; quei texel prendono la tinta della pietra, con la loro luminosità. In gioco l'ombra la fa la luce.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile: `render/`.

Confronto con la tavola: `production/qa/evidence/environments/cedar-deep-elementi-2026-12-21.jpg`.
