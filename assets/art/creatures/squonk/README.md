# Squonk: volto dalla base (D-051 + regola del 21/12/2026)

Squonk: piccolo quadrupede piangente di Cedar Deep, circa 0,5 m.

| File | Cosa |
| --- | --- |
| `squonk.glb` | LOD0, 80000 tris, texture 4K (BC, N, R, AO) |
| `squonk_rigged.glb` | modello di gioco (22/12): volto rifatto, scheletro, sette animazioni a 60 fps, texture 4K |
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

## Volto e scheletro (22/12/2026)

La base aveva occhi dipinti e due filamenti solidi bianchi al posto delle lacrime. In `squonk_rigged.glb`:

- **occhi** veri dentro orbite svuotate: iride, pupilla, riflesso e umidità sul bordo; **palpebre** e sopracciglia si muovono;
- **lacrime** come velo d'acqua a parte, animato dallo shader `src/gameplay/creatures/squonk/squonk_tears.gdshader`;
- pelle ripulita dove c'erano i filamenti, setole rade sulla schiena, contorno seppia sottile (0,3% dell'altezza), escluso dal volto;
- **scheletro** a quattro zampe con orecchie, mento e pancia molle che seguono in ritardo; clip `Idle`, `Weep`, `Walk`, `Run`, `Notice`,
  `Tremble`, `Melt`.

Si rifà così, con una cartella di lavoro `W` (nessun credito, circa cinque minuti):

```bash
S=assets/art/creatures/squonk/scripts; T=tools/creature_pipeline
blender -b -P $S/03_base.py -- $W && blender -b -P $S/04_orbita.py -- $W && blender -b -P $S/05_occhi_palpebre_lacrime.py -- $W
python $S/06_colore.py $W
blender -b $W/corpo.blend -P $S/07_rig.py -- $T/examples/squonk/squonk_rig.toml $W/occhi.json $W/rig.blend
blender -b $W/rig.blend -P $T/animazione/esporta_clip.py -- --npz $W/rig.npz --modulo clip_squonk \
  --config $T/examples/squonk/squonk_rig.toml --out $W/clip.blend
blender -b $W/clip.blend -P $S/08_gioco.py -- $W $W/gioco.glb
python $T/texture_per_godot.py $W/gioco.glb assets/art/creatures/squonk/squonk_rigged.glb
```

I passi `01_lacrime_piatte.py` e `02_separa_facce_coplanari.py` erano della versione precedente e non servono più.
Comportamento in gioco: `design/mechanics/incontri-cedar-deep.md`, sezione 3.
