# Ḫumbaba (Cedar Deep)

Guardiano dei cedri, 4,5 m: volto a pieghe, barba, sette splendori d'oro attorno al corpo. Rifinito il 22/12/2026 sulla sua base, senza crediti nuovi.

| File | Cosa |
| --- | --- |
| `humbaba.glb` | LOD0, 101.172 tris con occhi e splendori, texture 4K |
| `humbaba_LOD1.glb`, `humbaba_LOD2.glb` | 56.346 e 29.450 tris, texture 2K e 1K, occhi e splendori compresi |
| `humbaba_rigged.glb` | in gioco: LOD0 con scheletro (48 ossa), bocca che si apre e 16 clip |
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

## Animazioni

`Idle`, `Walk`, `Run`, `TiredIdle`, `TiredWalk`, i sette colpi (`h_fist_sweep`, `h_backhand`, `h_stomp`, `h_flood_voice`, `h_fire_word`, `h_death_breath`, `h_root_grasp`), `Hit`, `Yield` (giù su un ginocchio), `Roar`, `Attack` (= pugno).
Ogni colpo dura quanto il suo `AttackData`. In gioco il modello è scalato a 7 m.

**Splendori in gioco:** gli anelli `Splendor_7` … `Splendor_1` sono i sette fuochi, dal basso verso l'alto. Quello del fuoco in corso brilla di più e si spegne quando viene rotto o quando il fuoco finisce (`humbaba.gd`).

**Limite:** il file animato ha un solo LOD.
