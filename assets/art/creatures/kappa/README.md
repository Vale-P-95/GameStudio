# Kappa (Stillmere)

Spirito d'acqua alto 1,1 m: becco, guscio, piatto d'acqua sulla testa con la frangia attorno. Rifinito il 22/12/2026 sulla sua base, senza crediti nuovi.

| File | Cosa |
| --- | --- |
| `kappa.glb` | LOD0, 93.016 tris con gli occhi, texture 4K |
| `kappa_LOD1.glb`, `kappa_LOD2.glb` | 48.236 e 21.368 tris, texture 2K e 1K, occhi compresi |
| `scripts/` | occhi, frangia separata dalla pelle per forma, macchie fuori materiale |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/kappa/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

Pipeline `tools/creature_pipeline/examples/kappa/kappa.toml`. Export PASS sui tre LOD, confronto con il riferimento in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/kappa_confronto.jpg`.

**Da fare:** in gioco si usa ancora `assets/ai-generated/rigs/kappa_rigged.glb`, con la mesh di prima. Va portato lo scheletro su questa.
