# Basajaun (Cedar Deep)

Signore dei boschi basco, 3,5 m. Versione del 22/12/2026, rifatta da una base nuova: sostituisce quella con il volto
proiettato dal concept. Il volto viene dalla base, senza proiezioni e senza ridipinture sovrapposte.

| File | Cosa |
| --- | --- |
| `basajaun.glb` | LOD0: corpo 92.432 tris più occhi e palpebre, 95.560 in tutto, 3 materiali, texture 4K |
| `basajaun_LOD1.glb`, `basajaun_LOD2.glb` | 47.312 e 20.802 tris, texture 2K e 1K, occhi compresi |
| `basajaun.blend` | i tre LOD e gli occhi `basajaun_Occhio_L/R`, comuni a tutti i LOD |
| `textures/` | colore, normal, roughness e AO cotte dalla base; `T_Basajaun_Occhi.png` per occhi e palpebre |
| `scripts/10`–`13` | ritocchi di questa versione, nell'ordine in cui girano |
| `scripts/05_hair_card.py` | prova di hair card scartata (citata in `docs/tools/creature-pipeline.md`) |

Gli script 01–04 e 06–09 lavoravano sulla mesh vecchia e restano nella storia di Git.

## Come è fatto

1. **Tavola** Seedream 5.5 4K a quattro viste, con la barba in volume (job cb056edd), e **base** Hunyuan 3.1 Pro da
   quattro viste (job caed127d). Prompt: `assets/ai-generated/prompts/creature-basajaun-cuero-rifatti-2026-12-22.md`.
2. **Sulla base grezza**, prima del bake: `10_ciocche_via_dalla_base.py` toglie due ciocche isolate che pendevano davanti
   agli occhi; `11_sopracciglia.py` liscia una riga di puntini e dà al sopracciglio il suo colore su tutto il volume.
3. **Pipeline** `tools/creature_pipeline/examples/basajaun/basajaun.toml`, con UV `xatlas`: nessuna sovrapposizione, texel utili
   triplicati rispetto allo smart project, che lasciava macchie su mano, naso e veste (E-28 in `docs/ERRORI.md`).
4. **Occhi:** `12_occhi_e_palpebre.py` mette bulbi separati nelle orbite modellate, con iride castana, pupilla, riflesso e
   palpebre in rilievo. `13_pulisci_mesh.py` toglie i triangoli senza area.
5. **Controlli:** QA ed export PASS sui tre LOD.

La testa guarda dritto davanti a sé: negli scatti in gioco non serve più la correzione di 35°.

## Scostamenti dal concept

- I rametti sulle spalle e sul mantello ci sono, ma senza gli aghi verdi della tavola: la base non li ha modellati.
- Il dorso del mantello è più liscio della tavola.
- Barba, capelli e pelo sono volume modellato con le ciocche nella texture e nella normal, non fili separati.
- QA segnala 16 coppie di facce nascoste dietro gli occhi: non si vedono.
- Lo scheletro e le clip fatti sulla mesh precedente vanno rifatti su questa.
