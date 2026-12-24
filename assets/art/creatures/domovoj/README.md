# Domovoj

Piccolo popolo, 0,55 m: 80.000 triangoli più gli occhi. Tratti: la barba intrecciata con ossa proprie, la chiave e il cucchiaio alla cintura.

| File | Cosa |
| --- | --- |
| `domovoj.glb` | LOD0, texture 4K |
| `domovoj_LOD1.glb`, `domovoj_LOD2.glb` | 50% e 20% dei triangoli |
| `domovoj_rigged.glb` | scheletro e clip: Idle, Walk, Run, Talk, Bow, Point, Attack, Hit, Yield |

Base: Hunyuan 3.1 Pro da quattro viste JPG (job `906a459b`), GLB grezzo in `/mnt/project-files/creature-test/3d/domovoj_base.glb`.

1. Pipeline con `tools/creature_pipeline/examples/domovoj/domovoj.toml` (UV xatlas, più texel sulla testa).
2. `ripara_mappe.py` e `pieghe.py` in tutti i LOD.
3. Occhi a parte: `occhi_da_maschera.py` con `scripts/maschera_occhi.png` e `scripts/occhi.json`. Il volto è quello della base.
4. `rig_piccolo_popolo.py` con `examples/domovoj/domovoj_rig.json`, poi `clip_piccolo_popolo.py`, `clip_scrivi.py` (passo 2) e `texture_per_godot.py`.

Evidenze: `production/qa/evidence/creature-pipeline/piccolo-popolo-2/`. Da fare: contorno e scatti in gioco sul PC.
