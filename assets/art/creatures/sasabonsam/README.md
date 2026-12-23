# Sasabonsam: volto dalla base (D-051 + regola del 21/12/2026)

Sasabonsam: mostro akan delle cime dei cedri, 5,5 m in piedi.

| File | Cosa |
| --- | --- |
| `sasabonsam.glb` | LOD0, 100000 tris, texture 4K (BC, N, R, AO) |
| `sasabonsam_LOD1.glb`, `sasabonsam_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `sasabonsam_rigged.glb` | LOD0 con scheletro (43 ossa) e 15 clip a 60 fps, texture 4K: è quello del gioco |

Il `.blend` e i PNG separati delle texture restano sul disco di lavoro (regola "Cosa va su GitHub" in
`.claude/skills/fedelta-riferimento/SKILL.md`): le texture sono già incorporate nei GLB, il `.blend` si rigenera con la
pipeline dal toml in `tools/creature_pipeline/examples/sasabonsam/`. La prima versione con quei file è nel commit `6f11d2e`.

## Come è fatto

1. Tavola multivista Seedream e base Hunyuan 3.1 Pro da quattro viste (job `68aad48d`), prompt in
   `assets/ai-generated/prompts/creature-basilisco-haetae-squonk-sasabonsam-tepegoz-fedeli.md`.
2. Pipeline `tools/creature_pipeline/creature_pipeline.py --no-gpu` (cloud, Blender 5.3 headless), configurazione in
   `tools/creature_pipeline/examples/sasabonsam/sasabonsam.toml`: saldatura, decimazione, UV, cottura dalla base a 4096 con la testa a
   densità maggiore, materiale PBR, QA ed export Godot PASS sui tre LOD.
3. **Volto dalla base** (skill `fedelta-riferimento` passo 5): nessuna proiezione del concept, nessuna ridipintura,
   occhi dipinti della base. Primo piano del volto del LOD0 in quattro viste:
   `production/qa/evidence/creature-pipeline/cinque-creature-volto-base/sasabonsam-volto.jpg`.

## Scheletro e animazioni (23/12/2026)

- `tools/creature_pipeline/blender/rig_sasabonsam.py` con i giunti di `examples/sasabonsam/sasabonsam_rig.json`: dita, pollici e tre uncini per piede con ossa proprie,
  volto rigido sulla testa (nessuna deformazione degli occhi o della bocca), osso `perch` per il ramo che si piega.
- `tools/creature_pipeline/clip_sasabonsam.py` scrive le clip con cadute a gravità vera, gambe a pendolo e ramo a molla; `blender/clip_scrivi.py` le mette nel GLB.
- Sul ramo: PerchIdle, Ambush, AmbushIdle, PerchHit, s_grab (contatto a 1,10 s), s_dive (1,86 s), Descend, Climb, Fall. A terra: Idle, Walk (1,86 m/s), Hit, TiredIdle, TiredWalk (0,70 m/s), Yield.
- In gioco: `src/gameplay/creatures/sasabonsam/` (attesa, agguato entro 22 m, testa che segue Wren, ramo che si piega).

## Da fare

- Lo scontro vero: danni, parti rompibili, ramo che si spezza, e la posa appesa ai ganci a fine scontro (nota del livello, C07f).

- Render di controllo e in stile C, con il contorno escluso dal viso come sull'Homo salvadego v2, e scatti in gioco: sul PC
  (il cloud non ha EGL).
- Orientamento forzato a `facing = "-Y"`: il rilevamento automatico lo girava di 90°.
