# Portale torii di legno (`eight_vales_torii`): elemento ripetibile di Eight Vales (22/12/2026)

Dalla tavola `assets/art/concept/environments/eight-vales-elementi-ripetibili-sheet.jpg` (riquadro 0.528,0.406,0.70,0.685 in frazioni).
Base Higgsfield Hunyuan 3.1 (500k facce, PBR) da una vista (file `hf_…_29a2cdeb-74b2-40a7-a472-00509328f075.glb`, voce "Basi 3D elementi ripetibili Hollow Plains ed Eight Vales" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 4 m di altezza, circa 5 m di larghezza; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 8.000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola: 6,2 prima, 0,4 dopo la correzione |

## Come è fatto

- Pipeline creature con `pipeline/eight_vales_torii.toml`, bake 4K sulla CPU.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile (palette `eightvales`): `render/`.

Confronto con la tavola: `production/qa/evidence/environments/hollow-plains-eight-vales-elementi-2026-12-22.jpg`.

## Note

- Di profilo, con la luce dello stile C, i pilastri in ombra vengono quasi neri; con la luce del confronto il retro è bruno come davanti.
