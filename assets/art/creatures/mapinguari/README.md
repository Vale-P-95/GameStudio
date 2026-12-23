# Mapinguari (Cedar Deep)

Gigante peloso amazzonico, 4 m, un occhio solo, bocca verticale dal naso alla pancia, zoccoli rivolti all'indietro. Modello statico del 22/12/2026.

| File | Cosa |
| --- | --- |
| `mapinguari.glb` | LOD0, 90.966 tris con gli occhi, texture 4K |
| `mapinguari_LOD1.glb`, `mapinguari_LOD2.glb` | 46.346 e 19.574 tris, texture 2K e 1K, occhi compresi |
| `scripts/` | posizione, forma e colori degli occhi (`occhi.json`) e ritocchi della texture |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/mapinguari/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

## Come è fatto

1. **Tavola** Seedream 5.5 4K a quattro viste e **base** Hunyuan 3.1 Pro da quattro viste. Prompt e job in `assets/ai-generated/prompts/creature-mapinguari-volpe-hodag-orochi-2026-12-22.md`.
2. **Pipeline** `tools/creature_pipeline/examples/mapinguari/mapinguari.toml`, UV `xatlas`, bake 4K.
3. **Occhio** separato con `occhi_calotta.py`: iride ambra, pupilla, riflessi e palpebra; pelle attorno ripulita con `palpebre.py`.
4. **Denti:** `scripts/mapinguari_denti.py` riconosce i 18 denti dalla forma e dà a ognuno un avorio continuo, scuro alla radice.
5. **Controlli:** export PASS sui tre LOD, fronte, profilo e primi piani confrontati a parità di vista con la tavola in
   `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/mapinguari_confronto.jpg`.

## Scostamenti dal concept

- Il muschio copre una parte più larga delle spalle.

## Gola, scheletro e animazioni (23/12/2026)

`mapinguari_rigged.glb` è il modello di gioco. Si rifà così, con una cartella di lavoro `W` e nessun credito:

```bash
S=assets/art/creatures/mapinguari/scripts; T=tools/creature_pipeline
blender -b -P $S/gola.py -- assets/art/creatures/mapinguari/mapinguari.glb $W/gola.blend  # bocca verticale scavata fino in gola, carne dipinta, lingua lunga
blender -b -P $T/blender/rig_piccolo_popolo.py -- $W/gola.blend $T/examples/mapinguari/mapinguari_rig.json $W/r.blend
python $T/clip_mapinguari.py $W/r_pesi.npz wren.npz $W/clip.npz
blender -b -P $T/blender/clip_scrivi.py -- $W/r.blend $W/clip.npz $W/anim.blend $W/e.glb 1
python $T/texture_per_godot.py $W/e.glb assets/art/creatures/mapinguari/mapinguari_rigged.glb
```

- **Labbra**: quattro ossa (`lip_up`, `lip_low`, destra e sinistra) aprono la bocca di lato; la lingua ha quattro ossa; l'occhio ha il suo (`eye.R`).
- **Osso `prop`**: nella mano destra, porta il ramo del colpo `mp_palm_swing`.
- **Clip**: Idle, Walk (1,24 m/s), Run sulle nocche (4,9 m/s), TiredIdle, TiredWalk, Roar, Hit, Stagger (3,5 s), Yield e una per attacco, lunga quanto il suo file.
- In gioco: `src/gameplay/creatures/mapinguari/`, regole in `design/mechanics/incontri-comuni.md`, sezione 6.
