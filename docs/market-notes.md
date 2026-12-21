# Note di mercato: giochi simili su Steam

21 dicembre 2026 · Analisi leggera, non una ricerca di mercato. La pubblicazione su Steam è rimandata (D-003): questo documento serve a decidere ambizione, scope e priorità, non a fissare un prezzo.

## Come sono stati raccolti i dati

Dal container non si raggiunge Steam (rete bloccata), quindi i numeri vengono dalle pagine aggregatrici di [wasdland](https://www.wasdland.com) lette il 21/12/2026, che riportano prezzo, recensioni e testi dei giocatori. Non sono verificati sulle pagine Steam. I prezzi visti sono scontati e quello "di listino" è il prezzo barrato dell'aggregatore. La mediana delle ore è quella dei recensori più attivi, quindi è più alta del giocatore medio. Prima di citarli in un documento pubblico vanno ricontrollati su Steam, SteamDB o SteamSpy.

## Giochi confrontati

| Gioco | Uscita | Listino (€) | Visto il 21/12 (€) | Recensioni positive | Mediana ore (recensori) |
| --- | --- | --- | --- | --- | --- |
| [Tunic](https://www.wasdland.com/game/tunic-553420) | 03/2022 | 28,99 | 14,49 | 91% su 16.739 | 19 |
| [Kena: Bridge of Spirits](https://www.wasdland.com/game/kena-bridge-of-spirits-1954200) | 09/2022 | 39,99 | 11,99 | 91% su 16.853 | 23 |
| [Sable](https://www.wasdland.com/game/sable-757310/) | 09/2021 | 24,99 | 6,24 | 86% su 5.378 | 24 |
| [Cult of the Lamb](https://www.wasdland.com/game/cult-of-the-lamb-1313140) | 08/2022 | 22,99 | 9,19 | 95% su 113.705 | 44 |
| [Hollow Knight](https://www.wasdland.com/game/hollow-knight-367520) | 02/2017 | 14,79 | 7,39 | 96% su 507.841 | 100 |
| [Outer Wilds](https://www.wasdland.com/game/outer-wilds-753640) | 06/2020 | 22,99 | non in sconto (copia del 03/11/2026) | 95% su 89.734 | non indicata (36-56 nei campioni) |
| [Spiritfarer](https://www.wasdland.com/game/spiritfarer-972660) | 08/2020 | 30,49 | 3,04 | 94% su 47.207 | 46 |
| [Monster Hunter: World](https://www.wasdland.com/game/monster-hunter-world-582010) | 08/2018 | 29,99 | 7,79 | 88% su 493.390 | 317 |

## Cosa i giocatori lodano

- **Arte e musica, in tutti.** Sono la prima lode di ogni scheda: l'identità visiva e sonora conta più della quantità di contenuti.
- **Esplorazione che premia la curiosità** (Tunic, Outer Wilds, Hollow Knight): segreti, scorciatoie, lore nell'ambiente.
- **Difficoltà percepita come giusta** (Tunic): le morti sono "colpa mia".
- **Un oggetto-libro come aiuto** (il manuale di Tunic) apprezzato sia come tutorial sia come enigma.
- **Dimensioni contenute**: i giochi da 20-25 ore (Tunic, Kena, Sable) hanno il 86-91%; quelli lunghi e rifiniti (Hollow Knight, Cult of the Lamb) arrivano al 95-96%.

## Cosa criticano

- **Inizio lento o poco guidato**: Hollow Knight ("difficile senza una mappa o una direzione"), Monster Hunter: World ("inizio lento e travolgente, curva ripida"), Tunic (comandi poco chiari all'inizio).
- **Meccaniche spiegate male**: Cult of the Lamb ("punisce chi non capisce le meccaniche").
- **Combattimento ripetitivo o debole**: Tunic (a tratti), Spiritfarer ("faccende", combattimento debole), Sable (nessun combattimento e missioni da fattorino).
- **Ritmo e riempitivi**: Spiritfarer e Sable (pigri o ripetitivi).
- **Bug, scatti e prestazioni**: Sable, Kena, Cult of the Lamb. Per un solo sviluppatore con una GTX 1660 Super come riferimento (D-009) è un rischio reale.
- **Menu goffi e controllo della mira** (Sable, Kena).

## Cosa ne ricaviamo per il progetto

1. **Il primo quarto d'ora è il rischio più documentato.** Quattro giochi su otto sono criticati per l'inizio: vedi le idee I-88..I-96 in [IDEAS.md](IDEAS.md).
2. **Meglio 15-25 ore ben rifinite che 50 vuote.** Il fascino di Tunic, Kena, Sable è nella cura, non nella durata. Coerente con "piccolo, denso, fatto a mano".
3. **Arte e musica sono il biglietto d'ingresso**: giustifica il tempo speso su stile (I-39, I-40, I-77) e sulle musiche a strati (I-11).
4. **Un oggetto-libro come guida è già premiato** (Tunic): il Bestiario come pagina d'aiuto riletta è nella stessa direzione.
5. **Bug e prestazioni costano recensioni.** Va previsto un tetto di scatti nel budget (D-009) e un pass di QA prima di qualunque uscita pubblica.
6. **Prezzo di listino plausibile per un titolo indie 3D di questo tipo: 15-30 €** (fascia osservata), da decidere solo quando Steam non sarà più rimandata.

## Limiti

Mancano vendite stimate, wishlist e quote di mercato; i campioni sono otto giochi scelti da me; Steam non è stato consultato direttamente. Un'analisi vera chiede SteamDB/SteamSpy e il confronto su titoli più vicini per genere (creature da catalogare in un mondo aperto).
