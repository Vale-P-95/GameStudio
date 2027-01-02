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

- Picco per terra, con Wren e le armi, a 1080p: 4500 MB su una scheda da 6 GB (limite del 25/12). Per il porto vale il tetto qui sotto.
- In un solo comando, dalla radice del progetto, dopo ogni aggiornamento: `tools/godot/memory_lens/import_compresso.bat` (Windows) o `.sh`. La prima volta dura diverse ore sul PC (Wren e armi, 451 immagini, circa due ore): si lancia di notte, mai a sorpresa prima di giocare. Wren e le armi vanno per prime.
- Sulla scheda video: `godot --path . --resolution 1920x1080 res://tools/godot/verify_vram.tscn -- <terra>` esce con errore sopra il limite o se restano immagini dei modelli non compresse. Con `--headless` conta solo le immagini.
- In CI: `tools/ci/check_texture_memory.py` blocca le texture 3D versionate non compresse. Le immagini estratte non sono in git e la CI non ha una scheda video: per quelle e per il picco vale `verify_vram` sul PC, a ogni giro di controllo notturno.
- Le texture versionate nuove si salvano con `compress/mode=2`, `compress/high_quality=true`; le piccole mappe lette come dati stanno in `tools/ci/texture_data_maps.txt`.

- Lo stesso strumento accende i mipmap dove mancano (maschere comprese: senza, sfarfallano da lontano) e, sulle copie nuove, fa reimportare i modelli che Godot ha importato prima delle loro immagini: quelle restano chiuse nella scena, non compresse (cinque armi, da 98 a 2,6 MB su disco con texture ridotte).

## Il tetto del porto (1/1/2027, D-128 passo 5)

A ogni PR la CI conta quanto pesano sulla scheda le immagini e i modelli che la scena del porto carica. Sopra **3300 MB** la prova non passa, e il riepilogo elenca le voci cresciute o nuove, dalla più pesante.

```sh
godot --headless --path . res://tools/ci/scene_memory.tscn -- \
  res://src/levels/narrows_porto/zone/narrows_zone.tscn caricati.json
python3 tools/ci/scene_memory.py caricati.json            # confronta con tools/ci/scene_memory.json
python3 tools/ci/scene_memory.py caricati.json --scrivi   # salva il nuovo elenco
```

**Perché 3300.** La scheda ha 6144 MB. Il 30/12 il picco era 5486 e gli fps andavano bene; l'1/1 era 5786 e sono crollati: il totale deve stare sotto i 5450 circa.

| Voce | MB |
| --- | --- |
| Totale prudente sulla scheda | 5450 |
| Windows, altri programmi e driver (misurati 520-710, più margine) | -1050 |
| Immagini dello schermo in QHD, mappe delle ombre e ciò che l'elenco non vede | -880 |
| Resta per immagini e modelli | 3520 |
| **Tetto, con circa 200 MB di riserva** | **3300** |

La voce 880 è ricavata dalla lente dell'1/1 ed è la meno sicura: il tetto si ricontrolla dopo la prossima misura in QHD.

**Con il tetto superato:**

1. Si guarda la prima voce dell'elenco: è doppia, non compressa o caricata senza che si veda? Un modello che si vede solo a volte si tiene per percorso (`LazyScene`).
2. Un modello che non fa ombra, o che è già la sagoma per le ombre, ha `meshes/create_shadow_meshes=false` nel suo `.import`.
3. Abbassare la risoluzione di una texture o alzare il tetto lo decide Valerio.

Chi aggiunge cose sotto il tetto aggiorna l'elenco con `--scrivi` nella stessa PR, così la volta dopo si vede solo la crescita nuova.

**Le stanze contano intere.** Le texture che si caricano solo da vicino (`NearTextures`) entrano tutte nel conto, perché il tetto vale per il punto peggiore: il guadagno lontano dalle stanze qui non si vede. Vale anche per le stanze finte (`RoomSwap`): contano la stanza vera e le sue fotografie.

**Limiti del conteggio.** È calcolato dai file, non letto dalla scheda. Le immagini fatte dal codice, le ombre e lo schermo restano fuori. Le immagini estratte dai `.glb` contano come compresse: su una copia dove `import_compresso` non è stato lanciato il consumo vero è più alto. Confronto con la lente sul PC dell'1/1: 3749 MB contro 3747 (senza le luci delle stanze).

## Le luci delle stanze

I quattro `*_luce.hdr` non sono immagini normali: lo shader legge un punto per ogni vertice, quindi non si possono comprimere a blocchi né rimpicciolire. Si salvano in RGBE (`.hdr`), che Godot tiene a 4 byte per punto invece degli 8 dell'`.exr`: da 133 a 66 MB. Rispetto all'EXR l'errore è al massimo dello 0,4% dove la luce supera 0,01; nei punti più bui è al massimo di 0,00006, che non si vede. BC6H è scartato: errore medio del 6-10%, con punte oltre il 50%. Le scrive `tools/blender/narrows_porto/cuoci_luce.py`. Provato in Blender 5.3 il 2/1/2027 sulla rimessa: con lo stesso seme il file nuovo e il vecchio EXR coincidono entro lo 0,4%, e a 48 campioni la luce rifatta ha una media vicina a quella in gioco (scarto fra 0 e 9% secondo lo strato, rumore compreso).

## Limiti e punti aperti

- Un gioco esportato dopo un'importazione senza editor porta le texture non compresse: il passo va messo anche prima dell'export.
- I dieci file di partenza del terreno restano in memoria accanto alle copie di Terrain3D: 213 MB per terra, della sessione dei materiali.
- Pianure: `outcrop_slabs`, `outcrop_boulders` e `outcrop_crags` hanno fino a 161 copie identiche della stessa mesh, circa 106 MB.

## Ombre sprecate

La lente dei costi conta ora anche i triangoli delle ombre che nessuna parte della vista può raccogliere (`shadow_idle`), a 2560 di larghezza: borgo delle Pianure 23%, dall'alto 17%, piazza 24%, cantiere di Cedar Deep 24%.

## Fonti

- [Godot, Importing images](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_images.html)

## Ruvidità e occlusione in BC1

Eccezione a `high_quality=true` (2/1/2027): sedici `_orm` di `assets/art/environments/narrows_porto/` sono in BC1, metà memoria a pari risoluzione. Gli originali non cambiano; per tornare indietro si rimette `compress/high_quality=true` e si reimporta.

| Dove | Immagini | MB prima → dopo |
| --- | --- | --- |
| Esterni | pietra, arenaria, scisto, pietra con licheni, lastra, quercia argentata, stoccafisso, tela di sacco | 34,7 → 17,3 |
| Stanze | legno chiaro, rovere scuro, intonaco a calce, pietra scalpellata, legno calpestato, corda, terracotta, testa di ceppo | 110,7 → 55,3 |

Le righe delle stanze contano solo con la stanza vicina (`NearTextures`, `RoomSwap`): lontano dalle case il guadagno è quello degli esterni, 17,3 MB. Le altre restano in BC7 perché si vedrebbe o perché hanno il metallo: elenco, numeri e prova da superare nella [scheda](../tecniche/fluidita.md#ruvidità-e-occlusione-in-formato-leggero). Colori e normali restano sempre in BC7.
