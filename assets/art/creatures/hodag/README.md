# Hodag (Stillmere)

Bestia dei boschi tagliati, circa 4 m più 1,75 m di coda: corna taurine, ghigno di denti, file di spine sulla schiena, coda a lancia. Rifatto il 22/12/2026 su una base nuova: quella vecchia aveva denti e corna impastati.

| File | Cosa |
| --- | --- |
| `hodag.glb` | LOD0, 102.974 tris con gli occhi, texture 4K |
| `hodag_LOD1.glb`, `hodag_LOD2.glb` | 53.214 e 23.358 tris, texture 2K e 1K, occhi compresi |
| `hodag_rigged.glb` | LOD0 con scheletro da 29 ossa, dieci clip a 60 fps e parti rompibili |
| `hodag_tired.glb` | solo scheletro, `TiredIdle` e `TiredWalk` |
| `scripts/` | occhi (`occhi.json`) e colori di denti, corna e spine ricavati dalla forma |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/hodag/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

## Come è fatto

1. **Tavola** Seedream 5.5 4K con il riferimento già approvato, profilo sinistro rifatto da solo, **base** Hunyuan 3.1 Pro da quattro viste. Prompt e job in `assets/ai-generated/prompts/creature-mapinguari-volpe-hodag-orochi-2026-12-22.md`.
2. **Pipeline** `tools/creature_pipeline/examples/hodag/hodag.toml`, bake 4K, occhi separati con `occhi_calotta.py`.
3. **Denti, corna e spine:** `hodag_colori.py` li separa dalla pelle con le pieghe concave, `bordi_avorio.py` rende liscia la linea fra avorio e pelle.
4. **Controlli:** export PASS sui tre LOD, confronto con la tavola in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/hodag_confronto.jpg`.

## Clip

`Idle`, `Walk`, `Run`, `Hit`, `Yield`, `Roar`, `Attack` (cornata generica) e una clip per ogni attacco del gioco, con lo stesso nome del suo `AttackData.id`:
`hodag_gore`, `hodag_spine_sweep`, `hodag_charge`. Si generano con `tools/creature_pipeline/animazione/` (vedi `docs/tools/creature-pipeline.md`).
Fotogrammi in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/hodag_clip.jpg`.

Dal 24/12 le clip sono più ampie (attesa di 8 s, passo da 1,64 m/s, cornata e carica con più anticipo, resa più bassa). La base non ha l'osso della mandibola: il muggito vive di testa e corpo.

## Parti rompibili

`hodag_rigged.glb` ha due mesh a parte, `Horns` (le due corna) e `TailTip` (la lancia della coda). Basta nasconderle: sotto c'è già un moncone spezzato.
Il taglio è in `hodag_rig.toml`, sezione `[[parti]]`; lo script è `tools/creature_pipeline/animazione/parti_rompibili.py`. Prova in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/hodag_parti_rompibili.jpg`.

## Limiti

La base ha la bocca chiusa sul ghigno: nel muggito la testa si alza ma la mandibola non si apre.
