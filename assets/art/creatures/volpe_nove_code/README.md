# Volpe a nove code (Cedar Deep)

Spirito volpe, 0,55 m al garrese, nove code a ventaglio, perla al collo. Modello statico del 22/12/2026.

| File | Cosa |
| --- | --- |
| `volpe_nove_code.glb` | LOD0, 93.092 tris con gli occhi, texture 4K |
| `volpe_nove_code_LOD1.glb`, `volpe_nove_code_LOD2.glb` | 48.274 e 21.382 tris, texture 2K e 1K, occhi compresi |
| `volpe_nove_code.blend` | i tre LOD e gli occhi, con i percorsi delle texture relativi |
| `textures/` | colore, normal, roughness, AO e `T_VolpeNoveCode_Occhi.png` |
| `scripts/` | posizione, forma e colori degli occhi (`occhi.json`) e ritocchi della texture |

## Come è fatto

1. **Tavola** Seedream 5.5 4K a quattro viste e **base** Hunyuan 3.1 Pro da quattro viste. Prompt e job in `assets/ai-generated/prompts/creature-mapinguari-volpe-hodag-orochi-2026-12-22.md`.
2. **Pipeline** `tools/creature_pipeline/examples/volpe_nove_code/volpe_nove_code.toml`, UV `xatlas`, bake 4K.
3. **Colore:** `scripts/volpe_orecchie.py` rende continuo il bordo scuro delle orecchie, `scripts/volpe_code.py` toglie le righe ruggine sui bordi delle code.
4. **Occhi** separati con `occhi_calotta.py`; `tools/creature_pipeline/orlo_occhio.py` trasforma i resti dell'occhio dipinto sulla base nella rima della palpebra.
5. **Controlli:** export PASS sui tre LOD, primi piani confrontati con la tavola in
   `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/volpe_nove_code_confronto.jpg`.

## Scostamenti dal concept

- La rima scura attorno agli occhi è più larga di quella della tavola.
- Scheletro e clip da fare: le nove code sono separate dalla punta fino al ciuffo alla base, quindi possono muoversi una per una.
