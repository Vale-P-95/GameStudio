# Ḫumbaba (Cedar Deep)

Guardiano dei cedri, 4,5 m: volto a pieghe, barba, sette splendori d'oro attorno al corpo. Rifinito il 22/12/2026 sulla sua base, senza crediti nuovi.

| File | Cosa |
| --- | --- |
| `humbaba.glb` | LOD0, 101.172 tris con occhi e splendori, texture 4K |
| `humbaba_LOD1.glb`, `humbaba_LOD2.glb` | 56.346 e 29.450 tris, texture 2K e 1K, occhi e splendori compresi |
| `scripts/` | occhi, pieghe del volto, striature e tinte del corpo, anelli `Splendor_1..7` |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/humbaba/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

1. **Pipeline** `tools/creature_pipeline/examples/humbaba/humbaba.toml`, bake 4K.
2. **Volto:** `humbaba_volto.py` segue le pieghe della forma; occhi separati con `occhi_calotta.py`.
3. **Corpo:** `humbaba_striature.py` toglie le strisce della base, `humbaba_tinte.py` riporta barba, petto e pelle ai colori del riferimento.
4. **Splendori:** `01_splendori.py`, mesh separate, rompibili una per una.
5. **Controlli:** export PASS sui tre LOD, confronto con il riferimento in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/humbaba_confronto.jpg`.

## Scostamenti dal concept

- Muschio e barba sono meno frastagliati del disegno: mancano i rametti e gli aghi di cedro.
- Gli splendori sono anelli attorno al corpo, come nella versione approvata, non linee sulla pelle.

**Da fare:** in gioco si usa ancora `assets/ai-generated/rigs/humbaba_rigged.glb`, con la mesh di prima. Va portato lo scheletro su questa.
