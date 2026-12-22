# Basajaun (Cedar Deep)

Signore dei boschi basco, 3,5 m. Versione del 22/12/2026, rifatta da una base nuova: sostituisce quella con il volto
proiettato dal concept. Il volto viene dalla base, senza proiezioni e senza ridipinture sovrapposte.

| File | Cosa |
| --- | --- |
| `basajaun.glb` | LOD0: corpo 92.432 tris, occhi e rametti, 124.138 in tutto, 4 materiali, texture 4K |
| `basajaun_LOD1.glb`, `basajaun_LOD2.glb` | 63.906 e 29.888 tris, texture 2K e 1K, occhi e rametti compresi |
| `basajaun.blend` | i tre LOD e gli occhi `basajaun_Occhio_1/2`, comuni a tutti i LOD, e i rametti, uno per LOD |
| `textures/` | colore, normal, roughness e AO cotte dalla base; `T_Basajaun_Occhi.png` per gli occhi, `T_Basajaun_Rametti.png` per gli aghi |
| `scripts/10`–`14` | ritocchi di questa versione, nell'ordine in cui girano |
| `scripts/occhi.json` | posizione, forma e colori degli occhi, letti da `occhi_calotta.py` e `palpebre.py` |
| `scripts/05_hair_card.py` | prova di hair card scartata (citata in `docs/tools/creature-pipeline.md`) |

Gli script 01–04 e 06–09 lavoravano sulla mesh vecchia e restano nella storia di Git.

## Come è fatto

1. **Tavola** Seedream 5.5 4K a quattro viste, con la barba in volume (job cb056edd), e **base** Hunyuan 3.1 Pro da
   quattro viste (job caed127d). Prompt: `assets/ai-generated/prompts/creature-basajaun-cuero-rifatti-2026-12-22.md`.
2. **Sulla base grezza**, prima del bake: `10_ciocche_via_dalla_base.py` toglie due ciocche isolate che pendevano davanti
   agli occhi; `11_sopracciglia.py` liscia una riga di puntini e dà al sopracciglio il suo colore su tutto il volume.
3. **Pipeline** `tools/creature_pipeline/examples/basajaun/basajaun.toml`, con UV `xatlas`: nessuna sovrapposizione, texel utili
   triplicati rispetto allo smart project, che lasciava macchie su mano, naso e veste (E-29 in `docs/ERRORI.md`).
4. **Occhi:** `tools/creature_pipeline/blender/occhi_calotta.py` posa su ogni bulbo della base una calotta liscia separata, infilata
   sotto le palpebre della base, con iride castana, pupilla, riflessi e ombra della palpebra. `tools/creature_pipeline/palpebre.py`
   ripulisce la pelle attorno agli occhi con il colore della pelle vicina. Verificati di fronte e di tre quarti. `13_pulisci_mesh.py` toglie i triangoli senza area.
5. **Rametti:** `14_rametti_di_abete.py` modella 41 rametti di abete con aghi veri, nelle posizioni lette dalle viste della tavola.
6. **Controlli:** export PASS sui tre LOD. Sui rametti il QA segnala come "parti staccate" gli aghi, che sono fogliame.

La testa guarda dritto davanti a sé: negli scatti in gioco non serve più la correzione di 35°.

## Scostamenti dal concept

- Il dorso del mantello è più liscio della tavola.
- Barba, capelli e pelo sono volume modellato con le ciocche nella texture e nella normal, non fili separati.
- QA segnala 16 coppie di facce nascoste dietro gli occhi: non si vedono.
- Lo scheletro e le clip fatti sulla mesh precedente vanno rifatti su questa.
