# Carro di legno con ruote a raggi (`hollow_plains_cart`): elemento ripetibile di Hollow Plains (22/12/2026)

Dalla tavola `assets/art/concept/environments/hollow-plains-elementi-ripetibili-sheet.jpg` (riquadro 0.262,0.373,0.503,0.657 in frazioni).
Base Higgsfield Hunyuan 3.1 (500k facce, PBR) da una vista (file `hf_…_d21e337d-5b4b-496d-9b2a-cc7a24573d31.glb`, voce "Basi 3D elementi ripetibili Hollow Plains ed Eight Vales" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 1,2 m di altezza, circa 3 m di lunghezza con le stanghe; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 12.000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola: 6,7 prima, 2,4 dopo la correzione |

## Come è fatto

- Pipeline creature con `pipeline/hollow_plains_cart.toml`, bake 4K sulla CPU.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile (palette `hollowplains`): `render/`.

Confronto con la tavola: `production/qa/evidence/environments/hollow-plains-eight-vales-elementi-2026-12-22.jpg`.

## Note

- Nella tavola il carro è pieno di paglia; nella base il cassone è vuoto. La paglia si può aggiungere in gioco come prop separato.
