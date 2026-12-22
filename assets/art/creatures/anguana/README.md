# Anguana (Stillmere): metodo fedele (D-051)

> **Rifatta il 21/12/2026 con la regola "Volto dalla base"** (E-22 in `docs/ERRORI.md`). La texture è cotta dalla base
> Hunyuan 3.1 (job c6801768) senza proiezione delle viste e senza ridipinture: naso e bocca sdoppiati e le macchie sulle
> guance venivano dalla proiezione. Bake con estrusione corta (`bake_extrusion = 0.003`: con quella automatica la pelle
> finiva su qualche ciocca). Di nuovo `scripts/01_zoccoli_senza_tacco.py` sui tre LOD. LOD0 88.618 tris, texture 4K;
> LOD1 e LOD2 con texture 2K e 1K; niente .blend né PNG separati (regola "solo file finali"). La versione precedente è
> nella storia git. La sezione qui sotto descrive la versione precedente.


Donna delle acque di montagna, 1,65 m: zoccoli di capra con ciuffo bruno (niente piedi umani), veste di lino
#D8D2BE sopra le caviglie, cintura ocra annodata con due capi, capelli castano scuro fino al retro delle ginocchia.
Sostituisce la versione provvisoria del ramo claude/kelpie-anguana (99f06df).

| File | Cosa |
| --- | --- |
| `anguana.glb` | LOD0, 88.618 tris, 1 materiale, texture 4K |
| `anguana_LOD1.glb`, `anguana_LOD2.glb` | 44.308 e 17.722 tris |
| `anguana.blend` | i tre LOD con il materiale |
| `textures/T_Anguana_BC.png` | base color proiettata dalle quattro viste |
| `scripts/01_zoccoli_senza_tacco.py` | alza la punta che la base aveva sotto il tallone dello zoccolo (sembrava un tacco a spillo) |

Evidenze: `production/qa/evidence/creature-pipeline/kelpie-anguana-fedele/` (anguana_confronto_viste.jpg, anguana_primi_piani.jpg, colori.md, mappa di copertura, stile_c.jpg).

## Come è fatto

1. Tavola multivista Seedream 4K, profili quasi a 90°, ritagliata con `split_views.py` (alfa stretta di 5 px).
2. Base Hunyuan 3.1 Pro da quattro viste (job c6801768, 22 crediti): già dritta verso -Y.
3. Pipeline `tools/creature_pipeline/examples/anguana/anguana.toml` (90.000 tris, `min_part_ratio` 0,005 per non
   perdere i capi della cintura e le ciocche).
4. `01_zoccoli_senza_tacco.py` sul .blend finito (LOD0-2): 643 + 277 + 104 vertici alzati.
5. `project_reference.py` a ±90° (`--power 3`), poi `guard_projection.py --schiarite 10 --blur 1.5` (1,8% dei texel).
6. Roughness di Hunyuan quasi a 0 (capelli e lino lucidi come plastica, striature grigie sui capelli): rimappata a
   0,62 + 0,38·R.
7. Riesportati i tre LOD; QA ed export Godot PASS su tutti.

## Scostamenti onesti

- **Volto:** fedele nei colori (ΔE00 1,5) ma un poco meno nitido della vista: due ciocche della mesh passano sulle
  guance e prendono il colore della pelle; l'occhio destro è leggermente più piccolo.
- **Capelli:** proiettati, con le ciocche della geometria Hunyuan. Restano alcune striature scure tra le ciocche sul
  retro, dove la vista ha ombre dipinte tra ciocche che nella mesh stanno altrove.
- **Cintura** più chiara della vista (ΔE00 6,9): la corda prende il bordo illuminato dipinto.
- **Zoccoli:** forma di capra e ciuffo come nella vista, ma la gamba sopra lo zoccolo è più dritta e cilindrica;
  colore opaco #3A2E24 come da canone, senza il riflesso dipinto della vista (ΔE00 9,7 sulla zona, che prende anche
  un filo di fondo).
- La veste e le maniche sono quasi identiche (ΔE00 1,3 e 0,9).
