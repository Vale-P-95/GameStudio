# Kelpie (Stillmere): metodo fedele (D-051)

> **21/12/2026, sera:** `kelpie_rigged.glb` è rifatto sul Kelpie ricotto dalla base senza proiezione (la fascia chiara sul muso
> non c'è più): stesso scheletro, stessi nomi delle ossa, stesse clip; cambiano solo mesh e texture.

Cavallo da tiro d'acqua, 1,6 m al garrese, criniera e coda d'alghe a nastri, briglia di cuoio con due anelli
d'ottone, niente corno, gambe staccate. Sostituisce la versione provvisoria del ramo claude/kelpie-anguana (99f06df).

| File | Cosa |
| --- | --- |
| `kelpie.glb` | LOD0, 88.676 tris, 1 materiale, texture 4K |
| `kelpie_LOD1.glb`, `kelpie_LOD2.glb` | 44.338 e 17.734 tris |
| `kelpie.blend` | i tre LOD con il materiale |
| `textures/T_Kelpie_BC.png` | base color proiettata dalle quattro viste |
| `scripts/01_separa_facce_coplanari.py` | toglie 2 coppie di facce in z-fighting dal LOD2 (QA) |

Evidenze: `production/qa/evidence/creature-pipeline/kelpie-anguana-fedele/` (kelpie_confronto_viste.jpg, kelpie_primi_piani.jpg, colori.md, mappa di copertura, stile_c.jpg).

## Come è fatto

1. Tavola multivista Seedream 4K con profili veri a 90°, ritagliata con `split_views.py` (alfa stretta di 5 px).
2. Base Hunyuan 3.1 Pro da quattro viste (job 7c39aa04, 22 crediti): già dritta verso -Y, nessuna rotazione.
3. Pipeline `tools/creature_pipeline/examples/kelpie/kelpie.toml` (90.000 tris di obiettivo, `facing = "-Y"`).
4. `project_reference.py` con le quattro viste a ±90° (`--power 3`), poi `guard_projection.py --schiarite 10
   --blur 1.5`: dove la base Hunyuan è scura (alghe) e la proiezione è più chiara e meno satura (muso o riflessi
   finiti su un nastro), torna la base. 3,7% dei texel.
5. Roughness: la mappa di Hunyuan era quasi a 0 (tutto lucido come plastica, striature chiare sulle alghe); rimappata
   a 0,5 + 0,5·R. Le alghe restano un poco bagnate, il mantello è opaco.
6. Riesportati i tre LOD; QA ed export Godot PASS su tutti.

## Scostamenti onesti

- **Nastri davanti al muso:** sulla mesh alcuni nastri della criniera pendono davanti alla fronte e al naso, dove la
  vista dipinge il muso; la proiezione ci stende il grigio del muso e sembrano nastri trasparenti. La guardia ne toglie
  una parte, non tutti. Rimedio vero: spostare quei nastri sulla mesh (a mano) o separarli e colorarli di verde.
- **Muso** un poco più chiaro della vista (ΔE00 5,2); le altre zone 1,6–4,1.
- La geometria della base ha il collo un filo più corto e il corpo un filo più basso della vista.
- Le frange della criniera non hanno buchi da chiudere: i nastri sono pieni.

## Rifatto con il volto dalla base (21/12/2026, sera)

Il controllo dei primi piani ha trovato una fascia chiara semitrasparente sul muso, tra occhi e narici, lasciata dalla
proiezione delle viste. Il Kelpie è ricotto dalla base Hunyuan 3.1 (job 7c39aa04) senza proiezione e senza ridipinture
(regola "Volto dalla base", E-22 in `docs/ERRORI.md`), con estrusione del bake corta (`bake_extrusion = 0.004`).
LOD0 88.676 tris, texture 4K; LOD1 e LOD2 con texture 2K e 1K; niente .blend né PNG separati (regola "solo file
finali"). Lo scheletro con le clip (`kelpie_rigged.glb`, PR 296) è rifatto sulla stessa mesh. La descrizione sopra è
della versione precedente.
## Scheletro (21/12/2026)

`kelpie_rigged.glb`: stessa mesh del GLB statico con uno scheletro da 29 ossa (schiena, collo, testa, coda in 5 pezzi, quattro zampe da 4 ossa), pesi al massimo 4 per vertice, `rig_check` PASS. Punti di riferimento in `tools/creature_pipeline/examples/kelpie/kelpie_rig.toml`, pose di prova in `production/qa/evidence/creature-pipeline/scheletri-quadrupedi/`. Metodo in `docs/tools/creature-pipeline.md`, sezione Scheletro.

Clip nel GLB (30 fps): Idle, Walk, Run in loop sul posto, Attack, Hit, Yield. Fotogrammi chiave in `production/qa/evidence/creature-pipeline/scheletri-quadrupedi/kelpie_clip.jpg`.
