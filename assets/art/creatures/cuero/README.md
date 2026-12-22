# Cuero (Acque, Stillmere)

Pelle viva distesa sull'acqua, circa 3 m di lunghezza, 0,77 m di altezza. Versione del 22/12/2026, rifatta da una base
nuova: sostituisce quella con la proiezione del concept, che lasciava macchie rosse sotto gli occhi.

| File | Cosa |
| --- | --- |
| `cuero.glb` | LOD0: corpo 89.246 tris + 4 occhi = 91.006 tris, 2 materiali, texture 4K |
| `cuero_LOD1.glb`, `cuero_LOD2.glb` | 46.382 e 19.608 tris, texture 2K e 1K, occhi compresi |
| `cuero.blend` | i tre LOD e gli occhi `cuero_Occhio_1..4` |
| `textures/` | colore, normal, roughness e AO cotte dalla base; `T_Cuero_Occhi.png` per gli occhi |
| `scripts/01_occhi_dorso.py` | quattro occhi separati sui bulbi modellati dalla base |
| `scripts/02_chiazze_dal_concept.py` | chiazze chiare e lenticchie d'acqua dalla vista dall'alto della tavola |

## Come è fatto

1. **Tavola** Seedream 5.5 4K a cinque viste, compresa quella dall'alto (job 50cc318a), e **base** Hunyuan 3.1 Pro da cinque
   viste (job 95c6eedd). Prompt: `assets/ai-generated/prompts/creature-basajaun-cuero-rifatti-2026-12-22.md`.
2. **Pipeline** `tools/creature_pipeline/examples/cuero/cuero.toml`, con UV `xatlas` senza sovrapposizioni. 
3. **Occhi:** `01_occhi_dorso.py --y-front -0.46 --y-back -0.45 --r-front 0.07 --r-back 0.07 --elev 20`, con `--base`
   uguale al colore cotto dalla base. Iride rossa, pupilla verticale, bordo oro.
4. **Mantello:** `02_chiazze_dal_concept.py` porta sul dorso le chiazze della vista dall'alto, allineate con punti di
   riferimento. Bordo, uncini, occhi, muso e ventre restano quelli della base.
5. **Controlli:** QA ed export PASS sui tre LOD.

## Scostamenti dal concept

- Nessuno di rilievo noto: colori e chiazze del dorso seguono la vista dall'alto della tavola.
