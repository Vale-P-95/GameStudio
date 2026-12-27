# Stillmere e la Sentina di Wyrmcrest

Stato al 27/12/2026, ore 17 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Dalla palude al castello, giocando (27/12):** al castello di Wyrmcrest si arriva a piedi, in fondo alla strada della rocca, o in barca dal pontile del villaggio; dalle due banchine una porta scende nella Sentina. Si torna indietro dagli stessi punti. Le due terre non stanno mai in memoria insieme. Punti e testi: `src/levels/travel/data/passages.json` e chiavi `UI.PASSAGE.*`. Immagini: `production/qa/evidence/stillmere-castello-2026-12-27.jpg` ([tecnica](../TECNICHE.md#scambio-di-terra-con-le-raccolte-svuotate)). Tempi e memoria sul PC da misurare.
- **Scale e ingressi (27/12):** le scale delle case partono da una pedana sull'acqua e arrivano al ballatoio; tolte quelle appese a torre e vedetta; porte libere. Scendendo da una scala sopra un pontile Wren si ferma sulle assi. La torre non ha più una parete invisibile davanti alla porta ([controllo](../TECNICHE.md#controllo-degli-accessi), ripetuto nei test).
- **Superfici con volume (26/12):** calce di palude con macchie e scrostature, pietra di campo; massi erratici e rupi con grana, torba nuova. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Vita negli ambienti (26/12):** cinque gru, moscerini sull'acqua, reti e lanterne che dondolano; animali ridotti da 174 a 65 e al massimo 15 svegli insieme (erano 48). Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- **Forme del villaggio rifatte sulla tavola (26/12, secondo giro):** torre che pende con traliccio e cappello alto, pontili con pochi pali sottili, scafi neri con l'apertura ad arco, tre case, affumicatoio a finestre tonde, barche, nasse e canne solo ai bordi (`late_still_*.py`). Torre e pontili provati a piedi. Prima e dopo: `production/qa/evidence/environments/stillmere-forme-2026-12-26.jpg`. Liberate due scale a pioli segnalate dal collaudo: affumicatoio e casa in (-233; 126). Resta, già presente prima: la discesa dal santuario si ferma contro una roccia.
- **Villaggio ricomposto sulla tavola 05 (26/12):** scafo nero al centro, due case alte dietro, affumicatoio a destra, torre storta in fondo, acqua con le barche fra le case. Solo pezzi spostati, girati, scalati o tolti (`tavola_villaggio.py`): nessun modello e nessuna texture in più, triangoli in calo fra il 9 e il 12%. La torre si sale fino in cima. Prima e dopo: `production/qa/evidence/environments/stillmere-tavola-2026-12-26.jpg`.
- Cielo e sfondo lontano (26/12): banchi di nuvole lunghi e morbidi, boschi bassi in fasce sempre più chiare fino alle colline. Si regola in `tools/art/sky/ranges/stillmere.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Cortecce nuove con rilievo vero su tutti gli ontani, i salici (anche quello dei desideri) e il mirto: [elenco](../../design/art/cortecce-per-terra.md). Fluidità sul PC da misurare.
- Terra giocabile con menu di partenza, prime scene, suolo mosso, sentieri vestiti, incontro con il kelpie alle Whisper Reeds, scrigni posati.
- La Sentina (dungeon di Wyrmcrest) ha ambienti interni ed esterni, archi fioriti e intagli (PR 734 e 752).
- Acqua bassa sotto le palafitte (`village_fen.py`), due case a scafo su pali, torbiera con pontile e barca (`extra_still.py`).
- Luce portata verso le tavole, rivista due volte il 26/12: di mattina presto il sole sorge accanto alla torre (`sun_turn` 28), il pontile è dorato e le ombre viola, non più brune; terreno più chiaro, sera senza rosa salmone, pontile leggibile di notte.
- Chiome e foglie più piene e dettagliate da vicino: salici, ontani, farfaraccio, mirto e ranuncoli ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Luce, ombra e nervature nelle chiome (ontani, querce, salici): fatto, in attesa della misura sul PC ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- **Acqua (26/12):** case, reti e lanterne si specchiano, la riva è bagnata e non avanza più di metri, i bassifondi si vedono. Conservati il blu scuro, le onde e la scia del sole del lago aperto (`LAKE_LOOK` in `stillmere_world.gd`).

- Memoria: le texture 4K dei modelli lontani lasciano la scheda e tornano prima che si veda (`TextureReach`, [scheda](../TECNICHE.md#texture-4k-solo-da-vicino)). Sul PC le viste hodag, approdo e villaggio scendono da 4,23 GB a 3,25-3,62, stessa immagine. Il picco del caricamento non cambia. I millisecondi vanno rimisurati dopo la correzione del 27/12 (PR 806).
- Riflessi dell'acqua con meno conti per punto, stessa immagine: aiuta dove l'acqua riempie lo schermo, come dal kelpie. Millisecondi da misurare.

## Decisioni e perché
- Meccaniche del dungeon rimandate, nessuna scelta della leva nella Gola, nessun legame con inchiostro o trama nelle tavole (Valerio; finora scritto solo negli appunti del thread).
- La scena 1.3 (sangue nero) resta fuori finché la trama non è decisa.

## PR
- Unite: 477, 532, 558, 734, 752, 753, 771.

## Problemi aperti
- Villaggio dall'alto (vista `village`, luce `dawn_fog`): 23,3 ms di scheda in QHD la notte del 26/12 sul PC, 25,1 al 95%; hodag 19,8. Il tetto è 16,7. È un'inquadratura diversa dalle cinque ad altezza di strada misurate a 16,4-16,95 ms, quindi non è un peggioramento. Conta nel cloud: 2,6 milioni di triangoli a schermo, 3,2 milioni e 3903 disegni nelle ombre, come all'approdo.
- Approdo: l'ombra del sole fa 3773 disegni e 3,49 milioni di triangoli, contro 1102 e 2,80 milioni della vista (conteggio nel cloud). Segnalato al lavoro sulle ombre.
- Kelpie: in 1080p il limite di 16,7 ms è rispettato in media (16,1) e al 95% (16,7), non al 99% (26,1: picchi isolati, causa non cercata); in QHD no (23,4 di media, 29,7 al 99%). Picco di memoria video 4864 MB in 1080p e 5412 in QHD su 6144. Manca il confronto in QHD con la stessa scena senza kelpie: `tools/godot/kelpie_shots.tscn` misura solo la scena con lui.
- Sentina non misurata in QHD (PC). Da misurare anche il viaggio Stillmere-castello e ritorno: durata del caricamento e memoria video dopo ogni scambio.
- Nel disegno il castello si raggiunge dopo M-03 e la Sentina nel capitolo 9: oggi strada, barca e porte sono sempre aperte, per poterli giocare. Quando le missioni saranno nel gioco vanno chiuse fino a quei momenti.
- Video della partenza mai mandato a Valerio.
- Lavatoio, reti e nasse accanto al molo sopra l'acqua (controllo di posizionamento, PR 696).

## Prossimo passo
Misurare in QHD la zona del kelpie con e senza di lui, poi cercare i picchi; memoria della posa sul kelpie (thread delle tecniche di animazione). Dopo le meccaniche: suoni, rifiniture del boss.

## Dove leggere
- [level design](../../design/levels/stillmere-level-design.md)
- [Sentina](../../design/levels/stillmere/dungeon-sentina-wyrmcrest.md)
- [incontro con il kelpie](../../design/mechanics/incontro-kelpie.md)
