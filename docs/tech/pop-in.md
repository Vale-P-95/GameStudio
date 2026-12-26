# Niente comparse di colpo (pop-in): regole per ogni terra

Valgono per le terre esistenti e per quelle nuove. Il lavoro lo fa da solo `DrawDistance`
(`src/levels/dressing/draw_distance.gd`), presente in ogni terra.

## Come funziona

- Ogni cosa con `visibility_range_end` di almeno 30 m vive il 15 % più a lungo e si ritira da sola
  prima di sparire: gli shader con `far_fade.gdshaderinc` la richiamano nel piede, i materiali
  semplici se ne vanno in dissolvenza con `LevelBlend`. Mai la sfumatura per distanza di Godot su
  ciò che deve fare ombra: la toglie (E-170).
- Le celle `MultiMesh` vivono in più per il raggio del loro box, quindi non spariscono a blocchi.
- I pezzi grandi (raggio oltre 12 m: fiumi, pareti, lastricati) o modellati lontano dalla propria
  origine non si ritirano: vivono finché il bordo più vicino è oltre la distanza chiesta.

## Regole per chi aggiunge ambienti

1. **Shader nuovo per cose sparse o piazzate**: includere `far_fade.gdshaderinc` e, in `vertex()`,
   `VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);`. Mai `discard`.
   Aggiungerlo alla lista in `tests/unit/levels/test_draw_distance.gd`.
2. **Contorni (`next_pass`)**: devono ritirarsi come la superficie che seguono. L'indice di `vanish`
   è fisso (8): gli altri instance uniform non lo usino.
3. **Pezzi unici**: origine al piede, al centro della pianta.
4. **Livelli di dettaglio**: `visibility_range_begin` del successivo uguale all'`end` del precedente,
   con la stessa origine; usare `LodBounds.share` perché misurino dallo stesso punto.
   Il cambio in dissolvenza lo dà `LevelBlend`.
   Le piante fanno eccezione: i due livelli restano accesi insieme e passano stelo per stelo
   (`GradualLevels`). Uno shader di piante chiama `gradual(...)` all'inizio di `vertex()`.
5. **Celle di vegetazione**: non più larghe di 64 m.
6. **Gruppi di oggetti (`MultiMesh`)**: il motore misura la distanza dal centro del gruppo, quindi un
   gruppo largo fa cambiare o sparire un pezzo che si ha davanti. `ObjectPlacer` tiene i gruppi entro
   0,4 volte la distanza del primo cambio; chi crea gruppi per conto proprio aggiunge
   `LodBounds.spread(posti)` a ogni distanza.
7. **Primo cambio**: mai più vicino di 6 volte la grandezza del pezzo. Una casa che cambia a 10 m
   riempie lo schermo.
   I modelli lontani si ricavano da quello vicino (`tools/blender/village_kit/relod.py`, per le piante
   `tools/blender/flora/relevel.py`), mai costruiti a parte: pietre, edera e finestre restano dove sono.
   Dopo ogni modifica: `tools/blender/village_kit/pop_check.py <pezzo>`.
8. **Ante, tende e pezzi mobili**: non vanno nei modelli lontani, altrimenti una porta aperta si vede
   chiusa da lontano. Si guarda con `level_check`.
9. **Cose che nascono e muoiono** (animali, persone, effetti): mai `visible` acceso o spento mentre si
   vedono; crescono, rimpiccioliscono o entrano in dissolvenza (`LevelBlend.end_at`).
10. **Camminate**: `python3 tools/godot/walks.py <cartella> <terra>` prima e dopo la modifica, poi
   `--compare`. Il numero di salti forti non deve salire.
   Nel resoconto, `pipelines` deve essere vuoto: ogni vernice preparata mentre si cammina è un fermo.
   `PaintWarmup` prepara da solo quelle che ci sono al caricamento; ciò che nasce dopo deve usare
   una vernice già presente nella terra.
11. **Luce e tempo**: chi cambia l'ora o il tempo mentre si gioca usa `DayNightCycle.slide_to`, non
   `apply_preset`, che cambia tutto in un fotogramma.
12. **Controllo filmato**: `tools/godot/popin_walk.tscn` lungo un percorso della terra, filmato a 1080p
   (vedi `misure-prestazioni.md`), prima di unire.
