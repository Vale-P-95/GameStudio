# Klabautermann

Piccolo popolo, 0,65 m: 80.000 triangoli più gli occhi. Tratti: la cima a tracolla, il paiolo di pece e gli attrezzi da calafato.

| File | Cosa |
| --- | --- |
| `klabautermann.glb` | LOD0, texture 4K |
| `klabautermann_LOD1.glb`, `klabautermann_LOD2.glb` | 50% e 20% dei triangoli |
| `klabautermann_rigged.glb` | scheletro e clip: Idle, Walk, Run, Talk, Bow, Point, Attack, Hit, Yield |

Base: Hunyuan 3.1 Pro da quattro viste JPG (job `0b41f0c9`), GLB grezzo in `/mnt/project-files/creature-test/3d/klabautermann_base.glb`.

1. Pipeline con `tools/creature_pipeline/examples/klabautermann/klabautermann.toml` (UV xatlas, più texel sulla testa).
2. `ripara_mappe.py` e `pieghe.py` in tutti i LOD.
3. Occhi a parte: `occhi_da_maschera.py` con `scripts/maschera_occhi.png` e `scripts/occhi.json`. Il volto è quello della base.
4. `rig_piccolo_popolo.py` con `examples/klabautermann/klabautermann_rig.json`, poi `clip_piccolo_popolo.py`, `clip_scrivi.py` (passo 2) e `texture_per_godot.py`.

Evidenze: `production/qa/evidence/creature-pipeline/piccolo-popolo-2/`. Da fare: contorno e scatti in gioco sul PC.
