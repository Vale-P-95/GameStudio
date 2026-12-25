# Niente comparse di colpo (pop-in): regole per ogni terra

Valgono per le terre esistenti e per quelle nuove. Il lavoro lo fa da solo `DrawDistance`
(`src/levels/dressing/draw_distance.gd`), presente in ogni terra.

## Come funziona

- Ogni cosa con `visibility_range_end` di almeno 30 m vive il 15 % più a lungo e si ritira da sola
  prima di sparire: gli shader con `far_fade.gdshaderinc` la richiamano nel piede, i materiali
  semplici sfumano a puntini.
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
   Le piante fanno eccezione: i due livelli restano accesi insieme e passano stelo per stelo
   (`GradualLevels`). Uno shader di piante chiama `gradual(...)` all'inizio di `vertex()`.
5. **Celle di vegetazione**: non più larghe di 64 m.
6. **Controllo**: `tools/godot/popin_walk.tscn` lungo un percorso della terra, filmato a 1080p
   (vedi `misure-prestazioni.md`), prima di unire.
