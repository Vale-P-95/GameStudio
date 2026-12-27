# Grafica, prestazioni e bug

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Velatura (27/12), prototipo spento:** luce calcolata prima più una rete nostra per le ombre d'ambiente ([scheda](../TECNICHE.md#velatura-luce-calcolata-prima-e-piccola-rete), [ricerca e piano](../ricerche/velatura/README.md)). Provata nelle Pianure Vuote nel cloud. Prossimo passo: millisecondi e occhio sul PC, prima di unire la PR.
- **Superfici con volume nelle sette terre (26/12):** atlanti degli edifici con altezza vera, rupi, massi e dieci terreni rifatti ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)). Millisecondi in QHD da misurare sul PC.
- Nuvole e sfondi lontani cotti con la luce in tutte le terre (26/12): meno conti nello shader del cielo, circa 11 MB in più per terra, 69 in meno a Eight Vales. Millisecondi in QHD da misurare sul PC.
- Acqua di tutte le terre rifatta nell'aspetto (26/12): rive ferme e bagnate, fondali visibili, riflessi veri ([scheda](../TECNICHE.md#riva-ferma-e-acqua-limpida)). Costo in QHD da misurare. Dopo viene il movimento: onde nelle altre terre, scie, spruzzi, nuoto di Wren.
- Grafica automatica per ogni PC, controllo di memoria video, collaudatore automatico, libreria di 99 materiali.
- Ombre lunghe, ciuffi, chiome come volumi, luce nelle foglie, acqua e meteo vivi: fatti e SPENTI o in prototipo.
- In corso: aria con volume (732), rilievo vero, texture caricate quando servono.
- Case, rocce, oggetti e persone cambiano modello in dissolvenza, e nessun gruppo cambia più a pochi passi da Wren ([scheda](../TECNICHE.md#cambio-in-dissolvenza-fra-modello-vicino-e-lontano), PR 794). Misurato sul PC: nessun costo apprezzabile.
- Tutte le vernici di una terra si preparano durante il caricamento ([scheda](../TECNICHE.md#vernici-di-una-terra-preparate-in-caricamento)); nei momenti della trama la luce scivola in 5 secondi ([scheda](../TECNICHE.md#luce-che-scivola-nei-momenti-della-trama)); le case tengono il modello ricco fino a 29-34 m (7-14% di triangoli in più a Narrows); gli oggetti semplici fanno di nuovo ombra. Millisecondi da misurare sul PC.
- Geometria da vicino: sassi e foglie veri nelle Pianure, scaglie del Tarantasio. Prototipi pronti, fermi in attesa della misura in QHD ([stato](../../prototypes/geometria-fitta/STATO.md)).
- Tavolozza per terra, luce d'ombra dal cielo e sfumature senza bande: accese in cinque terre, costo in QHD da misurare (si confronta con `--no-land-grade`).
- Chiome e foglie più piene e dettagliate da vicino: 53 piante e 6 pezzi dei villaggi nelle sette terre; +5,6 MB di texture ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Ombre del sole morbide e ferme: il sole gira a ogni fotogramma con la griglia delle ombre agganciata (`SteadySun`), la penombra sfuma tra i due toni finiti. Accese in tutte le terre, costo in QHD sul PC nullo (27/12, Stillmere vista peggiore, 6 giri alternati: 18,40 → 18,30 ms, scheda video 17,92 → 17,84, memoria video uguale a 4284 MB) ([tecnica](../TECNICHE.md#ombre-morbide-che-non-tremano)).
- Terreno più leggero da lontano (27/12): oltre 10-30 m mescola meno strati, stessa immagine; letture di texture per punto da 14 a 4 nel borgo visto dall'alto, quasi uguali sulle strade. Acceso nella PR 864, millisecondi da misurare sul PC ([prova](../ricerche/velatura/altri-usi.md#prova-della-seconda-idea-togliere-letture-al-terreno)).
- Più fps disegnando meno punti (27/12): la tecnica nostra con i numeri imparati è più vicina al vero di FSR 2 a pari punti, soprattutto su erba e Wren, ma più morbida sulle pietre. Spenta. Sul PC in QHD, a Cedar Deep, con un quarto dei colori e i numeri di prima: villaggio 25,5 → 19,2 ms, torrente 18,5 → 12,9; versione nuova e FSR 2 da misurare ([classifica delle idee](../ricerche/velatura/altri-usi.md)).

## Decisioni e perché
- Obiettivo 1080p sotto 16,7 ms sulla GTX 1660 Super, memoria video sotto il tetto con Wren e armi in scena.
- Jolt attivo; Terrain3D resta alla 1.1.0 (D-054).
- Niente filtro carta (D-050).

## PR
- Unite: 297, 536, 650, 666, 696, 726, 728, 733, 741.
- Aperte: 251, 523, 732, 759.

## Problemi aperti
- Edera, muschio ed erbe che comparivano avvicinandosi a muri e case (E-200): i modelli lontani di tutti i pezzi delle sette terre si ricavano ora da quello vicino ([scheda](../TECNICHE.md#modello-leggero-ricavato-da-quello-ricco)) e un controllo li confronta su ogni PR. Sottobosco, salvia, stipa e grano ora tengono tutti i fili anche da lontano. Restano le chiome degli alberi grandi (lavoro sulle piante) e il bambù fitto, che si notano ancora un poco.
- Molte tecniche non sono mai state misurate in millisecondi sul PC.
- PR 523 (mipmap) e 251 (skill) aperte da giorni.
- Collaudatore automatico (PR 666): l'uso automatico sul PC non è attivo.
- Difetti di posizionamento ancora aperti (ambienti/oggetti-sospesi nella cartella condivisa).

## Prossimo passo
Un giro unico di misure sul PC, poi decidere quali tecniche accendere.

## Dove leggere
- [tecniche](../TECNICHE.md)
- [errori](../ERRORI.md)
- [misure](../tech/misure-prestazioni.md)
- [memoria texture](../tech/memoria-texture.md)
