# Tepegöz: volto dalla base (D-051 + regola del 21/12/2026)

Tepegöz: gigante con un occhio solo dell'epica oghuz, 8 m.

| File | Cosa |
| --- | --- |
| `tepegoz.glb` | LOD0, 100000 tris, texture 4K (BC, N, R, AO) |
| `tepegoz_LOD1.glb`, `tepegoz_LOD2.glb` | 50% e 20% dei triangoli |
| `tepegoz.blend` | i tre LOD e il materiale |

## Come è fatto

1. Tavola multivista Seedream e base Hunyuan 3.1 Pro da quattro viste (job `3e8940ca`), prompt in
   `assets/ai-generated/prompts/creature-basilisco-haetae-squonk-sasabonsam-tepegoz-fedeli.md`.
2. Pipeline `tools/creature_pipeline/creature_pipeline.py --no-gpu` (cloud, Blender 5.3 headless), configurazione in
   `tools/creature_pipeline/examples/tepegoz/tepegoz.toml`: saldatura, decimazione, UV, cottura dalla base a 4096 con la testa a
   densità maggiore, materiale PBR, QA ed export Godot PASS sui tre LOD.
3. **Volto dalla base** (skill `fedelta-riferimento` passo 5): nessuna proiezione del concept, nessuna ridipintura,
   occhi dipinti della base. Primo piano del volto del LOD0 in quattro viste:
   `production/qa/evidence/creature-pipeline/cinque-creature-volto-base/tepegoz-volto.jpg`.

## Da fare

- Render di controllo e in stile C, con il contorno escluso dal viso come sull'Homo salvadego v2, e scatti in gioco: sul PC
  (il cloud non ha EGL).
- Orientamento forzato a `facing = "-Y"`: il rilevamento automatico lo girava di 90°.
