# Pitch: The Last Word of the Bestiary

21 dicembre 2026 · Proposta della sessione Ispirazioni. **Non dipende dalla trama A/B/C** (in sospeso) né dal ruolo della Cancelleria (P-07): usa solo ciò che è già deciso (D-022, D-023, D-026, D-032, D-037..D-040, D-042, D-046, D-047). Fonti: `design/mechanics/meccaniche-di-gioco.md`, `design/art/art-direction.md`, `design/levels/stillmere/`, `design/narrative/regioni-e-creature.md`, `docs/market-notes.md` (posizionamento). Idea di base confermata da Valerio: le creature sono sfuggite dal libro e vanno riportate indietro. La pubblicazione su Steam è rimandata (D-003): la bozza di pagina serve a fissare il tono, non a uscire.
Skill usate: `analisi-giochi-riferimento` (USP e rischi di somiglianza), `worldbuilding-and-lore` (coerenza con il canone), `pacing-and-the-player-journey` (ritmo dei momenti).

## Logline

In un mondo di carta e inchiostro, un giovane apprendista rilegatore insegue le creature fuggite dalle pagine di un bestiario: per riportarle indietro deve prima capire il loro mito, perché ognuna ha la sua via, e quasi mai è colpirla.

## Pilastri (da `meccaniche-di-gioco.md` §1)

1. **Know before you hunt**: ciò che impari su una creatura conta più di qualunque numero.
2. **The page is the game**: ogni sistema passa dalla pagina; ciò che è scritto dice dove trovare la creatura e come affrontarla.
3. **Every creature has its way**: caccia, prova, patto o inseguimento; combattere è una via, spesso la peggiore.
4. **Small, dense, handmade**: poche creature fatte bene in terre piccole e piene.

## Loop principale (la caccia, 20-90 minuti)

Rumor (la gente racconta) → Track (tracce, versi, la pagina che si scalda) → Study (osservare, parlare, appunti) → Prepare (Passage, esche, terreno) → Resolve (caccia, prova, patto o inseguimento) → Bind (la creatura torna sulla pagina, Wren riceve un Passage) → Rest and read (al rifugio si legge, si annota, si cambia equipaggiamento) → il mondo risponde. Un gesto nuovo per atto: Read, Catalogue, Annotate, Rewrite.

## Cosa ci distingue (USP, da `docs/market-notes.md`)

| USP | Perché conta sul mercato letto |
| --- | --- |
| **Il Bestiario è il gioco, non un'enciclopedia**: si scrive la pagina per trovare, affrontare e conoscere ogni creatura | I titoli "bestiary" di Steam sono raccolte a turni; il folklore è sfondo |
| **3D dipinto, terza persona, mondo piccolo e denso** | Il folklore su Steam è quasi tutto 2D o pixel art |
| **Creature da molte mitologie in un solo libro** (hodag, kappa, Tarantasio, Ḫumbaba, Khodumodumo, Orochi, Bakunawa, akhlut) | Di solito una sola tradizione per gioco |
| **Più vie per ogni creatura, nessuna uccisa**: tornano tra le pagine | Cattura o combattimento a turni, o caccia in prima persona |
| **Niente livelli, armi modulari costruite pezzo per pezzo** | Livelli e statistiche nei titoli di raccolta |

Rischi di somiglianza da tenere d'occhio: Demi and the Fractured Dream (atmosfera 3D con bestie mitiche, ispirazioni Okami), Astra Bestiary e Monster Alchemy (il nome "bestiary" e la raccolta). Dettagli in `docs/market-notes.md`.

## Le sette terre (piccole: al massimo 2 × 2 km, D-024)

| Terra | Ambiente | Creatura chiave | Via principale | Colori |
| --- | --- | --- | --- | --- |
| **Stillmere** (prima, nello slice) | Lago, canneti, nebbia, villaggio di barcaioli | Tarantasio (e hodag, kappa) | Caccia, prova | Verde salvia, ocra canneto, nebbia |
| **Cedar Deep** | Foresta di cedri enormi | Ḫumbaba | Prova e patto | Verde nero, rosso cedro, raggi d'oro |
| **Hollow Plains** | Pianure e villaggi svuotati | Khodumodumo | Combattimento | Paglia, siena, cielo polveroso |
| **Eight Vales** | Valli terrazzate sotto le vette | Yamata no Orochi | Combattimento con l'inganno | Giada, ardesia, vermiglio |
| **The Narrows** | Costa e stretto di mare | Bakunawa | Prova collettiva | Verde-azzurro, schiuma, argento luna |
| **The Floe** | Costa ghiacciata (facoltativa) | Akhlut | Inseguimento | Azzurro ghiaccio, blu notte, aurora |
| **Scrivenhold** | Città di notte, simmetrie e righe | (finale, da decidere con la trama) | | Pietra, blu inchiostro, ambra |

Concept degli ambienti: `assets/art/concept/environments/` (Cedar Deep, Hollow Plains, Eight Vales) e `assets/art/concept/key-plates/04-stillmere.jpg`, `05-scrivenhold-notte.jpg`.

## Wren

Apprendista rilegatore, uomo di 20 anni (D-071), più abituato ai libri che alle armi: copia, rilega, ripara. Sa solo ciò che è scritto, e il gioco fa crescere il personaggio sapendo di più, non colpendo più forte. Aspetto approvato il 27/12/2026: giacca ocra aperta su farsetto trapuntato verde salvia, bracciale a sinistra e spada a foglia (D-072, D-076); alto 1,80 m (D-080). Strumento personale: un coltellino da copista, mai usato. Le immagini della variante H sono superate. Cresce con quattro assi: più Passage, forme migliori, equipaggiamento (circa +60% di danno in tutto il gioco), più vita e stamina (7+7 segmenti).

Personalizzazione: armi componibili (8 famiglie, testa, manico, legatura e fino a tre innesti), quattro mantelli e accessori agganciati al modello di gioco, con una schermata dove Wren ruota in anteprima. Sei look di presentazione renderizzati in Godot: `assets/art/concept/characters/wren/looks/wren_looks_tavola.jpg`; dettagli in `design/art/wren-personalizzazione.md`.

## Stile visivo

> **Dal 27/12/2026** mondo e personaggi hanno uno stile realistico, fantasy medievale, senza contorno disegnato e mai cupo (D-073, D-074, D-078). Il testo qui sotto descrive lo stile precedente (D-026): vale ancora per inchiostro vivo, Bestiario e interfaccia.

3D dipinto morbido, ombreggiatura a rampa a tre toni, contorni seppia, inchiostro vivo solo per magia e stati, incisione solo per Bestiario e interfaccia; ogni creatura ha un tratto firma esagerato di circa il 30%. Palette comune carta `#F2E6CB`, seppia `#2B1D14`, oro d'inchiostro `#D9A441`; solo i mezzitoni cambiano per terra. Riferimenti già nel repo:

- Stile scelto e alternative scartate: `assets/art/concept/style-exploration/` (in particolare 02 dipinto a mano), direzione in `design/art/art-direction.md`.
- Creature: `assets/art/concept/creatures/hodag_kappa_tavola_stile_c.jpg`, `tarantasio_humbaba_tavola_stile_c.jpg`, `khodumodumo_orochi_tavola_stile_c.jpg`.
- Mondo e interfaccia: `key-plates/04-stillmere.jpg`, `07-schermata-bestiario.jpg`, `08-gesto-catalogue.jpg`.
- Bibbia visiva della prima terra: `design/art/stillmere-bibbia-visiva.md`.

Nota: la rappresentazione degli stati della pagina e il ruolo dell'inchiostro sul corpo delle creature sono ancora in revisione (D-045/D-046); le tavole in `page-states/` sono esplorazioni, non canone.

## Bozza per la pagina Steam (inglese, da rivedere)

**Descrizione breve (circa 300 caratteri):**
> The creatures of myth have slipped out of the pages of an old bestiary. As an apprentice binder, you must learn each one's story before you face it, then win it back by hunt, trial, pact or chase. Handpainted 3D action-adventure. No levels. Every creature has its way.

**Descrizione lunga:**
> **The Last Word of the Bestiary** is a handpainted 3D action-adventure about knowing a monster before you hunt it.
>
> The creatures of the world's myths have escaped from the pages of a great bestiary. You are Wren, a binder's apprentice with a copyist's knife and a notebook. You will follow tracks, listen to what people say about each creature, watch from the reeds, and write what you learn into the book.
>
> **The page is the game.** Every line you write on a creature's page tells you where to find it and how to face it. There is no experience bar. You grow by knowing more.
>
> **Every creature has its way.** A kappa wants a bow. A hodag can be lured into a trap. A dragon in a marsh can be pulled into the shallows. Fight, pass a trial, strike a pact or give chase: the myth shows the way, and fighting is only one of them.
>
> **Small, dense, handmade.** Seven small lands, from misty reed lakes to cedar forests and frozen coasts, each with its own creatures, craftspeople and stories.
>
> **Build your own weapons.** Choose a head, a haft and a binding, then add grafts from what you find. No upgrade trees, no loot dice.
>
> **Features**
> - Learn each creature through its tracks, its habits and what people tell you
> - Four ways to bring a creature back: hunt, trial, pact, chase
> - Creatures from many mythologies in a single book
> - Modular weapons built piece by piece
> - A painted-book art style, with ink for magic and engraving for the Bestiary
> - Around 15-25 hours, no filler

Tag proposti: Action-Adventure, Exploration, Mythology, Third Person, 3D, Stylized, Atmospheric, Story Rich, Lore-Rich, Fantasy, Singleplayer (vedi `docs/market-notes.md`).

La bozza non nomina la trama, i Warden, la Cancelleria o il finale, perché sono in sospeso. "Around 15-25 hours" e "seven lands" sono obiettivi di design, non promesse.

## Quindici momenti memorabili

Ognuno è giocabile con ciò che i documenti già descrivono. Fonte tra parentesi.

| N. | Momento | Perché resta | Fonte |
| --- | --- | --- | --- |
| 1 | **La pagina che si scalda.** Nella nebbia di Stillmere il Bestiario in mano si fa tiepido avvicinandosi alla creatura, senza minimappa né icone | Il primo "ho capito come funziona" senza parole | Meccaniche §2, tracciamento |
| 2 | **L'inchino al guado.** Un palo scolpito dice BOW FIRST; Wren si inchina al kappa e il kappa deve ricambiare, vuotando l'acqua dal capo | Una soluzione che viene dal mito, non dalla spada | `lore-stillmere.md`, bestiario |
| 3 | **La trappola per l'hodag.** Il biglietto della fiera di sessant'anni fa insegna come attirarlo e prenderlo | Studiare batte colpire | D-031, `lore-stillmere.md` |
| 4 | **Cetriolo di primavera, formaggio dell'uomo selvatico.** Un'offerta piccola apre una strada che il combattimento chiuderebbe | Ricompensa la cortesia, non la forza | `lore-stillmere.md`, quest-registry |
| 5 | **Il primo Bellow.** Dopo l'hodag, il verso torna come Passage e fa crollare un ostacolo | La creatura che "ti resta" in una forma nuova | D-025, meccaniche §5 |
| 6 | **Abbassare il lago.** Due paratie di drenaggio abbassano di 0,4 m l'acqua dell'arena e allargano le thin flats | Una battaglia vinta cambiando il paesaggio | D-029 |
| 7 | **Tarantasio: Devours, Fouls the air, Kill.** Un boss in tre righe di pagina; chi ha studiato le acque basse salta quasi tutta la terza fase | Il pilastro "conoscere prima" reso visibile | Stillmere §4.3 |
| 8 | **Nebbia da febbre sulla fionda.** Sacche del fiato da colpire a distanza e bracieri di fumo di canna che disperdono la nebbia gialla | L'ambiente come arma | Stillmere §4.3 |
| 9 | **Costruire l'arma al banco.** Testa, corpo, legatura e innesti; prova su un fantoccio di paglia prima di confermare | Il piacere di montare, nominare, provare | Meccaniche §3, D-023 |
| 10 | **Leggere le pagine ad alta voce al rifugio.** Salvare, riposare, annotare, cambiare Passage in un luogo caldo dopo la caccia | Il respiro tra due tensioni | Meccaniche §1, loop |
| 11 | **Pim e il dubbio di una nonna.** Un bambino che racconta due versioni dello stesso drago e Wren deve decidere quale scrivere | La storia raccontata cambia ciò che si sa | `lore-stillmere.md`, D-046 |
| 12 | **Cedar Deep: sette splendori.** Nella foresta quasi senza cielo, l'unica luce a colori è quella dei sette splendori di Ḫumbaba; prova e patto, non scontro | Il dovere scambiato per ferocia | Art direction, regioni-e-creature |
| 13 | **Le case vuote delle Hollow Plains.** Orizzonte enorme, vento, villaggi svuotati: la dimensione di Khodumodumo si capisce da ciò che manca | Paura senza bisogno di vederlo | Art direction, regioni-e-creature |
| 14 | **Orochi, otto teste.** Otto porte, otto tini, otto valli: il ritmo dell'otto prepara il combattimento con l'inganno | Il mito scritto nel livello | Art direction, regioni-e-creature |
| 15 | **Bakunawa e la luna: tutti insieme.** Sulla costa la prova è collettiva, "il rumore per il Bakunawa" (non si vince da soli) | Un finale di terra che non è un duello | regioni-e-creature, §"La soluzione viene dal racconto" |

Ritmo: i momenti 1-5 sono il primo atto, 6-11 il suo culmine e il respiro, 12-15 mostrano che ogni terra cambia il verbo. Il picco emotivo non è il colpo ma la comprensione, come per le note di mercato su Tunic e Outer Wilds.

## Cosa manca prima di poterlo usare

- Un nome definitivo per Wren e per i termini di gioco (oggi provvisori, `design/narrative/nomi.md`); un titolo che non confonda con "Bestiary" dei collezionisti.
- Un trailer o una scena giocabile: le immagini sono concept, non gioco.
- Voce e musica (decisioni aperte per Valerio, vedi `design/audio/direzione-audio.md`).
- Il finale e il ruolo dell'antagonista, finché la trama è in sospeso: per questo non compaiono qui.
