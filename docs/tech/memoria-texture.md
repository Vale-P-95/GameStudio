# Memoria video: la lente e la compressione delle texture dei modelli

Attrezzi di prova in `tools/godot/memory_lens/`. Il gioco non li carica.

## Il problema

Godot estrae le immagini dai `.glb` accanto al modello e le importa senza compressione. La compressione scatta solo quando l'editor le vede su un oggetto 3D; le nostre terre si costruiscono da codice, quindi non succede quasi mai. Sul PC (24/12/2026) sono non compresse 1814 texture su 2078. Una texture 4K occupa così 85 MB invece di 21.

## La lente

```sh
SCREEN=640x360 bash tools/godot/model_lab/godot_forward.sh --path . \
  res://tools/godot/memory_lens/memory_lens_run.tscn -- cedar_deep <cartella>
```

Elenca texture e modelli di una terra con peso, formato, doppioni e texture più fini di quanto lo schermo mostri. Osservazioni, non verdetti. Serve una scheda video (o il disegno software): con `--headless` non funziona. Wren, le armi in mano e i menu non sono caricati, quindi il consumo vero è più alto.

## La compressione

```sh
godot --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd              # conta soltanto
godot --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write   # le segna
godot --headless --path . --import                                                       # le rilegge, una volta
```

Chiede BC7 per le immagini dei modelli: quelle estratte dai `.glb`, anche senza il segno di Godot, e quelle di `assets/art` che il codice carica da sole. Salta concept, render, sorgenti, maschere e le mappe in `tools/ci/texture_data_maps.txt`. Non tocca le immagini né i file in git. `--undo` al posto di `--write` torna indietro. Dopo un aggiornamento che porta modelli nuovi si ripete: quelle già fatte vengono saltate. Per una sola parte si aggiunge un pezzo di percorso, per esempio `cedar_deep`.

## Prova su Cedar Deep (cloud, 24/12/2026)

| | Prima | Dopo |
|---|---|---|
| Memoria delle texture | 2754 MB | 1227 MB |

- 41 texture segnate, circa 13 minuti di importazione in due giri su 4 core. Si paga una volta sola.
- Undici inquadrature ravvicinate di quattro creature e due oggetti: differenza media sul modello 0,8-1,2 su 255 nel canale peggiore, pixel oltre 8 su 255 meno dello 0,1%. Immagine: `production/qa/evidence/texture-bc7/`.
- Sulle texture stesse, BC7 dà 55-57 dB sui colori (S3TC 42). Le mappe delle normali restano a tre canali (`normal_map=2`), perché gli shader le leggono così: deviazione media 0,3-0,5 gradi.
- I millisecondi non sono misurabili qui. Il guadagno sicuro è la memoria: conta dove una terra si avvicina ai 6 GB.

## Il limite e i controlli (25/12/2026, E-134)

- Picco per terra, con Wren e le armi, a 1080p: 4500 MB su una scheda da 6 GB.
- In un solo comando, dalla radice del progetto, dopo ogni aggiornamento: `tools/godot/memory_lens/import_compresso.bat` (Windows) o `.sh`. La prima volta dura diverse ore sul PC (Wren e armi, 451 immagini, circa due ore): si lancia di notte, mai a sorpresa prima di giocare. Wren e le armi vanno per prime.
- Sulla scheda video: `godot --path . --resolution 1920x1080 res://tools/godot/verify_vram.tscn -- <terra>` esce con errore sopra il limite o se restano immagini dei modelli non compresse. Con `--headless` conta solo le immagini.
- In CI: `tools/ci/check_texture_memory.py` blocca le texture 3D versionate non compresse. Le immagini estratte non sono in git e la CI non ha una scheda video: per quelle e per il picco vale `verify_vram` sul PC, a ogni giro di controllo notturno.
- Le texture versionate nuove si salvano con `compress/mode=2`, `compress/high_quality=true`; le piccole mappe lette come dati stanno in `tools/ci/texture_data_maps.txt`.

- Lo stesso strumento accende i mipmap dove mancano (maschere comprese: senza, sfarfallano da lontano) e, sulle copie nuove, fa reimportare i modelli che Godot ha importato prima delle loro immagini: quelle restano chiuse nella scena, non compresse (cinque armi, da 98 a 2,6 MB su disco con texture ridotte).

## Limiti e punti aperti

- Un gioco esportato dopo un'importazione senza editor porta le texture non compresse: il passo va messo anche prima dell'export.
- I dieci file di partenza del terreno restano in memoria accanto alle copie di Terrain3D: 213 MB per terra, della sessione dei materiali.
- Pianure: `outcrop_slabs`, `outcrop_boulders` e `outcrop_crags` hanno fino a 161 copie identiche della stessa mesh, circa 106 MB.

## Ombre sprecate

La lente dei costi conta ora anche i triangoli delle ombre che nessuna parte della vista può raccogliere (`shadow_idle`), a 2560 di larghezza: borgo delle Pianure 23%, dall'alto 17%, piazza 24%, cantiere di Cedar Deep 24%.

## Fonti

- [Godot, Importing images](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_images.html)
