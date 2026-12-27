# Floe

Stato al 26/12/2026, sera (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Attacco al suolo (27/12):** la neve sale fino a mezzo metro sulla base dei blocchi di ghiaccio e a una spanna su tende, casse e pali, con un bordo irregolare ([tecnica](../TECNICHE.md#attacco-al-suolo-di-muri-e-oggetti)). Si regola nel blocco `foot` di `src/levels/floe/data/floe_dressing.json`. Costo sul PC da misurare.
- **Specchi di ghiaccio nero (27/12):** riempiono solo il terreno basso del loro posto, e dove il basso è poco non ci sono (`POND` in `floe_world.gd`): quello presso x -34, z -120 copriva una cresta alta quasi quattro metri e pareva mare dipinto sulla neve.
- **Scale e ingressi (27/12):** nessuna scala o porta da correggere; collisioni aggiunte a collina di neve, archi, sperone e rupe del faro ([controllo](../TECNICHE.md#controllo-degli-accessi), ripetuto nei test).
- **Superfici con volume (26/12):** pelli cucite, legno scrostato e pietra di campo; rupi e massi con licheni e fratture, neve battuta con impronte. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Terzo passaggio sulla tavola (26/12):** rifatti da vicino grotta e sperone (labbro di ghiaccio, roccia bruna con volume dalla libreria), falò basso di pietre con la neve sciolta attorno, due sedute di tronchi con pelli (`floe_fire_seats_a/b`), stenditoi, slitta e legna con neve modellata al piede. In primo piano a destra due affioramenti (`floe_outcrop_a/b`), massi con erba secca e blocchi di ghiaccio al posto di quattro pezzi piccoli. Pezzi in `late_floe_{rupe,fuoco,primopiano}.py`, posti in `tavola.py`. La brina comune non copre più falò, sedute, legna e slitta (`KitLibrary.SWEPT`). Prima e dopo: `production/qa/evidence/environments/floe-alla-tavola-3-2026-12-26.jpg`. Restano lontani: la grotta meno accesa della tavola, la roccia molto scura al tramonto, la casa di zolle poco sepolta. I blocchi di ghiaccio a destra della grotta non fermano Wren. Costo sul PC da misurare.
- **Dal collaudo a piedi (26/12):** il pianerottolo di ghiaccio a nord ora è solido anche sotto, lo stenditoio delle cinghie ferma Wren per tutta la sua larghezza, e le racchette non stanno più sul sentiero `north_shelf`.
- **Vita negli ambienti (26/12):** gabbiani sulla baia e sul faro, corvi al campo, zigoli e lepri bianche, brina che luccica, neve fine, pelli e bandiere mosse dal vento. Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- **Secondo passaggio sulla tavola (26/12):** campo raccolto attorno a un solo falò basso (`tavola.py`): quattro tende più grandi ad arco, casa lunga a (-2,2; 16,4) girata di 32° e a scala 1,2, casa di zolle a (9,4; 27,8), due stenditoi, una slitta, 82 pezzi sparsi in meno; la scala dello sperone si legge contro il cielo e la riva scende in diagonale. Restano lontani dalla tavola: colori più caldi e chiari (luce), striscia di ghiaccio blu della vernice comune, neve sul tetto di zolle.
- **Ricomposta sulla tavola (26/12):** campo inquadrato come la tavola 10. Baia di mare accanto alle tende (`baia.py`), sperone con scala di lato, vedetta e grotta in un solo pezzo (`rupe.py`, `floe_rupe_spur`), casa lunga, casa di zolle vicina al fuoco, primo piano libero (`campo.py`). Il banco del pesce sta ora all'ingresso della strada del ghiaccio, il molo è 13 m più vicino alle tende. Resta diversa la roccia vicina allo sperone, ardesia invece che bruna (`floe_rock`). Prima e dopo: `production/qa/evidence/environments/floe-tavola-2026-12-26.jpg`.
- Ghiacciaia (26/12): si esce un passo prima, dove la cupola lascia ancora posto alla testa.
- Cielo e sfondo lontano (26/12): montagne nere e innevate a est, costa bianca e bassa oltre il mare, strisce di nubi basse. Si regola in `tools/art/sky/ranges/floe.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Cortecce nuove con rilievo vero sul pino gelato e su alberi morti, albero delle campane, betulla e salice nano: [elenco](../../design/art/cortecce-per-terra.md).
- Riva dei cacciatori (16 pezzi), memoria del suolo all'accampamento, luoghi con una funzione (PR 762).
- Interni di avamposto e ghiacciaia arredati e visitabili (PR 756).
- Interni (26/12): casa lunga di ossa e officina delle slitte, dalla tavola approvata. L'officina sta dietro la porta delle due case di zolle: la rimessa `floe_sled_shop` è aperta e non ha porta. I sacchi davanti alla ghiacciaia a est sono spostati di 1,3 m: coprivano la soglia.
- Le ombre sulla neve si leggono (26/12): prima erano quasi bianche ([tecnica](../TECNICHE.md#ombre-morbide-che-non-tremano)).
- Banchisa a mosaico, segnale di fuoco, campo ricomposto per funzioni; primo piano riempito per gruppi e orme lungo i giri dei paesani (`extra_vita.py`, `tracks()` in `gen_camp.py`).
- Crepaccio di marea fra villaggio e piano alto, dal concept della mappa; i 15 sentieri restano percorribili (PR 774).
- Luce portata verso le tavole, rivista due volte il 26/12 sul campo ricomposto: sole basso d'inverno (`noon_elevation` 30), cielo del tramonto azzurro con nuvole dorate, case e roccia non più blu scure; neve color pesca dove batte il sole basso, blu nell'ombra, nuvole calde al tramonto, mattina senza malva.
- Chiome e foglie più piene e dettagliate da vicino: pino gelato e mirtillo rosso ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Luce, ombra e nervature nelle chiome (pino gelato, betulla): fatto, in attesa della misura sul PC ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- **Acqua (26/12, PR 840):** riflessi più netti di barca e ghiaccio, luccichio del sole sulle onde al posto delle stelline.

## Decisioni e perché

## PR
- Unite: 474, 718, 753, 762, 771.
- Aperta: 774 (crepaccio).

## Problemi aperti
- Costo sulla GTX 1660 non misurato (rimessa 74.733 triangoli da vicino).

## Prossimo passo
Misurare la memoria su scheda vera.

## Dove leggere
- [livelli](../../design/levels/floe/)
- [luoghi con funzione](../../design/mechanics/luoghi-con-funzione.md)
