# Scrivenhold e castello di Wyrmcrest

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Canale e casa della chiusa (27/12):** lastre di calcare larghe coprono lo scalino del terreno lungo le due sponde, i ponti hanno un piano di lastre sfalsate invece che di strisce simili ad assi, e in fondo al canale c'è la casa chiusa del guardiano (`hold_sluice_house`) al posto di una facciata vista da dietro. Da misurare sul PC.
- **Archivi a ovest (27/12):** le tre facciate dell'archivio, le case degli studiosi, la torre dell'indice, la porta, la sala di copia e la nicchia del chiostro non hanno più lastre arancioni: stanze vere dietro i vetri a losanghe, e un chiarore che sfuma dove la stanza non ci sta (torrette). Dalla sala di copia le finestre del retro mostrano il cielo. Da vicino le facciate hanno quasi un terzo di triangoli in meno, le case da un quinto a un terzo in più. Costo sul PC da misurare.
- **Attacco al suolo (27/12):** lo sporco della strada sale al piede dei muri e la giunta col selciato è in ombra ([tecnica](../TECNICHE.md#attacco-al-suolo-di-muri-e-oggetti)). Si regola nel blocco `foot` di `src/levels/scrivenhold/data/scrivenhold_dressing.json`. Costo sul PC da misurare.
- **Finestre del mercato (27/12):** case, ali con portico, casa d'angolo, case di carta e delle lampade, casa del mulino e Cancelleria hanno le stesse finestre dei palazzi in piccolo (`town_small`): stanza vera dietro i vetri, cornici di pietra a spacco o di legno, persiane colorate su tre edifici. Nelle botteghe dei cartai una lampada appesa ha preso il posto del disco arancione. Stessi triangoli (la Cancelleria ne ha 38.000 in più da lontano), +7 MB di modelli, nessuna texture. Botteghe del mercato e archivi a ovest hanno ancora i vetri piatti.
- **Palazzi rifatti (27/12):** dietro i vetri accesi ci sono stanze vere (scaffali, scrittoi, quadri, tende), finestre diverse per piano e per palazzo, persiane a stecche aperte, accostate o chiuse. I retri hanno porte di servizio, finestre di scala, canne fumarie, pluviali, ballatoi e botole per le balle di carta. Nella porta degli archivi i libri sono volumi interi su palchetti. Tre varianti in più (`hold_palazzo_800_a2`, `b2`, `c2`). Prima e dopo: `production/qa/evidence/environments/palazzi-scrivenhold-2026-12-27.jpg` ([tecnica](../TECNICHE.md#stanze-vere-dietro-le-finestre)). Restano con le finestre di prima le case del mercato e le ali della Cancelleria.
- **Scale di pietra (27/12):** scalinata del viale, scale di piazza, basamenti e lastricati hanno la pietra lavorata a misura uguale nei due versi (`loose_stone.py`): prima, stirata sui gradini lunghi, pareva legno. La linea di contorno dei pezzi `hold_*` è bruno scuro (`LAND_INKS`): quella comune faceva righe arancioni fra i gradini. Restano con la vecchia superficie `hold_stairs_360`, `hold_arch_steps_*` e la scala della terrazza, che sono soprattutto muri.
- **Levante e case che poggiano (27/12):** le tre case dietro il giardino dell'orologio erano sollevate di 2,8 e 7,6 m; ora stanno a terra, come le mura di levante, l'ala d'angolo del mercato e la seconda rampa dei lampionai. I salti di 3,6 e 7,6 m hanno muri con balaustra; due scale e un androne uniscono giardino, cortile del mercato e vicolo delle mura. Riempita la fossa davanti alle case degli archivi. Il muro di 4,8 m del chiostro resta: si passa col montacarichi dei libri. Prima e dopo: `production/qa/evidence/environments/scrivenhold-case-poggiate-2026-12-27.jpg` ([controllo](../TECNICHE.md#controllo-degli-accessi)). Costo sul PC da misurare: 44 pezzi in più, nessun modello nuovo.
- **Scale e ingressi (27/12):** tolte tre scale appoggiate ai muri del cortile dell'archivio, che non portavano a niente; impalcature e telaio si salgono, con piani solidi e botole ([controllo](../TECNICHE.md#controllo-degli-accessi), ripetuto nei test).
- **Pezzi sospesi (26/12):** controllati tutti gli edifici: riattaccati pinnacoli, colmi, maniglie, lanterne e travi di 28 modelli `hold_*`, stessi triangoli. Restano: la trave di `hold_mill_house` corretta solo nel `.glb` (rigenerandola torna una fessura di 5 cm), una maniglia di `hold_corner_house` nel LOD2, i vetri rovesciati negli archi di `hold_archive_front_*`.
- **Superfici con volume (26/12):** calcare e ardesia scalpellati sui palazzi, cubetti del viale posati a mano, mosaico delle piazze e prato nuovi. Alcune bugne restano striate: la loro UV nel modello è stirata. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Oggetti da vicino (26/12):** rifatti paletti di ghisa, cippi col sigillo, forzieri, carte, cippi con catena, colonna con campana e bacile delle ceneri, stesso ingombro ([tecnica](../TECNICHE.md#oggetti-di-scena-da-vicino-a-doghe-vimini-e-funi)).
- **Vita negli ambienti (26/12):** piccioni sulla torre dell'orologio e in piazza, corvi della Cancelleria, stendardi del castello e tende del mercato con stoffa simulata. Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- **Viale più vicino alla tavola 07 (26/12):** il palazzo di fondo (`hold_chancellery`) ha portico, timpano, ali con mansarda, padiglioni e torre a gradoni, fronte 46 m; le gallerie (`hold_sky_gallery_long`) poggiano su un arco sottile con mensole a gradoni; tolte le strisce color ceralacca dal selciato del viale. Restano diversi: ali più corte (la piazza è larga 46 m), loggia delle gallerie buia di notte (manca una luce in punta). Prima e dopo: `production/qa/evidence/environments/scrivenhold-viale-2026-12-26.jpg`.
- **Ricomposta sulla tavola (26/12):** viale (tavola 07) e mercato (tavola 08). L'acquedotto non copre più la Cancelleria, che ha l'orologio ed è più grande; due gallerie coperte lunghe; palazzi con un piano in più; fontana fra i banchi con due scale. Resta diversa la torre del mercato, più tozza. Prima e dopo: `production/qa/evidence/environments/scrivenhold-tavola-2026-12-26.jpg`.
- Montagne lontane (27/12): la foschia copriva il rilievo già cotto e restavano sagome azzurre. `air` da 2,2 a 0,4 e `mist` da 0,55 a 0,4: si vedono pareti, neve e boschi, senza costo. Prima e dopo: `production/qa/evidence/environments/scrivenhold-montagne-2026-12-27.jpg`.
- Cielo e sfondo lontano (26/12): masse di nubi cariche, colline boscose e catena viola strappata. Si regola in `tools/art/sky/ranges/scrivenhold.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Luce portata verso le tavole, rivista il 26/12: notte blu profondo con ambra, nuvole notturne leggibili, facciate meno nere, mercato con cielo più azzurro (`scrivenhold_light_presets.json`). Costo in QHD da misurare.
- Cortecce nuove con rilievo vero su il tiglio con le lanterne e sugli alberelli in vaso, sulle viti e sulle edere: [elenco](../../design/art/cortecce-per-terra.md).
- Bottega dei cartai visitabile, con stenditoio al piano di sopra (PR 756).
- Interni (26/12): stanza del guardiano della chiusa (`hold_mill_house`) e alloggio dei copisti dietro quattro porte delle ali lunghe (`scrivenhold_rooms.json`). Le altre case restano chiuse.
- Cartai, scalinata dei lampionai, archivi a ovest, borgo; chiostro, montacarichi e torre con una funzione (PR 762).
- Chiome e foglie più piene e dettagliate da vicino: tiglio con le lanterne, fiore d'argento e vite a trombe ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Luce, ombra e nervature nelle chiome (tiglio con le lanterne, cespugli): fatto, in attesa della misura sul PC ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- **Acqua (26/12, PR 840):** il getto della chiusa ha fili d'acqua invece di una macchia bianca, bordo del canale più morbido.

## Decisioni e perché
- Il montacarichi aspetta Wren se è sotto e si chiama dai due capi.

## PR
- Unite: 702, 752, 762.

## Problemi aperti
- Da confermare: ricette a lotti della fonderia e prezzi di vendita (PR 762).
- Fluidità in QHD del castello mai misurata (1,6-3,3 milioni di triangoli nelle viste esterne).

## Prossimo passo
Misura in QHD del castello quando il PC è libero.

## Dove leggere
- [livelli](../../design/levels/scrivenhold/)
