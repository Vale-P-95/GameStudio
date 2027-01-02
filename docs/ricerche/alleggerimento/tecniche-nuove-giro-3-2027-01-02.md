# Altre tecniche, terzo giro (2/1/2027)

Chiesto da Valerio. Continua il [primo](tecniche-nuove-2027-01-02.md) e il [secondo giro](tecniche-nuove-giro-2-2027-01-02.md). **Solo ricerca: nessuna modifica al gioco, nessuna misura nuova.**
Le prove da fare, di tutti e tre i giri, stanno nella [scaletta delle prove](scaletta-prove.md).

"Letto nel codice" vuol dire scritto nel sorgente di Godot 4.7.2 (`4.7.2-stable`) o nel nostro, al commit `2f3071ae`. "Stima" è un conto, non una misura.

## In breve

1. **Per i punti appena sotto i 60 fps c'è una sola idea nuova, ed è un numero da cambiare:** i modelli si alleggeriscono come se disegnassimo in QHD pieno, mentre con FSR 2 disegniamo al 67%.
2. **Il resto serve alla cittadina.** Conviene deciderlo prima di modellarla: quanti materiali nuovi, che cosa nasconde che cosa, quante persone e con quale dettaglio.
3. Non ho trovato una tecnica da sola capace di dare molti fps in più sulla nostra scheda.

## Le cinque proposte, in ordine di resa attesa

| # | Tecnica | Chi la usa | Che cosa risolve | Resa (stima) | Si vede? | Rischio |
|---|---|---|---|---|---|---|
| 1 | Pochi materiali condivisi per tutta la cittadina | Sunset Overdrive | Memoria video | fino a circa 200 MB in meno dei 350 previsti | Case troppo simili, se fatto male | Medio |
| 2 | Folla a tre livelli di dettaglio | Assassin's Creed Unity, A Plague Tale: Innocence | Persone al mercato | Nessun guadagno oggi: evita un costo | Lontano sì, se i passaggi sono vicini | Medio |
| 3 | Dettaglio dei modelli scelto sui punti disegnati davvero | Regola del punto di Nanite (Epic); applicazione a FSR 2 nostra | Fondo cava e piazzale, circa 59 fps | 0,3-0,6 ms, cioè 1-2 fps | Forse, sui contorni in distanza | Basso |
| 4 | Case che nascondono le altre case, pensate nel piano | The Witcher 3 | Vista della cittadina | Non stimata; nel porto 0,5-1,4 ms vicino ai muri | No, se le sagome sono giuste | Medio |
| 5 | Programmi grafici contati e preparati prima delle zone | Metodo indicato da Godot | Scatti nelle zone nuove | Nessun fps in più; toglie gli scatti, se vengono da lì | No | Basso |

### 1. Pochi materiali condivisi per la cittadina

- **Chi la usa.** Insomniac ha costruito la città di Sunset Overdrive con un'unica disposizione di fasce e bordi usata da molti modelli, per ridurre memoria e tempo di lavoro ([GDC 2015](https://gdcvault.com/play/1022323/The-Ultimate-Trim-Texturing-Techniques), letta solo la presentazione).
- **Da noi.** Un materiale a 2048 (colore, normali, servizio) occupa 16 MB in BC7. Il porto ne ha già di pietra, intonaco, legno, ardesia e arenaria. Il [piano della cittadina](https://github.com/Vale-P-95/GameStudio/pull/1112) prevede 350 MB, senza le persone.
- **Conto.** Nell'elenco del porto (`tools/ci/scene_memory.json`) le immagini sono il 68% del peso. Se vale anche per la cittadina, sono circa 240 MB su 350. Con due soli materiali nuovi diventano 32: **circa 200 MB in meno**. È il massimo, e dipende da quanto il piano contava già sul riuso.
- **Come.** Tetto di due materiali nuovi, di cui uno a fasce per bordi, travi, cornici e gronde. La varietà viene da tinta, sporco, usura nei vertici e forma.
- **In Godot 4.7.2:** si può, è lavoro su UV e materiali.
- **Prova:** una casa della cittadina con i soli materiali esistenti più la fascia, accanto alla tavola. Poi la memoria contata dal controllo automatico.

### 2. Folla a tre livelli

- **Chi la usa.** Assassin's Creed Unity: oltre i 40 m figure da circa 2.000 poligoni e 11 ossa; fra 12 e 40 m figure credibili ma con poche azioni; entro i 12 m persone complete, al massimo 40. Costo sul processore sotto 0,025 e 0,15 ms per le prime due, da 0,5 a 5 per le ultime ([GAME Watch sulla GDC 2015](https://game.watch.impress.co.jp/docs/news/20150307_691715.html)). A Plague Tale: Innocence usa quattro livelli per i ratti: da lontano fermi, poi con la stessa animazione in comune ([PlayStation Blog](https://blog.playstation.com/archive/2019/05/09/how-a-plague-tale-innocences-horrifying-rat-swarm-was-created)).
- **Anche i comportamenti hanno livelli.** Kingdom Come: Deliverance II ha quasi 2.400 personaggi, circa metà in una città, e semplifica la vita di chi è lontano ([GDC 2026](https://schedule.gdconf.com/session/supporting-thousands-of-npcs-in-kingdom-come-deliverance-kingdom-come-deliverance-ii/915120)).
- **Da noi, letto nel codice.** `village_life.gd` rallenta già chi è lontano. Mancano il corpo con poche ossa e un tetto alle persone complete. Il motore accetta animazioni a scatti per chi è lontano senza disturbare FSR 2: tollera fino a due fotogrammi (`mesh_storage.cpp`, `update_mesh_instances`).
- **Proposta di partenza, da misurare:** al massimo 8 persone complete, 15 semplici, il resto lontano con poche ossa. Le persone semplici e lontane fanno ombra con un corpo ridotto.
- **Da decidere da Valerio, prima:** se e quante persone ci sono. È già fra le domande aperte della cittadina.
- **Prova:** nel grigio della piazza, 10, 20 e 40 figure provvisorie; ms di processore e di scheda per ogni livello.

### 3. Il dettaglio dei modelli conta i punti sbagliati

- **Letto nel codice.** Godot sceglie il livello di un modello in modo che l'errore resti entro 1 punto dello schermo. Ma divide per la larghezza **finale** (`renderer_viewport.cpp`, riga 331: `size.width`), non per quella disegnata con FSR 2. In QHD al 67% il limite vero è quindi 0,67 punti: più dettaglio di quanto si disegni. Lo stesso valore vale per le ombre.
- **Il principio.** Nanite di Epic sceglie i triangoli perché l'errore resti sotto il punto disegnato ([SIGGRAPH 2021](https://advances.realtimerendering.com/s2021/Karis_Nanite_SIGGRAPH_Advances_2021_final.pdf), trovata ma non riletta). Non ho trovato un gioco che racconti questa correzione per FSR 2.
- **Come.** `mesh_lod_threshold` da 1,0 a 1,5 solo quando FSR 2 è acceso, cioè 1 diviso 0,67. Il gioco oggi non tocca quel valore.
- **Quanto.** Nel porto togliere 2,3 milioni di triangoli d'ombra ha reso 0,66 ms. Se qui ne escono 1-2 milioni sono 0,3-0,6 ms. Quanti ne escano non è stato contato: è il primo passo, in cloud.
- **Limiti.** Agisce solo sui modelli con livelli automatici, non sui passaggi fatti a mano delle piante. FSR 2 ricostruisce dettagli più fini del punto disegnato: un contorno può cambiare. Si prova anche 1,25.

### 4. Case che nascondono le altre case

- **Chi la usa.** The Witcher 3: a Novigrad oltre 100.000 pezzi caricati e solo il 2-5% visibile; dati preparati prima e caricati a riquadri attorno al giocatore; i livelli di dettaglio sono legati alle sagome che nascondono, perché all'inizio gli oggetti si cancellavano da soli ([Umbra e CD Projekt RED, GDC 2014](https://www.slideshare.net/slideshow/solving-visibility-and-streaming-in-the-the-witcher-3-wild-hunt-with-umbra-3/46721002)).
- **Da noi, letto nel codice.** Il porto nasconde già ciò che sta dietro i muri, ma con un tetto unico di 40.000 triangoli per tutte le sagome, prese dalla più grande (`harbour_occluders.gd`). Le case nuove entrerebbero nello stesso conto e potrebbero lasciarne fuori altre, **anche nel porto**, senza alcun avviso. Non so quanto del tetto sia già usato.
- **Come.** Una sagoma semplice per casa, fatta a mano e più piccola del muro vero, con un tetto separato per la cittadina; strade che piegano, così da ogni punto si vede poco; da lontano tutta la cittadina in un solo pezzo leggero.
- **Limite.** Dalla porta alta si vede tutto insieme e lì non aiuta. Non nasconde le ombre. A Eight Vales non rendeva (E-74): vale per vie strette, non per viste aperte.
- **Prova:** nel grigio, piazza e vie con sagome accese e spente, e numero di sagome lasciate fuori.

### 5. Scatti nelle zone nuove

- **Il metodo.** Godot prepara da solo i programmi grafici, ma solo per gli effetti che ha già incontrato. Se uno compare dopo, per esempio la luce cotta di una stanza o i vettori di movimento di FSR 2, i modelli già caricati non lo hanno pronto e il gioco può fermarsi ([guida di Godot](https://docs.godotengine.org/en/4.6/tutorials/performance/pipeline_compilations.html), testo letto nella versione 4.7). Consiglia una piccola scena che li usi tutti **prima** di caricare il resto.
- **Da noi, letto nel codice.** `pipeline_warmup.gd` disegna gli effetti quando il mondo è già costruito: va bene per scintille e colpi, tardi per questo. I contatori del motore sono già letti in `land_walks.gd` e `popin_walk.gd`.
- **Prima la causa.** La stessa camminata nelle zone nuove, con la memoria dei programmi grafici vuota e poi piena, scrivendo accanto a ogni scatto i contatori "Mesh", "Surface" e "Draw". Se salgono insieme allo scatto si fa la scena di preparazione. Se restano fermi, la causa è altra (caricamento, forme per gli urti) e questa tecnica si scarta.

## Trovate e lasciate fuori

| Tecnica | Perché |
|---|---|
| Ordine dei triangoli per la scheda (meshoptimizer) | Godot lo fa già quando importa i modelli (`resource_importer_scene.cpp`) |
| Meno espressioni nel viso di Wren | Trovate anche qui circa 44 MB, ma le toglie già la PR 1109 |
| Animazioni cotte in immagini per centinaia di figure | Utile oltre le decine di persone; il nostro mercato è piccolo. Da riaprire se la folla cresce |
| Triangoli minuscoli disegnati via software (Nanite, Assassin's Creed Shadows) | Chiede un altro motore |

## Limiti

- Le pagine web sono lette tramite un riassunto automatico. Di Sunset Overdrive e Kingdom Come II ho letto solo la presentazione dell'intervento.
- Un'[analisi di un fotogramma di Dishonored 2](https://blog.simonrodriguez.fr/articles/2026/05/a_frame_analysis_of_dishonored_2.html) esiste, ma il sito non permette la lettura automatica: **non è stata letta**. È il gioco di riferimento più vicino a noi e conviene guardarla a mano.
- Non ho trovato relazioni tecniche utili su Clair Obscur o Ghost of Yōtei, né un gioco in Godot con misure confrontabili.
