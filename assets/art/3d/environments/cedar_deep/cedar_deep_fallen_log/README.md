# Tronco caduto con funghi (`cedar_deep_fallen_log`): elemento ripetibile di Cedar Deep (21/12/2026)

Dalla tavola `assets/art/concept/environments/cedar-deep-elementi-ripetibili-sheet.jpg` (riquadro 0.207,0.485,0.488,0.752 in frazioni).
Base Hunyuan 3.0 da una vista (job 2ae1fd19…, voce "Basi 3D elementi ripetibili" in AI_ASSET_LOG); il GLB grezzo non è nel repo.

| | |
|---|---|
| Misure | 1,4 m di altezza, circa 5,7 m di lunghezza; scala reale (1 unità = 1 m), origine a terra (z = 0) |
| LOD0 / LOD1 / LOD2 | 10000 triangoli a LOD0, LOD1 al 30%, LOD2 al 10%; texture 4K / 2K / 1K dentro i GLB |
| Materiale | uno solo (base color, normal, roughness, AO cotti dalla base) |
| Colore | ΔE00 della sagoma rispetto alla tavola dopo la correzione: 2,3 |

## Come è fatto

- Pipeline creature con `pipeline/cedar_deep_fallen_log.toml`, bake 4K sulla CPU.
- Colore: `tools/environment/colore_dal_concept.py` in due passate (`--forza 1 --forza-l 0.8`), correzione uniforme.
- `scripts/isole_a_terra.py`: i pezzi staccati della base (felci, foglie, un ramo di rovo) restano se toccano il tronco, scendono a terra se galleggiavano di qualche centimetro, si tolgono se sono lontani o a mezz'aria. Il QA segnala ancora come staccati i funghi e il muschio appoggiati sul tronco (a meno di 2 cm): sono voluti.
- LOD1 e LOD2 esportati con le texture ridotte a 2K e 1K; niente .blend né PNG separati (regola "solo file finali").
- Render in stile C con il contorno seppia sottile: `render/`.

Confronto con la tavola: `production/qa/evidence/environments/cedar-deep-elementi-2026-12-21.jpg`.
