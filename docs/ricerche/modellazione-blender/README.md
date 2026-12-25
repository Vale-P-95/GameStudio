# Tecniche di modellazione in Blender

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato o provato.** Non ripete il quinto giro di
[video](../video-youtube/README.md) (cortecce, kit modulari), né [addon](../addon-blender/README.md).

## Che cosa facciamo già (letto nel codice)

- Case e oggetti da script: conci a cuscino, assi smussate, tronchi irregolari (`tools/blender/hollow_plains_house_kit.py`: `stone`, `plank`, `log`).
- Creature e personaggi: base image-to-3D e rifinitura (`tools/creature_pipeline`), isole UV con xatlas.
- Normali pesate: le usano solo `library3d_pieces.py` e `rocks/make_vales_rocks.py`. Pochissimi script cuociono mappe da alto a basso.
- Difetti già visti sulle basi generate ([ERRORI.md](../../ERRORI.md)): dita fuse (E-120), viste caricate in ordine sbagliato (E-121), UV sovrapposte (E-123).

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Normali pesate sui pezzi smussati**: le facce grandi restano piatte e la luce gira solo sullo smusso, senza triangoli in più | una casa di Cedar Deep | Superfici più pulite, costo circa nullo (da verificare: possono aumentare i vertici agli spigoli netti) | Stessa vista prima e dopo, con luce radente; triangoli e memoria |
| 2 | **Cancello di controllo sulle basi generate**: vertici doppi, bordi aperti, pezzi staccati, UV sovrapposte, con la skill `blender-asset-qa` già nel progetto, prima di rifinire | prossimo vestito di Wren o prossima creatura | Meno difetti che arrivano nel gioco | Conteggi prima e dopo; difetti trovati da Valerio |
| 3 | **Da alto a basso per le rocce**: scultura o rimaglia fitta per codice, poi normale e curvatura cotte sul modello leggero (skill `blender-texture-baking`) | una parete di Eight Vales | Spigoli e strati leggibili senza triangoli | Confronto da 3 e 20 m; millisecondi e memoria |

## Fonti

- [Flusso mid-poly in Unreal 5](https://80.lv/articles/creating-assets-within-the-mid-poly-workflow-in-ue5/) (80.lv): smussi invece di bordi di sostegno, più fitti sulle parti che pesano sullo schermo, normali pesate, niente coppia alto e basso per gli oggetti fissi.
- [Blender 5.3](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/): per la modellazione porta Loop Tools e la Quad Sphere, per i pesi l'automascheratura. L'articolo non cita novità per UV e cottura delle mappe.
