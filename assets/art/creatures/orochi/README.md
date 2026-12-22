# Yamata no Orochi (Eight Vales)

Serpente a otto teste e otto code, 31 m di altezza. Teste e colli rifatti il 22/12/2026: la base intera aveva sette colli e musi impastati.

| File | Cosa |
| --- | --- |
| `orochi.glb` | LOD0, 185.185 tris con gli occhi, texture 4K per il corpo e 4K per la testa |
| `orochi_LOD1.glb`, `orochi_LOD2.glb` | 100.327 e 46.664 tris, texture 2K e 1K, occhi compresi |
| `orochi_rigged.glb` | LOD0 con le bocche apribili, scheletro da 180 ossa, undici clip a 60 fps e zanne staccabili |
| `scripts/` | montaggio delle teste, giunti, scaglie dei colli, ciuffi e muschio alla base, bocche, scheletro |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/orochi/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

## Come è fatto

1. **Testa:** tavola Seedream 5.5 4K e base Hunyuan 3.1 Pro da quattro viste solo per la testa e il primo tratto di collo. Prompt e job in `assets/ai-generated/prompts/creature-mapinguari-volpe-hodag-orochi-2026-12-22.md`.
2. `orochi_teste.py` toglie le teste vecchie e stende il collo a scaglie della testa nuova lungo gli otto colli (`curve.json`).
3. `orochi_giunti.py`, `orochi_colli.py` e `orochi_normali.py` nascondono il giunto: stessa sezione, stesse scaglie, stessa luce.
4. `orochi_muschio.py` e `orochi_ciuffi.py`: le scaglie escono da muschio ed erba, non da un taglio.
5. **Controlli:** export PASS sui tre LOD, confronto con il riferimento in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/orochi_confronto.jpg`.

## Bocche

La base di Higgsfield ha la bocca chiusa: labbra e zanne sono una pelle sola. `orochi_bocca.py` taglia la pelle lungo la riga rossa delle labbra e
costruisce palato, fondo della bocca, gola, due file di denti, quattro zanne e la lingua biforcuta. A bocca chiusa il muso è identico a prima.

## Scheletro

180 ossa: `root`, `hips`, `spine_01`, `chest`; per ogni testa `neck_N_01..10`, `neck_N_head`, `neck_N_jaw`, `neck_N_tongue_1/2`; otto code `tail_N_01..08`.
Ogni collo muove solo la sua mesh, quindi la pelle fra due colli vicini non si tira più. La radice del collo resta ferma nel muschio insieme al dorso.

**Parti rompibili:** `Fangs_1` … `Fangs_8` sono le zanne grandi di ogni testa. Si nascondono quando la testa le perde.

## Clip (60 fps)

| Clip | Durata | Cosa succede |
| --- | --- | --- |
| `Idle` (ciclo) | 12,0 s | otto teste con ritmi diversi, lingue che guizzano una alla volta |
| `Walk`, `Run` (cicli) | 6,0 e 3,2 s | il corpo serpeggia e le code spingono; 3 e 9 m/s a scala 1 |
| `Attack` | 3,6 s | morso a ghigliottina della testa 2: si ritrae, spalanca le fauci, colpisce a 1,57 s |
| `orochi_double_bite` | 4,4 s | la testa 2 colpisce a 1,57 s, la testa 1 a 2,12 s |
| `orochi_tail_sweep` | 5,4 s | il dorso trema, le otto code si alzano e frustano da 2,12 s |
| `orochi_mist` | 5,0 s | tutte le teste inspirano, poi soffiano da 1,70 s spazzando di lato |
| `Roar` | 5,6 s | ruggito a cascata, dalla testa più alta a quelle ai lati |
| `Hit`, `Yield` | 1,5 e 4,6 s | colpo alla testa 3; le teste cedono una dopo l'altra |
| `orochi_drink` (ciclo) | 8,0 s | le due teste davanti bevono, le altre fanno la guardia |

Si rigenera così (le sorgenti stanno in `/mnt/project-files/sorgenti-creature/orochi/`):

```bash
python scripts/orochi_bocca.py orochi.blend orochi_testa.glb orochi_bocca.blend
python scripts/orochi_scheletro.py orochi_bocca.blend scripts/curve.json ../../../../tools/creature_pipeline/examples/orochi/orochi_chains.json orochi_rig.blend
blender -b orochi_rig.blend -P tools/creature_pipeline/animazione/esporta_clip.py -- --npz orochi.npz --modulo clip_orochi \
  --config tools/creature_pipeline/examples/orochi/orochi_rig.toml --out orochi_clip.blend --glb-out orochi_rigged.glb
```

**Controlli:** `controlla_clip.py` senza difetti su undici clip, import in Godot 4.7.2 con 180 ossa e undici animazioni.
Fotogrammi in `production/qa/evidence/creature-pipeline/orochi-animato-2026-12-22/`.

**Limiti:** `orochi_rigged.glb` ha un solo livello di dettaglio (249.928 tris). Non esiste ancora una scena di gioco dell'Orochi.
Le code nella base sono dieci: due non hanno ossa proprie e seguono quelle vicine.
