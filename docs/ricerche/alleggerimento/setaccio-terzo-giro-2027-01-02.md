# Terzo giro in cerca di sprechi nel porto (2/1/2027)

Chiesto da Valerio. Qui c'è ciò che è stato guardato, con i numeri, anche quando non c'era niente da togliere.
Misure fatte in cloud, salvo dove è scritto PC. I MB vengono dalla lente della memoria dell'1/1/2027.

| Cosa | Trovato | Esito |
| --- | --- | --- |
| Laccio delle Hollow Plains | l'avvio lo preparava anche nel porto, dove Wren non lo porta: circa 26 MB di texture | corretto: si prepara solo per chi lo ha alla cintura |
| Lampo del temporale | la sua luce, un secondo sole, restava accesa per tutta la pioggia | corretto: accesa solo durante il lampo. Nel porto di oggi non piove mai, quindi il guadagno arriverà con la pioggia |
| Vecchio porto e mappa intera | mancavano le orme ([errore](../../errori/E-270102-orme-assenti-sulla-mappa-intera.md)) e la mappa dei tetti | orme rimesse; tetti qui sotto |
| Orme sulla sabbia | 48 orme: 0,05 ms per passo di gioco sul processore; sulla scheda 0,02 ms con le orme lontane (PC, 29/12) | niente da togliere; orme vicine da misurare sul PC |
| Script a ogni fotogramma | 0,4 ms in tutto | niente da togliere |
| Suoni | 31 suoni continui: al massimo 1,1 ms ogni sessantesimo di secondo, su un processo a parte; circa 20 MB di file | niente da togliere |
| Scatti alla prima volta | nelle camminate sul PC dell'1/1 il fotogramma più lungo è di 37 ms; primi passaggi con scatti: 7 righe su 124 | nessun lavoro ora; da riprovare sul PC con la memoria degli shader vuota |
| Trasparenze sovrapposte | in cloud non si misurano | da misurare sul PC |
| Immagini più fini del necessario | circa 280 MB fra orto, rocce, cortecce, tele e legni | ridotte tutte con il sì di Valerio (D-133) |

## Prima di accendere la pioggia nel porto

`porto_tetti.bin` dice alla pioggia dove c'è un tetto, ma copre solo il vecchio porto: 96 m a partire da x −36, z −60.
Cantina, cava, relitto, corderia e belvedere ne restano fuori: lì pioverebbe anche al chiuso.
Oggi non si vede, perché `porto_luci.json` non ha pioggia. La mappa va rifatta sulla mappa intera insieme alla pioggia.

## Immagini dei materiali ridotte (D-133)

**Valerio ha scelto di ridurle tutte il 2/1/2027.** La misura si imposta nel file `.import` (`process/size_limit`) e l'originale non cambia: per tornare
indietro basta rimettere 0. Contate dopo l'importazione: 29 immagini da 347 a 79 MiB, cioè 281 MB in meno. Fps e memoria sul PC da misurare.
[Confronto](../../../production/qa/evidence/narrows-porto/immagini-materiali-ridotte-2027-01-02.jpg).

Prova in cloud a 2560 × 1440: ogni materiale su una parete piana, con la densità che ha nel porto (il quarto più stirato delle
superfici), immagine intera e dimezzata. "Differenza" è la parte di pixel che cambia di oltre 8 livelli su 255.

| Immagini | Ora → dopo | MB liberati | Differenza a 1 m | Differenza a 0,5 m |
| --- | --- | --- | --- | --- |
| Foglie dell'orto | 4096 → 1024 | 42 | non provata | 0% (a circa 0,4 m, due piante) |
| Quercia argentata | 4096 → 2048 | 34 | 0% | 0% |
| Corteccia | 2048 → 1024 | 8 | 0% | 0% |
| Scisto, arenaria, pietra con licheni, terra dell'orto | 4096 → 2048 | 34 ciascuna | 0% | 23, 23, 14, 5% |
| Cortecce gomena, leccio, corbezzolo | 2048 → 1024 | 8 ciascuna | 2-4% | 19-26% |
| Tela di sacco, legno di barca, legno | 2048 → 1024 | 13 ciascuna | 0-1% | 34, 6, 13% |

**Ricontrollate nel porto le prime tre righe:** foglie dell'orto e quercia argentata (76 MB) restano uguali a occhio a 1 m e a 0,5 m. La corteccia di pino
no: alla base di un tronco, a mezzo metro, perde circa metà della grana fine. Quindi non conta fra le identiche.
Limiti: un solo punto per materiale, luce di mezzogiorno; erba e piante mosse dal vento cambiano da una foto all'altra.
