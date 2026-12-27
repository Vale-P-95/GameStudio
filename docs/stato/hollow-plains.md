# Hollow Plains

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Nascondiglio acceso (27/12):** la fossa del grano, scavata davvero nel terreno, si apre e dà la lama di coltro ([armi](../../design/mechanics/armi-oggetti-valuta.md#15-dove-si-trovano-le-armi-delle-terre)).
- **Scale e ingressi (27/12):** le terrazze della rupe delle grotte ora reggono Wren e le cinque scale si salgono; liberate le porte di vasaio, carradore, tintore e di una casa a schiera; collisioni aggiunte a mastio, fontana e altare ([controllo](../TECNICHE.md#controllo-degli-accessi), ripetuto nei test).
- **Pendii del colle (27/12):** erba secca, pietre ed erica al posto dell'argilla nuda sotto il grande arco, la piccionaia e sui fianchi; la rupe resta solo sotto la torre, dove è a picco ([tecnica](../TECNICHE.md#colle-di-zolla)). Prima e dopo: `production/qa/evidence/environments/pendii-e-rupi-2026-12-27.jpg`. Costo sul PC da misurare.
- **Superfici con volume (26/12):** intonaco ocra, argilla e pietra di campo sulle case; massi, lastre e rupi di arenaria con grana e strati. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Oggetti da vicino (26/12):** rifatti 37 arredi sciolti (botti, secchi, casse, sacchi, cesti, giare, sedute, attrezzi: gli stessi in tutte le terre) e staccionate, cartello, abbeveratoio, passerella e spaventapasseri. Stesso nome e stesso ingombro ([tecnica](../TECNICHE.md#oggetti-di-scena-da-vicino-a-doghe-vimini-e-funi)). Da fare: circa 60 tratti di staccionata finiscono senza il palo di chiusura e le traverse restano a sbalzo; le stanze hanno ancora i vecchi arredi.
- **Vita negli ambienti (26/12):** stendardi e insegne che seguono la raffica, piccioni attorno alla piccionaia, corvi sul villaggio vuoto, nibbi, pula e semi di cardo nell'aria, api alle arnie. Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- **Forme del borgo rifatte sulla tavola (26/12, secondo giro):** torre con facce calme, cima frastagliata, bocca aperta con solai e chiocciola; grande arco largo e intero dentro il muro; mura di cresta a blocchi con monofore; muri a secco chiari senza siepe; case nella collina con tetto a monticello (`house_hill` rifatta, `house_burrow` nuova con porta tonda: apre la stessa stanza di `house_wavy`); scalinata larga in primo piano (`stairs_borgo`); colle verde-dorato. Pezzi in `tools/blender/village_kit/late_plains_*.py`. Prima e dopo: `production/qa/evidence/environments/hollow-plains-forme-2026-12-26.jpg`. Restano: pendii di argilla nuda sotto l'arco, albero spinoso troppo scuro e senza foglie, casa a gradoni piu' tonda che nella tavola.
- **Ricomposta sulla tavola (26/12):** borgo sotto la rovina inquadrato come la sua tavola (`recompose_borgo.py`, che riscrive solo il colle): torre a destra sopra tutto, grande arco, mura che scendono, orto delle arnie a mezza costa, sorgente e ruscello, scala larga. Da fare: piazza (bisogna arretrare la fila sud di circa 8 m) e cortile dei mestieri (spostare il carradore). Prima e dopo: `production/qa/evidence/environments/hollow-plains-tavola-2026-12-26.jpg`.
- **Fiori diversi (27/12):** dieci specie nuove, ognuna a macchie dove crescerebbe davvero: papavero nel grano e lungo le strade, achillea nei prati secchi, salvia sui pendii, cicoria e timo sul bordo delle strade, malvone ai piedi delle case, margherita ruggine fra i massi, salcerella e ranuncolo lungo il torrente, campanula all'ombra dei boschetti ([tecnica](../TECNICHE.md#fiori-ritagliati-da-una-tavola-di-parti)). Quantità e posti in `hollow_plains_dressing.json` (regole con atlante `hollow_plains_meadow`). Prima e dopo: `production/qa/evidence/environments/hollow-plains-fiori-2026-12-27.jpg`. Costo sul PC da misurare.
- Cielo e sfondo lontano (26/12): nuvole stirate dal vento a fondo piatto e una seconda linea di tavolati nella polvere, oltre quelli modellati. Si regola in `tools/art/sky/ranges/hollow_plains.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Cortecce nuove con rilievo vero su tutte le querce, il pioppo, il mandorlo gli alberi secchi, il tronco caduto, il ceppo e le radici: [elenco](../../design/art/cortecce-per-terra.md). Fluidità sul PC da misurare.
- Mulino di pietra e primo granaio tondo visitabili (PR 756).
- Interni (26/12): si aprono le case a schiera del borgo (due stanze alternate) e i tre mulini di legno, dalla scala dietro. La tinozza dell'indaco è spostata di mezzo metro: chiudeva una soglia. Tutte le 45 porte hanno la soglia a terra e libera: corretti casa a gradoni, sala degli anziani, erborista, casa sul ponte (carro spostato) e casa del portone. Alla casa col cortile si entra dal cancello; il mulino accanto al bottaio è 1,8 m più a est, perché la scala finiva contro il muro. Scala di `inn_cellar` rifatta in pietra con ringhiera di ferro: imbocco e pianerottolo sono sgombri.
- Scale interne (26/12): tutte a misura di Wren. La locanda sbuca in un vano aperto nel soffitto; tintoria e granaio hanno rampe più dolci; nella grotta dell'erborista la scala è staccata dal muro. Controllo: `tools/godot/stairs_check.gd`.
- Granai e mulino, cisterna, botteghe, porta e case del borgo, mura e fontana a pietre ritagliate, carro a vela, sentiero della gola.
- Luce del cielo e memoria del suolo accese in qualità media e alta (PR 720, aperta).
- Luce portata verso le tavole, rivista due volte il 26/12: sole più basso (`noon_elevation` 32) che accende le facciate e getta ombre viola lunghe in piazza e nel cortile; terreno meno slavato, cielo più azzurro, luce delle 15.30 non più spenta, sera senza rosa.
- Chiome e foglie più piene e dettagliate da vicino: querce, cespugli, pioppo e mandorlo; l'albero spinoso ha ora foglie e chiome piatte come nella tavola ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Luce, ombra e nervature nelle chiome (querce, cespugli, albero spinoso): fatto, in attesa della misura sul PC ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- **Acqua (26/12, PR 840):** la cisterna mostra il fondo di terra e non ha più erba dentro, ruscelli limpidi.

## Decisioni e perché
- I muri di sostegno restano quelli vecchi: ritagliati perdevano carattere (PR 737); dal 26/12 quelli da 2,5 m del borgo sono pietre a secco chiare e distinte, come nella sua tavola, senza perdere il profilo irregolare.
- Ogni zona del borgo ha il suo file in data/zones, per lavorare in parallelo.

## PR
- Unite: 521, 692, 697, 711, 736, 737, 753 (pagliai, balle, covoni e girasoli rifatti).
- Aperta: 720.

## Problemi aperti
- Ombra che manca con antialiasing 2x: la PR 720 dice di non unire prima di averla corretta.
- Restano rari fotogrammi oltre 33 ms; lampi di luce segnalati e mai riprodotti.
- Il tunnel non porta ancora alla piazza; colori e luce più piatti della tavola.
- Millisecondi di mura e fontana non misurati sulla 1660 Super.

## Prossimo passo
Sbloccare la PR 720, poi misura in QHD.

## Dove leggere
- [livelli](../../design/levels/hollow-plains/)
- [misure](../tech/misure-prestazioni.md)
