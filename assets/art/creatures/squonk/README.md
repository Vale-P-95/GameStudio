# Squonk: volto dalla base (D-051 + regola del 21/12/2026)

Squonk: piccolo quadrupede piangente di Cedar Deep, circa 0,5 m.

| File | Cosa |
| --- | --- |
| `squonk.glb` | LOD0, 80000 tris, texture 4K (BC, N, R, AO) |
| `squonk_LOD1.glb`, `squonk_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |

Il `.blend` e i PNG separati delle texture restano sul disco di lavoro (regola "Cosa va su GitHub" in
`.claude/skills/fedelta-riferimento/SKILL.md`): le texture sono già incorporate nei GLB, il `.blend` si rigenera con la
pipeline dal toml in `tools/creature_pipeline/examples/squonk/`. La prima versione con quei file è nel commit `6f11d2e`.

## Come è fatto

1. Tavola multivista Seedream e base Hunyuan 3.1 Pro da quattro viste (job `a22c7917`), prompt in
   `assets/ai-generated/prompts/creature-basilisco-haetae-squonk-sasabonsam-tepegoz-fedeli.md`.
2. Pipeline `tools/creature_pipeline/creature_pipeline.py --no-gpu` (cloud, Blender 5.3 headless), configurazione in
   `tools/creature_pipeline/examples/squonk/squonk.toml`: saldatura, decimazione, UV, cottura dalla base a 4096 con la testa a
   densità maggiore, materiale PBR, QA ed export Godot PASS sui tre LOD.
3. **Volto dalla base** (skill `fedelta-riferimento` passo 5): nessuna proiezione del concept, nessuna ridipintura,
   occhi dipinti della base. Primo piano del volto del LOD0 in quattro viste:
   `production/qa/evidence/creature-pipeline/cinque-creature-volto-base/squonk-volto.jpg`.

## Da fare

- Render di controllo e in stile C, con il contorno escluso dal viso come sull'Homo salvadego v2, e scatti in gioco: sul PC
  (il cloud non ha EGL).
- Gli script della versione precedente (`scripts/01_lacrime_piatte.py`, `02_separa_facce_coplanari.py`) non sono stati rilanciati: le lacrime restano quelle della base.
