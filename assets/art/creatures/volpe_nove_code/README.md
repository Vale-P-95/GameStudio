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
3. **Colore:** `scripts/volpe_orecchie.py` rende continuo il bordo scuro delle orecchie, `scripts/volpe_code.py` toglie le righe ruggine sui bordi delle code,
   `scripts/volpe_colori.py` porta il mantello al rosso mattone della tavola, pulisce i bianchi e rinforza le ciocche; `tools/creature_pipeline/tasselli.py` toglie i tasselli di tono diverso.
4. **Occhi** separati con `occhi_calotta.py`, taglio obliquo e socchiuso, pupilla verticale; pelle attorno e rima della palpebra rifatte con `palpebre.py`.
5. **Controlli:** export PASS sui tre LOD, fronte, profilo e primi piani confrontati con la tavola a parità di vista in
   `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/volpe_nove_code_confronto.jpg`.

## Scostamenti dal concept

- Di profilo il ventaglio delle code è più stretto e la perla è più piccola che nella tavola.
- Nei render il contorno è 1,6 mm (`--hull 0.0016`): la misura automatica conta anche le code e lo farebbe troppo spesso.
- Scheletro e clip da fare: le nove code sono separate dalla punta fino al ciuffo alla base, quindi possono muoversi una per una.
