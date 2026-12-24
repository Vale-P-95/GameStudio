# Tarantasio (Stillmere, boss)

Drago di palude lungo e basso, 18 m in gioco: testa da coccodrillo a bocca aperta, barbigli gialli, spine sul dorso, coda dritta con pinna. Rifatto il 22/12/2026 su una base nuova: quella vecchia aveva la pelle liscia, la bocca chiusa e il collo troppo alto per il level design.

| File | Cosa |
| --- | --- |
| `tarantasio.glb` | LOD0, texture 4K |
| `tarantasio_LOD1.glb`, `tarantasio_LOD2.glb` | metà e un quinto dei triangoli, texture 2K e 1K, occhi compresi |
| `tarantasio_rigged.glb` | LOD0 con scheletro da 32 ossa (mandibola compresa) e le clip a 60 fps |
| `tarantasio_tired.glb` | solo scheletro, `TiredIdle` e `TiredWalk` |
| `scripts/` | squame e colori (`squame.py`), occhi (`occhi.json`) |

Il modello è lungo 19,4 m e alto 4,5 m; la scena di gioco lo scala a 0,93, cioè 18 m come da bestiario.
Sorgenti (`.blend`, tavola, base grezza, texture separate) in `/mnt/project-files/sorgenti-creature/tarantasio/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

## Come è fatto

1. **Tavola** Seedream 5.5 4K, **base** Hunyuan 3.1 da quattro viste. Prompt e job in `assets/ai-generated/prompts/creature-tarantasio-2026-12-22.md`.
2. **Pipeline** `tools/creature_pipeline/examples/tarantasio/tarantasio.toml`, bake 4K.
3. **Squame e colori** (`squame.py`): circa 11.000 squame posate sulla superficie, piccole sul muso, medie sui fianchi, piastre in fila sul ventre. Colore, rilievo e opacità nascono dalla stessa funzione, quindi combaciano e non ci sono cuciture. Denti, barbigli e interno della bocca si riconoscono dallo spessore della mesh: niente immagini incollate sul volto.
4. **Occhi** separati con `occhi_calotta.py`.
5. **Scheletro** `rig_quadruped.py` con `examples/tarantasio/tarantasio_rig.toml`.
6. `texture_per_godot.py` per ultimo, su ogni GLB.

## Clip

`Idle`, `Walk`, `Run`, `Hit`, `Yield`, `Roar`, `Attack` e una clip per ogni attacco, con il nome del suo `AttackData.id`: `t_reed_lunge`, `t_bite_pair`, `t_tail_slap`, `t_fever_breath`, `t_fog_lunge`, `t_shore_slam`, `t_tail_sweep`, `t_beach_charge`.
La coreografia è in `tools/creature_pipeline/animazione/clip_tarantasio.py`; i tempi ripetono i file `src/resources/attacks/t_*.tres`: se cambiano, vanno riesportate.
Per riscrivere solo le animazioni, senza Blender e senza toccare pelle e texture: `tools/creature_pipeline/animazione/applica_clip.py`
(una volta su `tarantasio_rigged.glb` e una su `tarantasio_tired.glb`). Collo, tronco e coda hanno un'onda che corre dalla testa alla punta
(`serpeggio`) e un contraccolpo smorzato dopo gli impatti (`frustata`).

## In gioco

Le sacche del fiato e le loro aree colpibili sono nodi della scena agganciati all'osso `neck_02`, l'area della coda a `tail_05` (`tarantasio.gd`, `RIDERS`).
