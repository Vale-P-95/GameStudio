# Lanterna di pietra (`eight_vales_stone_lantern`): elemento ripetibile di Eight Vales (22/12/2026)

Dalla tavola `assets/art/concept/environments/eight-vales-elementi-ripetibili-sheet.jpg` (riquadro 0.309,0.39,0.447,0.69 in frazioni).
Base Higgsfield Hunyuan 3.1 (500k facce, PBR) da una vista (file `hf_…_2da15ab5-364c-4bb3-ace3-f8e4a4c2efc7.glb`, voce "Basi 3D elementi ripetibili Hollow Plains ed Eight Vales" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 1,5 m; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 8.000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola: 3,4 prima, 4,7 dopo la correzione |

## Come è fatto

- Pipeline creature con `pipeline/eight_vales_stone_lantern.toml`, bake 4K sulla CPU.
- `scripts/ombre_viola.py --a -100 --b -6`: la base aveva cotto in blu saturo i lati in ombra della tavola (13,8% dei texel). Quei texel prendono la tinta media della pietra, con la loro luminosità.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile (palette `eightvales`): `render/`.

Confronto con la tavola: `production/qa/evidence/environments/hollow-plains-eight-vales-elementi-2026-12-22.jpg`.

## Note

- Il ΔE00 sale da 3,4 a 4,7 dopo aver tolto il blu, perché la tavola stessa ha le ombre grigio-azzurre e la media si sposta: a occhio la pietra ora è grigia come nella tavola, prima era blu. La pietra resta un po' più calda della tavola.
