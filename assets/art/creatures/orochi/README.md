# Orochi: scheletro e clip (21/12/2026)

`orochi_rigged.glb`: il modello dell'Orochi con uno scheletro a catene (124 ossa: root, corpo hips → spine → chest,
8 colli `neck_N_01..` con `neck_N_head`, 8 code `tail_N_01..`) e le sei clip del CreatureAnimator: Idle, Walk, Run
(loop, sul posto), Attack, Hit, Yield (una volta sola).

- Scheletro: `tools/creature_pipeline/blender/rig_chains.py --method segments` con
  `tools/creature_pipeline/examples/orochi/orochi_chains.json`.
- Clip: `tools/creature_pipeline/blender/rig_clips_chains.py`. In Attack mordono i colli neck_1, neck_2 e neck_4.
- Prove: `production/qa/evidence/creature-pipeline/scheletri-quadrupedi/orochi_pose.jpg` e `orochi_clip.jpg`.

Limite: i colli della base sono fusi a gruppi di quattro, quindi in Attack e Yield la pelle tra colli vicini si stira.
Il volto (controllo dei primi piani del 21/12) è a posto: viene dalla base, senza proiezione.
