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

## Aggiornamento: indie con bestiario e folklore, 2025-2026 (21/12/2026)

Seconda lettura, questa volta direttamente dalle pagine Steam (raggiungibili con lo strumento di lettura web; copie con data di lettura tra 20/10 e 18/12/2026). **Wishlist: Steam non le pubblica**, quindi non esistono stime affidabili dalle sole pagine. Come indicatore grezzo si usano le recensioni (un titolo con poche decine di recensioni è piccolo; con migliaia è un successo di nicchia). Regole empiriche che convertono le recensioni in copie vendute esistono, ma qui non sono verificate e non le applico. Per le wishlist vere serve il pannello Steamworks del nostro titolo, quando ci sarà (D-003).

Scheda con il metodo di `analisi-giochi-riferimento`: fatti verificati sulla pagina, poi cosa ne prendiamo, poi il rischio di somiglianza.

| Gioco | Uscita | Prezzo | Recensioni | Tag principali | Cosa è |
| --- | --- | --- | --- | --- | --- |
| [Volkolak: The Will of Gods](https://store.steampowered.com/app/2499040/Volkolak_The_Will_of_Gods/) (Volk Team) | accesso anticipato 22/08/2025, uscita 24/08/2026 | 15,99 $ (9,59 $ in saldo) | 86% su 386 | Metroidvania, Souls-like, Action-Adventure, Story Rich, Hand-drawn, Dark Fantasy | Fantasy slavo 2D disegnato a mano |
| [One-Eyed Likho](https://store.steampowered.com/app/2346840/OneEyed_Likho/) (Morteshka) | 28/07/2025 | 19,99 $ (4,99 $ in saldo) | 93% su 1.271 | Mythology, Adventure, Atmospheric, Story Rich, Lore-Rich, Stylized, Cinematic | Avventura in prima persona da una fiaba slava, 4-5 ore, bianco e nero |
| [Astra Bestiary](https://store.steampowered.com/app/3529090/) (Bicho Feo) | 03/11/2026 | 19,99 $ | 96% su 28 | Creature Collector, JRPG, Open World, Exploration, Pixel Graphics | Cattura e allevamento 2D a turni |
| [Monster Alchemy](https://store.steampowered.com/app/4013510) (Team Metacarpo) | accesso anticipato 10/09/2026 | 18,99 $ | 89% su 89 | Creature Collector, Crafting, Base Building, Open World, 2.5D | Sintesi e fusione di mostri |
| [Folklore Hunter](https://store.steampowered.com/app/696220/Folklore_Hunter/) (Liquid Donkey) | accesso anticipato 2020, uscita 30/01/2026 | 17,99 $ | 75% su 1.231 | Mythology, Hunting, Survival Horror, Co-op, FPS | Caccia a mostri di leggende urbane in prima persona |
| [Black Raven](https://store.steampowered.com/app/3309290/Black_Raven/) (Alexey Marchenko) | non annunciata | non indicato | nessuna | Action RPG, Souls-like, Mythology, Linear, 2.5D, Pixel Graphics | Folklore slavo del XIV secolo, vendetta |
| [Purge of Evil](https://store.steampowered.com/app/4387490) (Hoa Lang) | pianificata 05/08/2028 | non indicato | nessuna | Action RPG, 3D, Third Person, Lore-Rich, Hack and Slash | Mitologia vietnamita, spiriti inquieti |
| [MythBeasts](https://store.steampowered.com/app/4049110/MythBeasts/) (sviluppatore singolo) | in arrivo | non indicato | nessuna | Creature Collector, Turn-Based Tactics, 2D, Relaxing | Raccolta di creature mitiche, a turni |
| Demi and the Fractured Dream (Yarn Owl, Annapurna) | 2026 | non indicato | non ancora su Steam nei dati letti | ispirato a Wind Waker, Okami, Jak and Daxter | Azione-avventura 3D, tre bestie mitiche, ispirazioni dichiarate da [GamesRadar](https://www.gamesradar.com/games/action/zelda-okami-and-jak-and-daxter-inspired-demi-and-the-fractured-dream-its-devs-tell-me-and-i-can-feel-it-after-playing-only-one-dungeon/) (03/10/2025) |

Riferimento di fascia alta già nelle note precedenti: [Kena: Bridge of Spirits](https://store.steampowered.com/app/1954200/Kena_Bridge_of_Spirits/) a 39,99 $ con 92% su 7.070 recensioni, tag Action-Adventure, Exploration, 3D Platformer, Third Person, Atmospheric, Cinematic.

Dati che non sono riuscito a trovare: giochi 3D di azione con **catalogo di creature del folklore mondiale** usciti nel 2025-2026. Non è prova che non esistano, solo che la ricerca non ne ha mostrati.

### Cosa si legge

1. **Il folklore sta in due nicchie sature: 2D (Volkolak, Black Raven, Tsarevna) e a turni/collezione (Astra Bestiary, Monster Alchemy, MythBeasts).** Quasi tutto il folklore su Steam è slavo e quasi tutto è 2D o pixel art. Il 3D con terza persona e creature di tutto il mondo non è affollato nei dati letti.
2. **Il pubblico del folklore premia identità e brevità.** One-Eyed Likho ha 93% su oltre mille recensioni con 4-5 ore di gioco e una direzione artistica netta; Volkolak, 86% con un'estetica disegnata a mano. Conferma le note precedenti: arte riconoscibile batte quantità.
3. **I titoli con "bestiario" nel nome sono di raccolta a turni.** Chi cerca "bestiary" su Steam trova collezionisti 2D. Il rischio è di essere letti come uno di questi.
4. **Prezzi:** i titoli indie del genere stanno tra 9,99 e 19,99 $, i 3D di qualità maggiore (Kena) a 39,99 $. Con 15-25 ore di contenuto la fascia 19,99-24,99 € è coerente; non si decide ora (D-003).
5. **Accesso anticipato diffuso** (Volkolak, Monster Alchemy, Folklore Hunter): un anno o più di accesso anticipato è la norma tra i piccoli. Folklore Hunter (75%) mostra il costo: un gioco rimasto sei anni in accesso anticipato ha recensioni più tiepide.

### Cosa ci distingue (da verificare con i pilastri)

| Noi | Gli altri nei dati |
| --- | --- |
| 3D dipinto morbido, terza persona, mondo di sette terre piccole | Prevalenza di 2D e pixel art |
| Creature da molte mitologie, insieme in un solo libro | Quasi sempre una sola tradizione (slava, vietnamita) |
| Il bestiario è il gioco: si scrive la pagina per trovare, affrontare e conoscere ogni creatura | I "bestiari" sono raccolte a turni; il folklore è sfondo |
| Ogni creatura ha più vie (caccia, prova, patto, inseguimento), niente uccisione obbligata | Cattura o combattimento a turni, o caccia in prima persona |
| Niente livelli, armi modulari | Livelli e statistiche nei titoli di raccolta |

**Rischi di somiglianza** (checklist di `analisi-giochi-riferimento`): Astra Bestiary e Monster Alchemy per il nome e la raccolta (rischio basso sul gioco, medio sulla *percezione* dal nome); Folklore Hunter per la caccia a creature di leggende (basso: prima persona, horror, co-op); Demi and the Fractured Dream per l'atmosfera da azione-avventura 3D con bestie mitiche (medio: stesso pubblico e stesse ispirazioni dichiarate di Okami; vanno seguiti i suoi trailer prima di fissare lo stile).

### Proposta di posizionamento (non decisa)

Una frase: *un'avventura d'azione 3D dipinta a mano in cui il Bestiario è il gioco: studi, parli e affronti creature di tutto il mondo, e le riporti tra le pagine senza ucciderne nessuna.*

Tre promesse da mettere in vetrina: (1) ogni creatura è un incontro diverso, con più vie; (2) si impara prima di cacciare; (3) un mondo piccolo e denso, 15-25 ore. Da evitare nel testo di vendita: "monster collector", "Pokémon-like", "souls-like" (attrae il pubblico sbagliato e recensioni sul genere sbagliato).

### Proposta di tag Steam (da rivedere quando ci sarà la pagina)

I tag si scelgono tra quelli già usati dai giocatori su titoli vicini (tabella sopra):

- **Primari (i cinque che contano):** `Action-Adventure`, `Exploration`, `Mythology`, `Third Person`, `3D`.
- **Secondari:** `Stylized`, `Atmospheric`, `Story Rich`, `Lore-Rich`, `Fantasy`, `Singleplayer`, `Open World` (solo se la mappa lo giustifica: sette terre piccole non sono l'open world che i giocatori si aspettano; rischio di recensioni deluse), `Controller`.
- **Da non cercare:** `Creature Collector` (porta i giocatori di cattura a turni), `Souls-like`, `Hack and Slash`, `Horror`.
- Dubbio da decidere: `Exploration` e `Mythology` sono i tag che più distinguono noi da Astra Bestiary e Monster Alchemy.

### Limiti di questo aggiornamento

Wishlist e vendite non disponibili; i prezzi sono quelli del giorno di lettura delle copie (a volte in saldo) e in dollari; alcune pagine sono copie salvate, non lette in diretta; i giochi sono quelli emersi da poche ricerche, non un censimento; per Demi and the Fractured Dream non ho una pagina Steam. Prima di qualunque uso pubblico vanno ricontrollati su Steam e SteamDB.

## Limiti

Mancano vendite stimate, wishlist e quote di mercato; i campioni sono otto giochi scelti da me; Steam non è stato consultato direttamente. Un'analisi vera chiede SteamDB/SteamSpy e il confronto su titoli più vicini per genere (creature da catalogare in un mondo aperto).
