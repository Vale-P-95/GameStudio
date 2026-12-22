# Albero di spine contorto (`hollow_plains_thorn_tree`): elemento ripetibile di Hollow Plains (22/12/2026)

Dalla tavola `assets/art/concept/environments/hollow-plains-elementi-ripetibili-sheet.jpg` (riquadro 0.29,0.64,0.47,0.99 in frazioni).
Base Higgsfield Hunyuan 3.1 (500k facce, PBR) da una vista (file `hf_…_6919f914-319d-45f8-8e57-6c713dd28b83.glb`, voce "Basi 3D elementi ripetibili Hollow Plains ed Eight Vales" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 3,5 m; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 12.978 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola: 5,9 prima, 1,6 dopo la correzione |

## Come è fatto

- Pipeline creature con `pipeline/hollow_plains_thorn_tree.toml`, bake 4K sulla CPU.
- `scripts/togli_pallido.py`: la base aveva cotto l'ombra della tavola come una lastra chiara a terra attorno alle radici. Tolte le facce vicino a terra (sotto 0,3 m) con base color chiaro e poco saturo: 2627 facce a LOD0.
- `scripts/isole_a_terra.py`: tolta una foglia staccata a mezz'aria e i frammenti rimasti dalla lastra; le radici staccate scendono a z = 0.
- `scripts/ombre_viola.py`: le ombre viola cotte tornano alla tinta del legno, con la loro luminosità.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile (palette `hollowplains`): `render/`.

Confronto con la tavola: `production/qa/evidence/environments/hollow-plains-eight-vales-elementi-2026-12-22.jpg`.

## Note

- Tolta la lastra, la base del tronco resta aperta sotto: da terra non si vede.
