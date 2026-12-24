# Kappa (Stillmere)

Spirito d'acqua alto 1,1 m: becco, guscio, piatto d'acqua sulla testa con la frangia attorno. Rifinito il 22/12/2026 sulla sua base, senza crediti nuovi.

| File | Cosa |
| --- | --- |
| `kappa.glb` | LOD0, 93.016 tris con gli occhi, texture 4K |
| `kappa_LOD1.glb`, `kappa_LOD2.glb` | 48.236 e 21.368 tris, texture 2K e 1K, occhi compresi |
| `kappa_rigged.glb` | in gioco: LOD0 con scheletro (37 ossa), bocca che si apre e 12 clip |
| `scripts/` | occhi, frangia separata dalla pelle per forma, macchie fuori materiale |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/kappa/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

Pipeline `tools/creature_pipeline/examples/kappa/kappa.toml`. Export PASS sui tre LOD, confronto con il riferimento in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/kappa_confronto.jpg`.

## Animazioni

`Idle`, `Walk`, `Run`, `TiredIdle`, `TiredWalk`, `kappa_grab`, `kappa_shove`, `kappa_shell_spin`, `Hit`, `Yield` (l'inchino), `Roar` (il pestone da lottatore), `Attack` (= presa).
Ogni colpo dura quanto il suo `AttackData`.

Dal 24/12 le clip del kappa vengono da `tools/creature_pipeline/animazione/clip_kappa.py` (non più da `clip_incontri.py`), passo e corsa compresi: attesa di 8 s con peso che si sposta, piede che si riassesta, sguardo, schiocchi di becco e controllo del piatto; passo ondeggiante e corsa a passetti con guscio e pancia in ritardo; presa a braccia spalancate, carica a palmi aperti, trottola con salto e capogiro; pestone da sumo a due gambe (`Roar`); inchino formale. `Hit` parte e finisce nella posa di riposo.
Velocità in `kappa.tscn`: passo 0,343 m/s, corsa 2,2 m/s, passo sfinito 0,33 del passo, corsa sfinita 1,8 m/s. Per rigenerare: intestazione dello script; `applica_clip.py` riscrive solo le animazioni del GLB.
Prove precedenti: metodo in `docs/tools/creature-pipeline.md`, prove in `production/qa/evidence/creature-pipeline/kappa-humbaba-animati-2026-12-22/`.

**Piatto:** nel file animato è una conca vuota (`conca.py`). L'acqua la mette il gioco (`kappa_dish.gd`): ondeggia con la testa, scende a metà con il colpo pesante mentre barcolla e si versa tutta con l'inchino o la resa. Nei tre GLB statici resta dipinta.

**Limite:** il file animato ha un solo LOD.
