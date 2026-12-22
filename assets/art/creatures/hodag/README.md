# Hodag

## Scheletro (21/12/2026)

`hodag_rigged.glb`: stessa mesh del GLB statico con uno scheletro da 29 ossa (schiena, collo, testa, coda in 5 pezzi, quattro zampe da 4 ossa), pesi al massimo 4 per vertice, `rig_check` PASS. Punti di riferimento in `tools/creature_pipeline/examples/hodag/hodag_rig.toml`, pose di prova in `production/qa/evidence/creature-pipeline/scheletri-quadrupedi/`. Metodo in `docs/tools/creature-pipeline.md`, sezione Scheletro.

Clip nel GLB (30 fps): Idle, Walk, Run in loop sul posto, Attack, Hit, Yield. Fotogrammi chiave in `production/qa/evidence/creature-pipeline/scheletri-quadrupedi/hodag_clip.jpg`.

`hodag_tired.glb`: solo scheletro, con le clip TiredIdle e TiredWalk (postura incrinata). Si rigenera con `tools/creature_pipeline/blender/rig_clips_tired.py`.
