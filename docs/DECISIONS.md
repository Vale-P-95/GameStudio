# Registro delle decisioni

Una sola pagina dove ogni sessione trova **cosa ha già deciso Valerio**, cosa è solo proposto e quali conflitti sono aperti. Le regole per usarlo e per cambiarlo sono in [COORDINATION.md](COORDINATION.md).

- **Chi lo legge:** ogni sessione, a inizio compito (passo 2 della checklist).
- **Chi lo scrive:** chi riceve o applica una decisione di Valerio, nella stessa pull request che la applica. Una decisione non si scrive mai "per conto" di Valerio: serve un suo messaggio, un'opzione scelta da lui o un documento che la riporta con la sua data.
- **Cosa non contiene:** le scelte tecniche con alternative e conseguenze, che stanno negli ADR in [decisions/](decisions/) (qui c'è solo il rimando); i contenuti del gioco, che stanno in `design/`.
- **Stato:** *Approvata* (Valerio ha deciso), *Provvisoria* (Valerio ha deciso ma con una riserva scritta), *Sostituita* (vedi la riga che la sostituisce). Una decisione non si cancella e non si riscrive: se Valerio cambia idea si aggiunge una riga nuova e la vecchia diventa *Sostituita*.

Ricostruito il 20/12/2026 dai documenti del repository. Dove un documento riporta una decisione senza dire chi l'ha presa, la riga lo dice.

## Decisioni prese

### Progetto e processo

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-001 | 20/12/2026 | Engine: Godot 4.7.2, GDScript, Forward+. Restare sulla 4.7.x (LimboAI non funziona con la 4.8) | [ADR 0001](decisions/0001-engine.md), [SETUP_PC](SETUP_PC.md) | Approvata |
| D-002 | 20/12/2026 | Primo gioco: fantasy action RPG open world in 3D stilizzato, con creature dalle mitologie di tutti i popoli. Riferimenti di genere (Monster Hunter, Fable) solo come riferimenti: niente nomi, mostri o interfacce riconoscibili | [ADR 0002](decisions/0002-direzione-gioco.md) | Approvata |
| D-003 | 20/12/2026 | La pubblicazione su Steam è rimandata: prima si crea il gioco. Le skill di release, lancio e live ops non si usano finché Valerio non lo chiede | ADR 0002, [ROADMAP](ROADMAP.md), `CLAUDE.md` | Approvata |
| D-004 | 20/12/2026 | Il gioco sarà in inglese. Nomi di persone e luoghi in inglese o inventati. Valerio parla con le sessioni in italiano e i documenti di design sono in italiano | [trama.md](../design/narrative/trama.md) (decisioni di Valerio), `CLAUDE.md` | Approvata |
| D-005 | 20/12/2026 | Claude fa il merge delle pull request da solo, senza chiedere | Istruzioni del progetto | Approvata |
| D-006 | 20/12/2026 | Regola Higgsfield: ogni prompt è dettagliatissimo e costruito sui documenti delle altre sessioni; ogni asset va nel registro con il prompt completo; i crediti si stimano prima di generare | `CLAUDE.md`, istruzioni del progetto | Approvata |
| D-007 | 20/12/2026 | Regola skill: prima di ogni compito si consulta `docs/SKILLS.md`, si caricano ed eseguono davvero le skill della disciplina, e il riepilogo le elenca | `CLAUDE.md`, [SKILLS.md](SKILLS.md) | Approvata |
| D-008 | 20/12/2026 | Regola coerenza: `design/` e `docs/` sono la fonte di verità condivisa; si leggono prima di lavorare, si aggiornano con PR, i conflitti con altre sessioni si segnalano invece di cambiarli | Istruzioni del progetto | Approvata |
| D-009 | 20/12/2026 | Vincolo di prestazioni: PC di Valerio con GTX 1660 Super 6 GB, 1080p a 60 fps | [art-direction.md](../design/art/art-direction.md) (vincoli di partenza) | Approvata |

### Narrativa e mondo

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-010 | 20/12/2026 | Le creature tengono i nomi dei miti. Si rinominano solo quelli che indicano un luogo o un popolo reale (per esempio il Cinghiale calidonio) | trama.md, "Decisioni di Valerio" 1 | Approvata |
| D-011 | 20/12/2026 | Protagonista: aspetto personalizzabile, storia fissa | trama.md 2 | Approvata |
| D-012 | 20/12/2026 | Finale unico: "il libro aperto". Le varianti ("Il libro chiuso", "La pagina strappata") sono messe da parte. In esso il protagonista resta come nuova Voce del libro | trama.md 3, [story-bible.md](../design/narrative/story-bible.md) | Approvata |
| D-013 | 20/12/2026 | Destino delle creature: nell'ultimo atto i Custodi maggiori possono essere restituiti alla loro terra e la pagina resta come ritratto; le creature benevole e neutre tornano nel libro con prove e patti, senza combattere | trama.md 4 | Approvata |
| D-014 | 20/12/2026 | Tono: fiabesco e malinconico, momenti cupi nell'atto III, un po' di ironia nelle creature minori. Mai grimdark, mai parodia | trama.md 5, art-direction.md | Approvata |
| D-015 | 20/12/2026 | Il gioco completo tiene sette terre; quanto spingersi si decide in corso d'opera | trama.md | Approvata |
| D-016 | 20/12/2026 | Il vertical slice usa hodag, kappa e Tarantasio, a Stillmere | trama.md | Approvata |
| D-017 | 20/12/2026 | Nomi consigliati di `nomi.md` approvati (titolo *The Last Word of the Bestiary*, Wren, Stillmere e gli altri), con la possibilità di cambiarli più avanti | [nomi.md](../design/narrative/nomi.md) | Provvisoria |
| D-018 | 20/12/2026 | I sei spunti di originalità della revisione critica sono accettati e fanno parte della trama | trama.md (fine della revisione) | Approvata |
| D-019 | 20/12/2026 | Tarantasio: due versioni attestate (cavaliere o sant'uomo dei barcaioli); il lago si ritira dopo l'impresa; la variante "il lago prosciugato" è tolta; le creature non muoiono mai | [world-lore.md](world-lore.md), PR #39 | Approvata |
| D-041 | 20/12/2026 | Macrotrama rivista: il Correttore torna due volte nell'atto II; sette indizi preparano l'Autore; la terza terra dell'atto II è obbligatoria e si gioca nell'atto III con riscrivere; il Floe è obbligatorio e breve. Nuovo ordine dei capitoli da 5 a 13 | [macrotrama-rivista.md](../design/narrative/macrotrama-rivista.md), scelta di Valerio sulla scheda di decisione | Approvata |
| D-042 | 21/12/2026 | Origine delle creature: prima la creatura, poi il racconto. L'inchiostro vivo affiora dalla terra in poche sorgenti e prende vita senza forma; la gente racconta ciò che ha visto e il racconto dà alla creatura aspetto, abitudini e punto debole. Sostituisce "un racconto ripetuto a lungo prende corpo". La parte "senza forma" e "il racconto dà aspetto" è superata da D-046: la creatura nasce già con la sua forma | [bibbia-narrativa.md](../design/narrative/bibbia-narrativa.md), messaggio di Valerio | Approvata |
| D-043 | 21/12/2026 | Archi dei personaggi: Tessel viene dai Narrows e il suo Custode è il Bakunawa; l'Autore non creò il nunda ma lo raccontò con una parola sola; Master Bren scrive due biglietti nell'atto II; Pim è al campo nel capitolo 12 e ha dieci anni | [archi-personaggi.md](../design/narrative/archi-personaggi.md), scelta di Valerio sulla scheda di decisione | Approvata |
| D-044 | 21/12/2026 | Missioni: tre nuove missioni di fazione (F-04 Ciò che torna, F-05 Pagine nulle, F-07 Il conto), la catena delle sorgenti S-X1, S-CA2 spostata sul Floe, S-ST3 tolta, S-PI2 con un costo | [missioni-come-storie.md](../design/narrative/missioni-come-storie.md), scelta di Valerio sulla scheda di decisione | Approvata |
| D-045 | 21/12/2026 | Come si vede una creatura: tre gradi (informe, intravista, intera) legati alle righe della pagina; le creature della Cancelleria hanno l'inchiostro asciugato e un sigillo rosso; le righe nere restano solo sulla pagina. Sostituisce le parti bianche come carta | [bibbia-narrativa.md](../design/narrative/bibbia-narrativa.md), [stati-pagina-proposte.md](../design/art/stati-pagina-proposte.md), messaggio di Valerio | Superata da D-046 (una sola forma, niente sigillo rosso) e P-07 (ruolo della Cancelleria da ripensare) |
| D-046 | 21/12/2026 | Stati delle creature abbandonati: ogni creatura ha una sola forma, quella intera. Le creature escono dal libro già definitive; i racconti servono a Wren per trovarle, sconfiggerle e conoscerne i dettagli, non cambiano il loro aspetto. Niente versione amorfa, tagliata, redatta o corretta del corpo. Il ruolo della Cancelleria scritto in `bibbia-narrativa.md` non è approvato: Valerio lo ha rifiutato e va ripensato (P-07) | messaggio di Valerio (21/12/2026), [stati-pagina-proposte.md](../design/art/stati-pagina-proposte.md) | Approvata |da D-046 |

### Meccaniche

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-020 | 20/12/2026 | Niente parti staccate dai corpi delle creature: si fabbrica con materiali del mondo, tracce lasciate dalle creature e doni delle vie pacifiche | [meccaniche-di-gioco.md](../design/mechanics/meccaniche-di-gioco.md) §10 | Approvata |
| D-021 | 20/12/2026 | Una sola moneta, piccola: la paga della Chancery per ogni pagina catalogata | meccaniche §10 | Approvata |
| D-022 | 20/12/2026 | Niente livelli: si cresce con i Passage, le loro forme, l'equipaggiamento e i segmenti di vita dai Warden | meccaniche §10 | Approvata |
| D-023 | 20/12/2026 | Armi: tante, scoperte lungo la storia, personalizzabili e costruibili da zero combinando pezzi (testa, corpo, legatura); sei famiglie da mischia e due a distanza. Nel slice solo la famiglia Pole, la fionda e il banco con tre pezzi | meccaniche §3 e §10, PR #40 | Approvata |
| D-024 | 20/12/2026 | Terre piccole e dense (al massimo 2 × 2 km, Stillmere circa 1,5 × 1,5 km); quanto spingersi si verifica durante lo sviluppo | meccaniche §10 | Provvisoria |
| D-025 | 20/12/2026 | Nomi dei primi tre Passage: *Bellow* (hodag), *River grip* (kappa), *Marsh breath* (Tarantasio) | meccaniche §10 | Approvata |
| D-037 | 20/12/2026 | Il Bestiario si arricchisce in più modi, non solo deducendo: osservazione, deduzione dagli appunti e anche la battaglia. Accettata l'idea di una riga che si scrive collegando appunti, come una via tra più | messaggio di Valerio, [IDEAS.md](IDEAS.md) I-01, I-34, I-35 | Approvata |
| D-038 | 20/12/2026 | Le creature mostrano un'ecologia osservabile (predatori, prede, territori), a costo solo di regole d'IA | messaggio di Valerio, [IDEAS.md](IDEAS.md) I-08 | Approvata |
| D-057 | 22/12/2026 | Inventario senza peso; albero delle abilità a quattro rami senza livelli né esperienza (si aggiunge agli assi di crescita di D-022); collezionabili in sette famiglie, fino a 57 per terra, numeri da confermare dopo il playtest di Stillmere | [piano](../design/mechanics/piano-inventario-abilita-collezionabili.md), scelta di Valerio sulla scheda di decisione | Approvata |

### Livelli

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-029 | 20/12/2026 | Tarantasio si può attirare in acque basse con due paratie di drenaggio (opzione B): abbassano l'acqua dell'arena di 0,4 m e allargano le thin flats | [Stillmere](../design/levels/stillmere/stillmere-level-design.md) §4.3 | Approvata |
| D-030 | 20/12/2026 | La secondaria S-AQ3 "Latte e segreti" entra nel vertical slice | Stillmere §3.6 | Approvata |
| D-031 | 20/12/2026 | La trappola per l'hodag (seconda soluzione di M-01) entra nel vertical slice | Stillmere §4.1 | Approvata |
| D-032 | 20/12/2026 | Il tempo è scritto per scena (preset di luce fissi), non un ciclo giorno-notte | Stillmere §1.4 | Superata da D-056 |
| D-039 | 20/12/2026 | Luoghi raggiungibili solo con la conoscenza giusta (un appunto, non un livello) e mappa che mostra solo ciò di cui si ha un appunto | messaggio di Valerio, [IDEAS.md](IDEAS.md) I-03, I-15 | Approvata |

### Arte

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-026 | 20/12/2026 | Stile del mondo: "libro illustrato vivo" (3D dipinto morbido, inchiostro per magia e stati, incisione solo per Bestiario e interfaccia). Pagina tagliata: bianco carta con bordo strappato; redatta: barre nere; intera: colore pieno con filo d'oro. Rendering Forward+ senza SDFGI, SSR e volumetrica. Budget poligonali: creatura media 8-15k, Warden 50-80k, Wren 25-30k | art-direction.md D1-D4; scena di prova `production/qa/evidence/stillmere-style-scene/` (PR 67) | Approvata il 20/12/2026: Valerio sceglie la variante c, mondo 09 + resa leggera 04 con contorno a inchiostro 08. Prossimo passo: prototipo degli shader in Godot e misura del frame time (criterio d) |
| D-027 | 20/12/2026 | Crediti Higgsfield: al massimo 12 crediti per 8 tavole chiave, dopo il verdetto del test Blender | art-direction.md D5 | Superata il 20/12/2026: Valerio fornisce i crediti necessari; resta l'obbligo di stimarli prima di generare (CLAUDE.md) |
| D-028 | 20/12/2026 | Pipeline delle creature: si parte da un concept o modello Higgsfield e si rifinisce a mano in Blender. Prima impressione di Valerio sul Bonnacon: la versione "base Higgsfield + rifinitura" è nettamente migliore | art-direction.md §6; confronto A/B (PR 63); pipeline `tools/creature_pipeline/` (PR 65, 69) | Approvata il 20/12/2026: base Hunyuan 3D v3 da Higgsfield più pipeline Blender a comando unico; più creature in parallelo su Higgsfield e 2-3 istanze Blender |
| D-040 | 20/12/2026 | Scartata l'animazione a pose tenute come stile delle creature | messaggio di Valerio, [IDEAS.md](IDEAS.md) I-18 | Approvata |
| D-047 | 21/12/2026 | Aspetto di default di Wren: variante H (volto A, abiti E con cappotto a metà coscia aperto in pannelli, sciarpa di G, niente mantellina). Sostituisce cappotto lungo e maniche arrotolate della tavola 01 | [concept](../assets/art/concept/characters/wren/), scelta di Valerio sulla scheda di decisione e messaggio "Ok H." | Approvata; il vestito è superato da D-066 |
| D-048 | 21/12/2026 | Mandato per la notte: Valerio dorme e dà tutti i permessi, nessuna domanda. Le sessioni non restano mai senza compiti: a ogni ripristino dei limiti si riprende il lavoro con nuovi task. Creature prodotte a gruppi di 2, poi si passa alle successive. La sessione di Wren, finito l'aspetto base, continua con personalizzazione (armi, vestiti, oggetti). Trama: si riparte dalle idee di base buone e si rivede da zero il ruolo della Cancelleria, o la si elimina; resta l'idea che le creature sono sfuggite dal libro e vanno riportate indietro. La sessione idee cerca anche spunti originali per la trama, oltre alle meccaniche. GitHub sempre aggiornato | messaggio di Valerio, 21/12/2026 | Approvata |
| D-049 | 21/12/2026 | Qualità delle creature 3D: dettaglio massimo, chiaro e pulito su tutta la creatura (volto, occhi, capelli o pelo, corpo, mani, vestiti); prompt Higgsfield specifici per ogni creatura dalla scheda del bestiario; contorno seppia sottile come su leshy e curupira (PR 226). Vale da squonk e basajaun in poi | [standard-qualita-creature-3d.md](../design/art/standard-qualita-creature-3d.md), messaggio di Valerio del 21/12 | Approvata |
| D-050 | 22/12/2026 | Filtro carta del mondo 3D abbandonato: nessun post-process di grana, tinta o vignetta; resa più vicina ai render Higgsfield (colori pieni, riflessi, luce pulita). La carta resta nell'interfaccia e nel Bestiario | messaggio di Valerio (22/12/2026), [art-direction.md](../design/art/art-direction.md) | Approvata |
| D-051 | 21/12/2026 | Metodo di fedeltà al riferimento per le basi 3D: tavola multivista Seedream, Hunyuan 3.1 Pro da più viste (22 crediti con 4 viste; Rodin HighPack 38 solo per i boss), concept proiettato sulla texture in Blender, Meshy Retexture 4K solo se i colori non tornano, barbe e pelo in geometria, resa colore neutra e confronto numerico dei colori | [strumenti-fedelta-3d.md](tools/strumenti-fedelta-3d.md), skill `fedelta-riferimento`, messaggio di Valerio "ok procedi" | Approvata |
| D-052 | 21/12/2026 | Stile dell'interfaccia dalle tavole Higgsfield: mirino a stella di pennini (proposta 3), barra della vita minima a tre tratti con goccia di Flusso (6), strumenti rapidi su ruota a pennini (4), mappa del quaderno come libro pop-up (3), minimappa a schermo tonda come la 2 ma con lo stile a pagina strappata e schizzo a matita della 3. Corsa di Wren abbassata a 6 m/s per le nuove clip | tavole in `assets/art/concept/ui/` (21/12/2026), PR 256, scelte di Valerio nel thread delle animazioni di Wren | Approvata |
| D-053 | 21/12/2026 | Acqua, cielo e nuvole con shader nostri: cielo dipinto con nuvole a tre toni dai preset di luce, acqua con depth fade e sonda riflessi calcolata una volta, nebbia a carte e raggi di luce additivi a Cedar Deep. Niente nuvole volumetriche, SSR, riflessi planari o addon Sky3D | [Bibbia visiva di Stillmere](../design/art/stillmere-bibbia-visiva.md) §7, `src/levels/atmosphere/` | Approvata |
| D-054 | 21/12/2026 | Jolt Physics, Terrain3D ed Effekseer si usano solo se non vanno in conflitto con quello che c'è già. Applicata così: fisica Jolt integrata in Godot (non l'estensione), Terrain3D resta alla 1.1.0 già installata, Effekseer non installato per ora | messaggio di Valerio, [ADR 0004](decisions/0004-fisica-jolt-effetti.md) | Approvata |
| D-055 | 22/12/2026 | Creature di contorno approvate, senza livelli (D-022 resta): animali veri, quattro nidiate del mito (alcune sorgenti ne danno più d'una) e piccolo popolo con il leprecauno commerciante, pagato nelle stesse monete. La spesa in crediti si approva a parte | scelta di Valerio sulla scheda di decisione, [creature-di-contorno.md](../design/mechanics/creature-di-contorno.md) | Approvata |
| D-056 | 22/12/2026 | Giorno e notte nelle terre, con alba, tramonto, luna e stelle (orologio di 24 minuti reali per un giorno); le scene della storia portano l'orologio alla loro ora e il tempo atmosferico (coperto, temporale, Sink) lo ferma. Vento unico per foglie, contorni, acqua e nuvole; onde sul lago, barche che galleggiano, spinta di Archimede per i corpi. **Supera la D-032** (luce fissa per scena) | [Bibbia visiva di Stillmere](../design/art/stillmere-bibbia-visiva.md) §7, `src/levels/atmosphere/` | Approvata (richiesta di Valerio) |

### Regole (risposte di Valerio, 20/12/2026, "Ok per tutto")

Valerio ha risposto "Ok per tutto" alle otto domande del coordinatore. Le prime quattro, su Stillmere, sono D-029..D-032 nella tabella "Livelli" qui sopra, registrate dalla sessione level design.

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-033 | 20/12/2026 | Il merge autonomo non vale per le PR che fissano scelte di canone senza una decisione di Valerio. Nota all'ADR 0002 sul crafting. Prima di lavorare ogni sessione controlla le PR aperte | Domande 5-8, COORDINATION.md §4 e §8 | Approvata |
| D-034 | 20/12/2026 | `.github/CODEOWNERS` assegna a `@Vale-P-95`; resta solo il modello di PR italiano; si cancellano i branch `claude/*` già uniti | Domande 6-8 | Approvata, applicata |
| D-055 | 22/12/2026 | Case, castelli, mobili e oggetti semplici si costruiscono in Blender, anche via script, senza crediti; Hunyuan solo per creature, personaggi, volti e forme organiche uniche. Restano concept Higgsfield, texture 4K, contorno seppia sottile e confronto con il concept prima di unire | scelta di Valerio sulla scheda "Sì, Hunyuan solo per creature"; [3d-blender-senza-crediti.md](tools/3d-blender-senza-crediti.md) §4 | Approvata |
| D-058 | 22/12/2026 | Piano del combattimento approvato per intero: sottolineatura delle parti, colpo basso da saltare dalla seconda terra, leggibilità, gruppi equi, regole dei dislivelli, famiglie di armi. I crediti si approvano lotto per lotto | [piano-sistema-combattimento.md](../design/mechanics/piano-sistema-combattimento.md), scelta di Valerio sulla scheda | Approvata |
| D-059 | 22/12/2026 | Piano dei livelli approvato (era P-09): negli ambienti aperti tre quote per terra, salite, discese, scalinate e ponti; pilota su Stillmere (argine d'arrivo, ponte sullo Slow, gradinata, villaggio su due piani), poi le altre terre dopo la prova di Valerio | Valerio nel thread del piano (carta di decisione) | Valida |
| D-060 | 22/12/2026 | La munizione della fionda si sceglie con un tasto che passa da una all'altra (sassi, argilla, palline di colore), senza aprire menu: V sulla tastiera, L3 sul pad, rimappabile | Valerio, 22/12/2026, "ok" alla proposta del coordinatore | Approvata, applicata |
| D-061 | 22/12/2026 | Fisicità di personaggi e creature coerenti tra loro, con altezza e peso nel bestiario. Come è applicata: [proporzioni.md](../design/art/proporzioni.md) | messaggio di Valerio | Approvata |
| D-062 | 23/12/2026 | Spostarsi sulla mappa (era P-11): scelta "Guide e strade conosciute": viaggio tra i rifugi già letti con le guide del posto, Wren più veloce sui sentieri già percorsi, pagina del viaggio tra le terre. Mezzi per terra e kelpie da cavalcare non fanno parte della scelta | [piano-spostamenti.md](../design/mechanics/piano-spostamenti.md), scelta di Valerio sulla scheda | Approvata |
| D-063 | 23/12/2026 | Approvati tutti i concept di armi, ambienti, prop ed elementi di paesaggio (tavole 49-207): vanno in produzione in Blender e Material Maker alla massima risoluzione e dettaglio | messaggio di Valerio; [lista di produzione](../design/art/produzione-concept-2026-12-23.md) | Approvata |
| D-064 | 23/12/2026 | Elementi fiabeschi: la sola magia resta l'inchiostro vivo (opzione A). Approvati e da produrre: mantello al rovescio, mercatino sotto il ponte, donna del muschio, radura dei ceppi, domovoj, klabautermann (tavole 209, 210, 212, 213, 214, 216). Scartati vedova della soglia, punta d'elfo, casa che aspetta, vecchio calafato (208, 211, 215, 217) | Messaggi di Valerio; [prompt delle tavole](../assets/ai-generated/prompts/concept-fiabeschi-2026-12-23.md) | Approvata |
| D-065 | 24/12/2026 | Scrigni: sei contenitori per tipo di ricompensa, rifatti per le sette terre, e un nascondiglio speciale per terra (tavole approvate) | [scrigni-e-ricompense.md](../design/mechanics/scrigni-e-ricompense.md) | Approvata |
| D-066 | 24/12/2026 | Wren nuovo in 3D: corpo e proporzioni delle tavole approvate, vestito di base "giacca corta da rilegatore" (vestito 1) e secondo vestito "farsetto allacciato" (vestito 2). Sostituiscono il cappotto della variante H (D-047); i vestiti 3, 4, 5 e 6 per ora non si fanno | Schede di Valerio del 23/12 ("Prima corpo e vestito 1") e del 24/12 ("Per ora bastano questi due"); [scheda](../design/art/wren-personalizzazione.md) | Approvata |
| D-067 | 24/12/2026 | Stile dei menu e sottomenu: "la tavola illustrata" (nessun foglio di carta, parole sul dipinto sotto un velo d'inchiostro, Fraunces per i titoli e Alegreya Sans per il resto). Scritte a schermo, dialoghi e quaderno restano in pergamena | Valerio, scheda di scelta nel thread dei menu, proposta C; [piano-interfaccia.md](../design/ui-ux/piano-interfaccia.md) §17 | Approvata, applicata |
| D-068 | 25/12/2026 | L'acqua del gioco è verosimile e realistica e prosegue quella già in uso. Scartata l'acqua a strati dipinti alla Wind Waker. Precisa D-053, che resta valida | Valerio, chat del progetto: «voglio che sia verosimile e realistica, proseguendo ciò che stavamo già facendo»; [bibbia visiva](../design/art/stillmere-bibbia-visiva.md) §7 | Approvata |
| D-069 | 27/12/2026 | Aria con volume (raggi, foschia e nebbia bassa calcolati da noi) accesa a Cedar Deep se la misura sul PC passa; le altre terre dopo, una alla volta. **Precisa D-026 e D-053** solo per questo: resta esclusa la nebbia volumetrica del motore | Valerio, chat del progetto: «Cerca di testare tutto e inserire tutto», in risposta all'elenco che dava l'aria pronta e in attesa della misura e del suo sì; [scheda](TECNICHE.md#aria-con-volume), PR 732 | Approvata |
| D-070 | 27/12/2026 | A Cedar Deep per ora non piove: tolti pioggia, nebbia fitta e cambio di colori. Le altre terre non cambiano | Valerio, chat del progetto: «la pioggia è orrenda e il gioco diventa ingiocabile cambia totalmente i colori ed è invadente. Per ora eliminiamo la pioggia»; [stato](stato/cedar-deep.md) | Approvata |
| D-071 | 27/12/2026 | Wren è un uomo, giovane adulto di 20 anni. Sostituisce l'adolescente androgino dei testi precedenti; i testi neutri si aggiornano quando si torna sulla trama | Valerio, chat del progetto: «Uomo, giovane adulto, 20 anni»; [prompt](../assets/ai-generated/prompts/test-modelli-narrows-2-2026-12-27.md) | Approvata |
| D-072 | 27/12/2026 | Lo stile del protagonista è quello di Wren A del secondo test (`gpt_image_2_6`). Il porto di The Narrows si ripensa senza allegare la vecchia tavola: resta la descrizione dell'ambiente, gli edifici cambiano forma e funzione in chiave realistica | Valerio, chat del progetto: «Mi piace Wren nella versione A»; [porto ripensato](../assets/ai-generated/prompts/porto-narrows-ripensato-2026-12-27.md) | Approvata, edifici compresi ("Ok procedi", 18:00 UTC) |
| D-073 | 27/12/2026 | Il nuovo porto di The Narrows parte dalla versione H, con la luce della I. La resa è realistica, ma il luogo deve sempre leggersi come fantasy in ambientazione medievale | Valerio, chat del progetto: «ricorda che dovrà essere sempre un gioco fantasy in ambientazione medievale»; [versione medievale](../assets/ai-generated/prompts/porto-narrows-medievale-2026-12-27.md) | Approvata; elementi e immagine da approvare |

## Proposte aperte (decide Valerio)

Chi le ha viste per prima le ha scritte nel documento di dominio; qui sono tutte insieme, così nessuna si perde.

| ID | Proposta | Da chi | Dove |
| --- | --- | --- | --- |
| P-01 | Annotare una creatura libera la rende più vera e può renderla più pericolosa: tensione centrale dell'atto II | Sessione meccaniche | meccaniche §10, punto 6 |
| P-05 | Cancellare i branch `claude/*` con PR già unita e nessuna PR aperta: `blender-mcp-setup`, `style-exploration`, `higgsfield-prompt-rule`, `project-thread-bfz6dc`, `-d6j43p`, `-hle6fu`, `-oiy05p`, più `-ilaake` e `-tovm5n` a lavoro finito. Approvata da Valerio (D-034) ma bloccata dalle sessioni cloud: va fatta da GitHub o dal PC. I branch senza PR (`bonnacon-*`, `-1fe9o9`, `-aox44q`, `-cz01gz`, `-e8vjmu`, `-e95kzn`, `-kyoece`, `-xlcbha`) vanno controllati a mano prima | Sessione coordinamento | repository |
| P-06 | Dopo ogni PR di una sessione che tocca il canone, aggiungere in `design/registry/entities.yaml` i fatti che compaiono in più documenti (nomi, numeri, luoghi) | Sessione coordinamento | COORDINATION.md §6 |
| P-07 | Macrotrama: tre alternative senza Cancelleria (A Il Divoratore, B Due libri, C La cucitura). Valerio ha rifiutato il ruolo della Cancelleria il 21/12/2026 e ha chiesto di ripensarlo da zero o toglierlo. Consiglio della sessione trama: A con il finale di C | Sessione trama | [macrotrame-alternative.md](../design/narrative/macrotrame-alternative.md) |
| P-08 | Oggetti rapidi e Sweep: domande sulle regole che il documento lascia aperte (laccio sulle creature grandi, febbre, danno delle palline di colore, freddo, numeri di bende e fumo). Il codice usa intanto la lettura più prudente | Sessione armi e oggetti | armi-oggetti-valuta.md §11, "Domande aperte dal codice" |
| P-10 | Menu, scritte e dialoghi: stile "quaderno e fogli sciolti", caratteri OFL, spazi per i testi degli NPC, elenco degli elementi e fasi | Sessione interfaccia | [piano-interfaccia.md](../design/ui-ux/piano-interfaccia.md) |

## Conflitti noti

Un conflitto si chiude con la decisione di Valerio o con il documento di livello più alto (vedi la gerarchia in COORDINATION.md §3). Si aggiunge una riga appena se ne trova uno, anche se non si sa come risolverlo.

| ID | Conflitto | Chi decide | Stato |
| --- | --- | --- | --- |
| C-01 | Finale: la story bible diceva che Wren "va avanti come persona", la trama e `world-lore.md` che Wren diventa la nuova Voce | Trama (D-012) | Risolto: la story bible ora è allineata |
| C-02 | Tarantasio: variante "lago prosciugato" non attestata nel bestiario | Bestiario + trama (D-019) | Risolto in PR #39 |
| C-03 | Regola Higgsfield duplicata in `CLAUDE.md` | Coordinamento | Risolto in PR #34 |
| C-04 | Sessioni che usavano le skill solo come lettura | Coordinamento (D-007) | Risolto con la regola in COORDINATION.md §7 |
| C-05 | `piano-bestiario.md` indica come regione iniziale le "Valli del Gerundo" e come slice Cinghiale e Tatzelwurm; la trama (D-016) indica Stillmere con hodag, kappa e Tarantasio | Valerio | Risolto in PR 48: il piano indica Stillmere e lo slice di D-016 |
| C-06 | Branch: `CONTRIBUTING.md` chiede `feat/12-…`; le sessioni usano `claude/project-thread-…`, assegnato dal sistema | Coordinamento | Risolto in COORDINATION.md §5: il nome assegnato vale per le sessioni, `CONTRIBUTING.md` per il lavoro a mano |
| C-07 | Messaggi di commit: `CONTRIBUTING.md` in italiano; lo standard del framework in inglese con ID di storia | Coordinamento | Risolto in COORDINATION.md §5 |
| C-08 | Gli ADR: lo standard del framework li mette in `docs/architecture/`, il repository li tiene in `docs/decisions/` | Coordinamento | Risolto: `docs/decisions/` (COORDINATION.md §6) |
| C-09 | `docs/SKILLS.md` rimandava a `design/ui-ux/blender-mcp.md`, che non esiste (il file è `docs/tools/blender-mcp.md`) | Coordinamento | Risolto in questa PR |
| C-10 | `design/README.md` non elencava `bestiary/`, `art/` e `registry/` | Coordinamento | Risolto in questa PR |
| C-11 | ADR 0002 ("per crescere ed equipaggiarsi") contro D-020 (niente parti staccate) | Valerio | Risolto: nota in fondo alla ADR 0002 (D-033) |
| C-12 | Una sola riga di `docs/SKILLS.md` indica `help` come nome vecchio, ma la skill `help` esiste ancora in `.claude/skills/` (ci sono anche `dev-story`, `story-done`, `launch-checklist`) | Coordinamento | Da verificare alla prossima revisione della mappa |
| C-13 | Schede di dettaglio della PR 181 (Provisional) contro `act2-cedar-deep-script.md`: As found di leshy e curupira scambiati ("Misleads." / "Leads astray."), As found di Ḫumbaba accorciato in "Terrible.", curupira dato come patto invece che caccia | Narrativa + Bestiario | Risolto in parte il 21/12/2026: le schede e `pagine-bestiario-stillmere-cedar-deep.md` seguono lo script (leshy \"Misleads.\", curupira \"Leads astray.\", Ḫumbaba \"Terrible. Kills those who enter the forest.\"), che coincide con la specifica, i dati e il prototipo. Via del curupira chiusa il 21/12/2026: **Hunt**, come specifica e dati (il tabacco chiude la caccia, il mito lo conferma come modo di placarlo); la scheda è allineata. **Risolto** |
| C-14 | Prime parole delle pagine di Stillmere: le schede del bestiario dicevano hodag "Horned. Stinks.", kappa "Drowns. Bow first.", Tarantasio "Devours. Fouls the air."; lo script del slice, `stillmere-parti-comuni.md` e i `.tres` del prototipo dicono "Savage.", "Drowns.", "Devours. Fouls the air. Kill." | Bestiario + Trama + Prototipo | Risolto il 21/12/2026: vale lo script (livello 3) e il prototipo non cambia. Una riga di pagina dice solo il pericolo, mai la soluzione: "Bow first." resta sul palo del guado. Schede di `schede-dettaglio/stillmere.md` allineate. Le pagine d'esempio della PR 194 vanno allineate da chi la possiede |
| C-15 | La selkie sta nel Floe nelle schede del bestiario (proposta, spostata dai Narrows) ma `missioni.md` e la quest S-ST1 la mettono nei Narrows | Valerio (decisione 6 di DECISIONI-APERTE.md) | **Aperto**: finché Valerio non decide, vale la quest (Narrows); se decide per il Floe, la sessione trama sposta S-ST1 |
| C-16 | Cedar Deep: le righe As found di basajaun ("Howls in the hills." nei dati) e squonk (vuota nei dati) non coincidevano con la scheda; "Terrible." per Ḫumbaba e "Leads astray. Punishes." per il curupira nelle pagine d'esempio; città "vuota" per il nunda | Scheda del bestiario (vince sull'aspetto della creatura, COORDINAMENTO §3) | **Risolto**: dati, `.tres` e pagine allineati alla scheda (basajaun "Watches.", squonk "Unseen.", Ḫumbaba "Terrible. Kills those who enter the forest.", curupira "Leads astray."); nunda: la città si spopola, non resta vuota (`regioni-e-creature.md`, `capitoli-atto3.md`). Restano "svuota" in `trama.md`, `world-lore.md`, `personaggi.md`: li rivede la sessione trama con P-07 |

## Come aggiungere una voce

```text
| D-0NN | gg/mm/aaaa | Cosa è stato deciso, in una frase | Dove è riportata (file o PR) | Approvata / Provvisoria |
```

Numeri progressivi, mai riusati. Se la decisione ha alternative e conseguenze da ricordare, scrivi anche un ADR in `docs/decisions/` e metti qui il rimando.
