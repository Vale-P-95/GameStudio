# Alleggerire il gioco senza perdere qualità

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato, provato o misurato di nuovo**: i numeri sono quelli già nel repo.
Non ripete [ottimizzazione](../../tech/ottimizzazione-godot-gtx1660.md), [tecniche nuove](../../tech/tecniche-nuove-rendering-2026-12.md) e [memoria texture](../../tech/memoria-texture.md).

## Da dove si parte (misure del repo)

| Misura | Valore | Fonte |
|---|---|---|
| QHD, scheda grafica: arrivo / borgo / borgo dall'alto / piazza dall'alto | 17,1 / 19,8 / 24,9 / 23,9 ms | tecniche-nuove-rendering, PR 638, 24/12 |
| Gola di Eight Vales, 1080p | 17,0 ms, di cui decorazione 5,2, oggetti 2,9, ombre 2,8; 2822 chiamate di disegno | nota-stato-ottimizzazione, 23/12 |
| Triangoli d'ombra che nessuna parte della vista raccoglie | borgo delle Pianure 23%, dall'alto 17%, piazza 24% | memoria-texture |

Le misure di riferimento del repo sono a 1080p; quelle in QHD sforano i 16,7 ms di 3-8 ms nei borghi. **Le prove qui sotto da sole non bastano a colmarli**:
la leva grande già misurata è la risoluzione del 3D (metà dei pixel per lato: -4,7 ms nella gola), che però cambia l'immagine e va approvata.

## Già in uso, da non riproporre

Ombra del sole a 8 letture, facce nascoste tolte, lanciatori d'ombra semplificati (`SHADOWS_ONLY` in alberi, dirupi, decorazione, case),
distanze di visibilità, MultiMesh, BC7, dissolvenza in lontananza. Scartati: precisione adattiva (0 ms).

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Spegnere le ombre che non si vedono mai.** La lente dei costi le conta già (`shadow_idle`): elencare i primi oggetti e togliere o ritardare la loro ombra | borgo e piazza delle Pianure | Stima, non misura: al massimo qualche decimo di ms; le ombre intere valgono 2,8 ms nella gola | Stessa vista prima e dopo, tre giri (rumore 0,8 ms), differenza fra immagini |
| 2 | **Meno chiamate di disegno per le copie identiche.** Unire in MultiMesh le mesh ripetute (nelle Pianure `outcrop_slabs`, `outcrop_boulders`, `outcrop_crags` avevano fino a 161 copie ciascuna) | Pianure, poi la gola | Circa 106 MB di memoria video (misurati dalla lente); millisecondi di CPU da misurare | Lente dei costi e `verify_vram`; CPU di render. Prima controllare che non sia già stato fatto |
| 3 | **Occlusione anche nei borghi.** Oggi `use_occlusion_culling` si accende solo a Scrivenhold; case e pareti come occlusori fissi | borgo, vista a piedi | Sconosciuto: può essere nullo dall'alto e costare CPU | Stessa vista con l'opzione accesa e spenta, millisecondi di CPU e GPU |

## Fonti

- [Decima: visibilità di Horizon Zero Dawn](https://www.guerrilla-games.com/media/News/Files/GCAP2017_DecimaVisibility.pdf) (Guerrilla, 2017): le ombre si interrogano a parte, con un dettaglio più lasco, e i gruppi si formano per forma e shader. Conferma la direzione delle prove 1 e 2.
- [Ombre di Cyberpunk 2077](https://history.siggraph.org/learning/shadows-optimizations-in-cyberpunk-2077-by-dybisz-and-witanowski) (SIGGRAPH): letto solo il riassunto (scarto degli oggetti e mappe d'ombra tenute in memoria). Le ombre tenute in memoria chiedono un Godot compilato da noi, già rimandato.
- [Documentazione di Godot 4.7](https://docs.godotengine.org/en/4.7/tutorials/performance/optimizing_3d_performance.html) e [note della 4.7](https://godotengine.org/releases/4.7/): dal cloud la documentazione arriva senza il testo; nelle note lette non c'è una novità di rendering che ci faccia guadagnare sulla nostra scheda.
