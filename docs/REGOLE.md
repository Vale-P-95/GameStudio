# Regole di lavoro

Queste sono le regole di dettaglio del progetto. Le istruzioni del progetto dicono quando leggere ogni sezione.

| Quando | Sezione |
|---|---|
| Sempre | §1 Come lavorano le sessioni |
| Immagini, video, modelli 3D e suoni generati | §2 Generazione con Higgsfield |
| Creature, personaggi, oggetti, ambienti, interni e animazioni | §3 3D e aspetto |
| Prima di consegnare | §4 Controlli ed errori |
| Prove di fluidità sul PC | §6 Misure di fluidità |

**Fase del progetto (30/12/2026).** Il gioco in sviluppo è quello realistico, ambientato nei Narrows.

- **Si usa:** le meccaniche generali del gioco, nate nel progetto realistico e valide anche quando cambieranno gli scenari.
- **Si creerà:** la trama, più avanti; personaggi non giocanti e creature, nuovi e realistici.
- **È archiviato e non si usa:** trama, bestiario e meccaniche della fase fantasy iniziale (`design/narrative/`, `docs/world-lore.md`, `design/bestiary/` e le vecchie schede di `design/mechanics/`).

Se due regole si contraddicono, valgono la gerarchia di [COORDINATION.md](COORDINATION.md) §3 e le decisioni di [DECISIONS.md](DECISIONS.md).

## 1. Come lavorano le sessioni

1. **Merge.** Vale quanto dicono le istruzioni del progetto.
2. **Skill.** Prima di ogni compito consulta [SKILLS.md](SKILLS.md), poi carica ed esegui le skill pertinenti, con i loro passi, modelli e script: leggerle non basta. Nel riepilogo elenca quelle usate. Se ne manca una utile, segnalalo.
3. **Coerenza.** I documenti in `design/` e `docs/` sono la fonte comune. Leggili prima di lavorare e aggiornali con una pull request. Se il tuo lavoro è in conflitto con quello di un'altra sessione, segnalalo invece di modificarlo ([COORDINATION.md](COORDINATION.md) §1, §3, §4).
4. **Lingua.** Con Valerio si comunica in italiano.
5. **Risposte di Valerio.** Un 👍 a una domanda sì/no vale come sì. A una domanda con più opzioni non basta: chiedi quale.
6. **Lavoro continuo, anche quando Valerio non c'è** (D-098, che aggiorna D-048). Il progetto non si ferma: finito un compito, il coordinatore assegna il successivo.

   | Da soli | Solo se programmato prima con Valerio |
   |---|---|
   | Ricerche, con fonti salvate (§1.13) | Modellazione nuova o pesante |
   | Prove di skill, tecniche e strumenti | Tavole, immagini e video da fargli giudicare |
   | Confronti tra prove | Spese in crediti |
   | Revisione dei documenti | Cambi di stile, di design o di meccaniche |
   | Ricerca e correzione dei bug nel gioco | Prove sul suo PC (§6) |
   | Miglioramenti grafici con i mezzi già disponibili, nello stile approvato | Scelte che non si possono annullare |

   - **Miglioramenti grafici da soli:** piccoli, reversibili, con immagini prima e dopo (§1.8). Ciò che Valerio ha già approvato non cambia aspetto senza il suo sì.
   - **Dubbi:** se serve una sua scelta, annotala, lascia la versione precedente e passa a un altro compito.
   - **Al ritorno:** un riepilogo unico con che cosa è stato fatto, le prove e le scelte che lo aspettano.
   - **Limiti:** oltre il 90% del limite settimanale si finisce il passo in corso e non si avviano lavori grandi. Se Valerio chiede una pausa, salva il lavoro su GitHub e fermati.
7. **Animazioni.** Ogni mossa, in combattimento e fuori, deve sembrare compiuta da un corpo vero e farsi capire mentre si gioca:
   - **Peso:** il corpo si prepara, accelera e frena; i piedi restano piantati dove appoggiano.
   - **Lettura:** preparazione, colpo e recupero di un attacco si distinguono alla distanza di gioco, e ogni stato ha una posa riconoscibile anche di spalle.
   - **Continuità:** da una mossa all'altra si passa con una transizione, senza tagli né salti di posa.
   - **Contatto:** il gesto coincide con l'effetto nel gioco; il colpo arriva quando l'arma tocca, con una reazione proporzionata alla sua forza.
   - **Dettagli:** vestiti, capelli e oggetti appesi seguono il corpo e si fermano dopo di lui.

   Soglie in §1.8; controlli e test in [guida-animazioni.md](../design/art/guida-animazioni.md).
8. **Soglie di qualità.** Il metodo e gli aggettivi sono nelle istruzioni del progetto (Qualità). Qui le soglie iniziali, da tarare sulle prime prove:
   - **Modelli e ambienti:** voto da 1 a 5 su somiglianza al concept, dettaglio nei primi piani, materiali e volume. Nessuna voce scende e la media sale. Per i colori si aggiunge il confronto numerico con il concept.
   - **Animazioni:** angoli delle articolazioni entro 10° dal video vero, tempi entro 2 fotogrammi, piede che scivola meno di 2 cm, nessuno scatto.
   - **Prestazioni:** 60 fps stabili a 2560×1440 (16,7 ms anche nell'1% peggiore), con la memoria video prima e dopo (§6).
9. **Funzione: niente contenuti generati a caso.** Ogni oggetto, edificio, creatura, animazione o suono deve avere un motivo per esistere. Prima di crearlo rispondi a tre domande:
   - **Nel mondo:** chi lo usa, per fare cosa, e perché si trova lì?
   - **Nel gioco:** che cosa permette o comunica al giocatore (un appiglio, un riparo, una via, un pericolo, un indizio, un punto di riferimento) oppure quale atmosfera serve a costruire?
   - **Nella forma:** si può usare davvero come appare? Si regge, ci si arriva, ha le misure giuste.

   Se una risposta manca, l'oggetto si cambia o si toglie. Le risposte si scrivono nel prompt. Esempi:

   | Da evitare | Come deve essere |
   |---|---|
   | Una gru che solleva una barca sopra un pavimento | La gru sta sul molo, sopra l'acqua, con lo spazio per posare il carico |
   | Una scala che finisce contro un muro | La scala porta a una porta, un ballatoio o un tetto percorribile |
   | Casse e barili sparsi per riempire un vuoto | Merci impilate vicino al magazzino, che lasciano il passaggio e offrono riparo in combattimento |
   | Una sporgenza che sembra un appiglio ma non regge | Tutto ciò che sembra un appiglio si può usare, con lo stesso aspetto in tutto il gioco |
   | Un'arma piena di punte e ornamenti che non si può impugnare | Un'arma con impugnatura, peso e fodero credibili, adatta alle mosse che fa nel gioco |
10. **Ottimizzazione senza perdite visibili.** Si riduce il lavoro inutile della macchina, non quello che il giocatore vede.
    - **Prima si misura** dove si perde tempo o memoria (§6) e si interviene sulla voce che pesa di più.
    - **Si può:** non disegnare ciò che è nascosto o fuori inquadratura; usare versioni più leggere degli oggetti lontani, con un passaggio che non si nota; disegnare in un colpo solo gli oggetti ripetuti; condividere materiali e texture; comprimere le texture per la scheda video mantenendo la risoluzione; caricare solo le zone vicine.
    - **Non si può**, senza il sì di Valerio: abbassare la risoluzione delle texture o del gioco, togliere oggetti, ombre, luci o effetti visibili, semplificare modelli visti da vicino. **Eccezione già approvata:** FSR 2 al 67% di partenza, regolabile dal menu (D-096); le immagini dei 13 materiali del porto elencati in D-135; le immagini di spada e fodero di Wren (D-140).
    - **Si controlla** con immagini prima e dopo dalla stessa inquadratura, da vicino e da lontano, e con le misure prima e dopo. Se la differenza si vede, l'intervento non passa.
11. **Consumo di token**, mai a scapito della qualità:
    - scrivi solo se serve una risposta, se cambia il lavoro di chi riceve o se c'è un risultato; raccogli più cose in un solo messaggio;
    - leggi solo la parte che serve, non rileggere ciò che non è cambiato e accorcia gli output lunghi;
    - per le immagini usa una sola tavola riassuntiva a risoluzione moderata, e in grande solo il dettaglio dubbio;
    - raggruppa i comandi e usa script per i lavori ripetitivi;
    - non controllare di continuo CI, build e generazioni: aspetta la notifica o un solo promemoria; riunisci le modifiche in poche pull request;
    - **sotto-agenti:** di norma si lavora senza. Ognuno parte con un contesto proprio, deve rileggere ciò che gli serve e consuma quota per conto suo.
      - **Convengono** per leggere molto materiale di cui serve solo la conclusione (indicativamente oltre 30.000 token), per un controllo indipendente di un risultato importante, o per parti lunghe e davvero separate quando conta il tempo.
      - **Non convengono** per compiti di pochi passi, per cercare una cosa di cui si sa già dove sta, o per lavori che toccano gli stessi file o richiedono lo stesso occhio dall'inizio alla fine.
      - **Come:** usa il modello più leggero adatto (Haiku per cercare e filtrare, Sonnet per lavori ben definiti), indica obiettivo, file e forma breve della risposta, poi verifica il risultato.
      - Non modificano le animazioni di Wren né i file condivisi. Le squadre di agenti, che consumano circa 7 volte una sessione normale, si usano solo se lo chiede Valerio.
12. **Sessioni corte.** Soglie di contesto, controlli di chiusura, riepilogo e nota di ripresa sono nelle istruzioni del progetto (Chiusura di un lavoro). La sessione successiva legge solo documenti, nota e istruzioni ricevute.
13. **Ricerche.** Salva i riferimenti (manuali, articoli, link) in una cartella dedicata, con un README che guida la lettura e dice che fonti sono e da dove vengono.
14. **Modelli.** La scelta del modello segue le istruzioni del progetto. Non c'è un tetto al numero di sessioni.
15. **Git LFS: limiti e scaricamenti** (Valerio, 01/01/2027, D-114). Prima di scaricare qualunque file pesante:
    - **Limiti (GitHub Free):** 10 GB di traffico al mese (ogni scaricamento) e 10 GB di spazio, contato come media del mese. Ogni file caricato resta per sempre.
    - **Prima la cache condivisa:** clone con `GIT_LFS_SKIP_SMUDGE=1`, poi `python3 tools/pipelines/lfs_cache.py prendi <percorsi>`. Da GitHub solo ciò che manca, poi `lfs_cache.py aggiungi` e `git lfs checkout`.
    - **Solo file scritti per nome:** `git lfs pull -I "file1,file2"`. **Mai** `git lfs fetch` o `pull` senza `-I`, **mai** con un filtro preso da una variabile che può essere vuota (un filtro vuoto scarica tutto), mai cartelle intere.
    - **Prima si conta:** `git lfs ls-files --size -I "file1,file2"` elenca i file e il loro peso (il segno `-` indica quelli che non hai). Se da GitHub arriverebbero **oltre 500 MB o 200 file** nello stesso compito, fermati e chiedi a Valerio.

## 2. Generazione con Higgsfield

1. **Lo standard di un buon prompt.** Si scrive come lo scriverebbero un game designer e un direttore artistico esperti: prima si decide a cosa serve il risultato, poi lo si descrive. Il prompt è buono se un artista che non ha mai visto il gioco, leggendolo, realizzerebbe la cosa giusta.

   **Prima di scrivere**
   - Rispondi alle domande sulla funzione (§1.9) e a quelle di spirito critico (§2.8).
   - Per ciò che esiste nella realtà, raccogli foto e video veri, controlla la licenza e scrivi la scheda dei tratti ([guida-riferimenti-reali.md](../design/art/guida-riferimenti-reali.md), D-106). Con licenza libera si scarica senza chiedere il permesso.
   - Raccogli i dati dalle fonti, senza andare a memoria: concept approvati, direzione artistica (`design/art/`), meccaniche di oggi ([PROGETTO.md](PROGETTO.md) §5), livelli (`design/levels/`).
   - Stabilisci come si giudica il risultato: che cosa deve esserci per forza.

   **Valido per ogni prompt**
   - È scritto in inglese, a blocchi con un titolo: scopo, soggetto, dettagli, vincoli.
   - Usa dati concreti: misure, materiali, usura, colori, direzione della luce. Niente parole vuote come "bello", "epico" o "8k".
   - Dichiara lo stile realistico, senza contorno disegnato.
   - Dice cosa non deve comparire (testo, loghi, design esistenti) e cosa non deve cambiare.
   - A ogni immagine di riferimento allegata assegna un ruolo (soggetto, stile, luogo, abito).
   - Non contiene richieste in contraddizione. A ogni nuovo tentativo si cambia una cosa sola.

   **Immagini e tavole**
   - Tipo di tavola e uso (per modellare, per fissare un'atmosfera, per definire un oggetto).
   - Soggetto con taglia reale, proporzioni e silhouette; anatomia o costruzione, parte per parte.
   - Materiali, usura e segni d'uso; posa o azione; ambiente.
   - Luce (ora, meteo, direzione), inquadratura (altezza, obiettivo) e disposizione delle viste.

   **Video**
   - Durata, e perché serve un video invece di un'immagine.
   - Stile, scena, personaggi e luogo, poi il primo fotogramma.
   - Che cosa succede secondo per secondo, inquadratura per inquadratura, con un'azione principale alla volta.
   - Macchina da presa: posizione, altezza, focale, movimento e tagli.
   - Comportamento fisico: peso, contatto, stoffa, capelli, acqua, fumo.
   - Riferimenti che tengono fermi volto, abito e luogo; audio voluto o escluso.

   **Suoni:** seguono lo standard del §2.7.

   **Dopo la generazione** confronta il risultato con la richiesta, punto per punto (conteggi compresi), prima di mostrarlo, e annota nel registro che cosa ha funzionato.

   La lunghezza segue il modello: la completezza conta, le ripetizioni no. Per i suoni con `seed_audio` il costo cresce con il testo, quindi il prompt resta compatto.
2. **Prima di generare** vale quanto dicono le istruzioni del progetto (Higgsfield). Registra poi ogni asset con il prompt completo in `assets/ai-generated/AI_ASSET_LOG.md` ([COORDINATION.md](COORDINATION.md) §9).
3. **Niente immagini superflue:** più viste e dettagli in una sola tavola. Modelli (D-085): `gpt_image_2_6` per le tavole del porto e di Wren, `muse_image_2_0` (0,25 crediti) per le prove economiche; per altri soggetti e luoghi si concorda con Valerio. Non c'è una riserva di crediti. I video si generano solo con il sì di Valerio. Struttura del prompt e modelli per tipo: [guida-prompt-higgsfield.md](../design/art/guida-prompt-higgsfield.md).
4. **Niente doppioni.** Prima di generare controlla `assets/art/concept/` e il registro.
5. **Crediti.** Lavora in ordine di priorità, avvisa solo le sessioni interessate e non fare giri a vuoto. Nessuna nuova base 3D finché più di 2 aspettano Blender. Avvisa Valerio quando i crediti stanno per finire: li ricarica lui.
6. **File su GitHub:** vale il §4.11.
7. **Standard dei suoni.** Si scrive come un sound designer di videogiochi: il suono deve dire al giocatore che cosa succede, anche a occhi chiusi.

   **Prima di scrivere:** che cosa lo produce e quando, che cosa deve capire il giocatore, quante volte si ripeterà, sopra quali altri suoni deve sentirsi. Allega l'immagine di riferimento della creatura o dell'ambiente, quando il modello la accetta.

   **Il prompt contiene, in quest'ordine:**
   1. **Tipo:** effetto singolo, ciclo o ambiente; durata e numero di eventi.
   2. **Sorgente:** taglia, peso, materiali, anatomia o meccanismo; stato (calmo, in allerta, in carica).
   3. **Tempi:** che cosa succede secondo per secondo (attacco, corpo, coda).
   4. **Strati:** i suoni veri da fondere e che cosa porta ognuno (peso, grana, carattere).
   5. **Spazio:** distanza, ambiente, riverbero.
   6. **Mix:** mono per i suoni che hanno un posto nel mondo, stereo per ambienti e musica; frequenze da occupare.
   7. **Esclusioni:** voce, parole, musica, rumore di fondo, versi famosi o riconoscibili.

   Esempio (compatto, per `seed_audio`): `Sound effect only, wordless, no speech, no music. 2 seconds. Heavy oak harbour door, iron hinges, swollen by sea damp: a short push, a low wooden groan, two metal squeaks, a dull thud as it stops. Close, stone passage, short reverb.`

   **Il risultato passa se:**
   - dura quanto richiesto e non contiene parlato;
   - ha attacco netto e coda intera, senza tagli, fruscii o distorsione;
   - i cicli si ripetono senza stacco udibile;
   - i suoni frequenti (passi, colpi) hanno almeno 4 varianti;
   - il volume è coerente con gli altri della stessa famiglia;
   - provato in gioco, si riconosce sopra musica e ambiente.

   Per i versi e i suoni legati a un soggetto o a un luogo usa un modello che accetta l'immagine di riferimento, come `seed_audio`. Modelli e costi: [guida-prompt-suoni.md](../design/audio/guida-prompt-suoni.md). Il preventivo si legge sempre prima.
8. **Spirito critico.** Ogni idea, tavola e modello va esaminato come farebbe un direttore artistico che cerca i difetti, in tre momenti: **prima** di scrivere il prompt (l'idea), **dopo** la generazione (l'immagine) e **prima** di modellare (la fattibilità).

   | Esame | Domande | Esempio di difetto |
   |---|---|---|
   | **Scopo** (§1.9) | A cosa serve nel mondo e nel gioco? Che cosa perde il gioco se lo tolgo? | Un oggetto bello che non fa e non racconta nulla |
   | **Uso** | Chi lo usa, con quali gesti, quanto spesso? Si vede l'usura dove lo si tocca? | Una leva fuori portata, gradini consumati dove nessuno passa |
   | **Accesso** | Come ci si arriva e da dove si esce? Il giocatore ci passa? | Una porta sospesa senza scala |
   | **Struttura** | Che cosa lo regge? Dove scarica il peso? Regge il suo materiale? | Un balcone di pietra senza mensole |
   | **Acqua e meteo** | Dove va la pioggia? Cosa si bagna, marcisce o arrugginisce? | Un tetto piatto che raccoglie acqua in un borgo piovoso |
   | **Meccanismo** | Se si muove: perni, corde, contrappesi e spazio per il movimento ci sono? | Una gru che cala il carico su un pavimento |
   | **Scala** | Le misure tornano rispetto a una persona di 1,80 m? | Sedie, maniglie o armi fuori misura |
   | **Coerenza** | È dello stesso mondo, epoca, luogo e stato sociale? | Un fregio di lusso su un magazzino di pescatori |
   | **Originalità** | È una soluzione vista mille volte, o somiglia a un design esistente? Che cosa lo rende di questo luogo? | La solita spada enorme coperta di rune |
   | **Leggibilità** | Alla distanza di gioco si capisce che cos'è e cosa si può fare? | Un appiglio che si confonde con la decorazione |

   - Ogni risposta si controlla sull'immagine, non sull'intenzione: si guarda in grande il punto dubbio.
   - Un difetto che tocca scopo, struttura, accesso o scala si corregge e si rigenera, oppure l'elemento si toglie; non si rimanda al 3D.
   - Quando mostri una tavola, di' che cosa hai controllato e quali dubbi restano.

## 3. 3D e aspetto

1. **Qualità di personaggi e creature.** L'obiettivo è un essere che sembri vivo e possibile, dentro un action realistico: si riconosce da lontano, regge il primo piano e si muove senza rompersi.
   - **Anatomia credibile:** scheletro, masse e articolazioni hanno una logica, anche quando l'essere è inventato; il peso si legge dalla postura.
   - **Sagoma:** a distanza di gioco si capisce chi è, quanto è pericoloso e dove guarda.
   - **Superfici:** pelle, pelo, tessuto, cuoio e metallo reagiscono alla luce in modo diverso, con usura coerente con la sua vita.
   - **Volto e occhi:** hanno la priorità; lo sguardo è vivo e l'espressione si legge.
   - **In movimento:** articolazioni, vestiti e accessori si deformano e si muovono senza compenetrazioni.
   - **Nel gioco:** si giudica con la luce e la camera del gioco, non solo in Blender, e rispetta il traguardo di prestazioni (§1.8).

   Le regole specifiche per le creature si definiranno quando le riprenderemo.
2. *Numero non usato.*
3. **Catalogo dei risultati.** Ogni risultato (tavola, modello, animazione, suono, video) deve potersi riconoscere dal nome e ritrovare anche dopo mesi.
   - **Nome:** `<prefisso>_<soggetto>_<variante>_<NN>`, minuscolo, senza spazi né accenti, con i prefissi di [CONTRIBUTING.md](../CONTRIBUTING.md) (`chr_`, `env_`, `prop_`, `mdl_`, `anim_`, `sfx_`, `mus_` e gli altri). Esempio: `env_narrows_banchina_pioggia_02.jpg`. Il numero cresce e non si riusa.
   - **Posto:** la cartella dice il tipo (concept, modelli, animazioni, audio), poi il soggetto. Tutto ciò che riguarda un soggetto porta lo stesso nome di soggetto.
   - **Scheda del soggetto:** un file breve con funzione nel gioco, stato (bozza, approvato, nel gioco, archiviato), elenco dei file, versione approvata da Valerio con la data, e link ai prompt nel registro.
   - **Indice:** un solo elenco di tutti i soggetti, con un'immagine piccola, lo stato e il link alla scheda. Si aggiorna nella stessa pull request che aggiunge il file.
   - **Versioni superate:** si segnano come archiviate e non si confondono con quella approvata.
   - I file già esistenti non si rinominano senza chiedere.
4. **Ambienti, luoghi e oggetti di scena.**

   **Ordine di lavoro**, con il sì di Valerio ai passaggi 1, 2 e 4:
   1. Tavole e pianta: che cosa c'è, a cosa serve, come ci si muove.
   2. Modello grigio in Godot: volumi, percorsi, misure e inquadrature, provati camminando.
   3. Pezzi riutilizzabili: kit di muri, tetti, scale, pontili e oggetti.
   4. Un angolo campione portato al livello finale.
   5. Estensione al resto, con la stessa qualità.

   **Come si costruisce**
   - Edifici, mobili e oggetti semplici in Blender, anche via script, senza crediti.
   - La base image-to-3D serve solo per volti, personaggi, creature e forme organiche uniche (D-083, D-084).
   - Superfici: texture 4K da scansioni libere (CC0) o fatte in casa, con rilievo vero sotto la luce; la provenienza si registra.

   **Che cosa deve risultare**
   - **Fedeltà:** il confronto con la tavola approvata, dalla stessa inquadratura, mostra stesse forme, colori e luce; le differenze rimaste si dichiarano.
   - **Struttura:** niente pezzi sospesi, compenetrati o senza appoggio.
   - **Percorribilità:** porte, scale e passaggi si usano davvero; collisioni e accessi si controllano con i test.
   - **Vita:** usura, umidità, vegetazione e oggetti d'uso raccontano chi abita il luogo; vento, acqua e animali lo muovono.
   - **Varietà:** vedi §3.14.
   - **Prestazioni:** traguardo del §1.8 e memoria video del §3.12, con versioni più leggere da lontano.

   I concept stanno in `assets/art/concept/` e non prevalgono sulle decisioni di Valerio.
5. **Fedeltà al concept (D-051, D-083).** Il modello 3D deve essere riconoscibile come il concept approvato, da ogni lato e con la luce del gioco. Vale per personaggi, creature e forme organiche uniche.

   | Passo | Cosa si fa | Si passa al successivo se |
   |---|---|---|
   | 1. Concept | Si parte dall'immagine approvata da Valerio | È chiaro che cosa non può cambiare: sagoma, volto, colori, tratti distintivi |
   | 2. Viste | Tavola con fronte, lati e retro, stessa altezza e posa neutra, senza ombre portate | Le viste mostrano lo stesso soggetto, con arti staccati e volto libero (§3.9); Valerio le approva |
   | 3. Base 3D | Meshy per la forma, Tripo per la pelle, versione più recente e qualità massima; prima il preventivo | Proporzioni, volto e mani reggono il primo piano |
   | 4. Rifinitura in Blender | Correzione di forma e colore; su corpo e vestiti si possono riportare le viste approvate, per il volto vale §3.10; barbe, capelli e pelo diventano geometria | Nessuna zona impastata, nessuna luce dipinta nella texture, nessuna compenetrazione |
   | 5. Confronto | Concept, Blender e Godot affiancati, stessa inquadratura, più il confronto numerico dei colori | Le differenze sono poche e dichiarate (§1.8, §4.12) |

   Se un passo non riesce, si corregge lì e non a valle: un difetto della tavola non si ripara in Blender. Procedura e comandi: skill `fedelta-riferimento`, che in parte descrive ancora i modelli precedenti.
6. **Fotografia e filtri.** Correzione del colore, filtri ed effetti della camera si scelgono per il livello che si sta sviluppando, in base al suo game design.
   - **Parti dall'intenzione:** che cosa deve provare il giocatore in quel luogo, a quell'ora e con quel meteo.
   - **Prima la scena, poi il filtro:** luce, materiali e atmosfera devono già funzionare senza; il filtro rifinisce e non copre difetti.
   - **La lettura resta intatta:** nemici, percorsi, appigli e interfaccia si distinguono quanto prima (§1.8).
   - **Coerenza:** i livelli possono avere caratteri diversi, ma restano dello stesso mondo.
   - **Verifica:** immagini con e senza filtro dalla stessa inquadratura, costo sulle prestazioni, sì di Valerio. La scelta si scrive nella scheda del livello.
7. **Wren, il protagonista.**
   - **Chi è:** uomo di 20 anni, alto 1,80 m, con un solo vestito (giacca ocra su farsetto trapuntato verde salvia, bracciale a sinistra) e una sola spada a foglia (D-071, D-072, D-076, D-080). Altri vestiti e armi sono in pausa.
   - **Stato:** volto e mano approvati il 28/12, gli occhi non si toccano più. Il corpo è stato rifatto da zero senza vestiti e approvato il 1/1/2027 (D-113, D-115, D-122); i vestiti sono pezzi separati. File e versioni in [docs/stato/wren.md](stato/wren.md).
   - **Metodo dei modelli:** per il volto Meshy per la forma e Tripo per la pelle (D-083); per il corpo viste con GPT Image 2.6, 3D con Tripo e maglia di MakeHuman in Blender (D-113).
   - **Animazioni:** partono da video veri (§3.15), rifinite in Blender (D-081), e non si affidano a sotto-agenti.
   - **Ogni modifica** si controlla in movimento e non solo a riposo, da vicino alla distanza di dialogo, con le armi in mano e in gioco.
8. **Lavori in parallelo.** Si avviano insieme solo lavori indipendenti, che non toccano gli stessi file (per esempio protagonista, ambienti, suoni), nell'ordine di priorità del progetto e nei limiti di §2.5. Un lavoro nuovo non parte se quelli finiti aspettano ancora di essere controllati o portati nel gioco.
9. **Volti puliti a monte.** Quasi tutti i difetti del volto nascono nelle viste di partenza.
   - La testa si genera da viste ravvicinate e grandi (fronte, tre quarti, profilo, nuca), alla stessa scala e con la stessa linea degli occhi.
   - Nelle viste usate per generare la testa, fronte, occhi, naso, guance e bocca restano liberi: capelli raccolti o spostati di lato, perché il generatore non fonda le ciocche con la pelle.
   - L'acconciatura finale è libera. Ciocche, frange e capelli sottili si costruiscono a parte in Blender, come geometria o strisce con trasparenza, e si muovono con la testa (come quelli di Wren).
   - Prima della base 3D si controllano i primi piani (skill `fedelta-riferimento`, passi 1 e 3b). Un difetto si corregge nella tavola: costa molto meno che in Blender.
   - Dopo la base si misura la somiglianza del profilo e dei tre quarti con la tavola, e si guardano occhi e pieghe nelle viste senza colore.
10. **Il volto: come si ottiene.** Il risultato voluto: un volto che somiglia alla tavola approvata da ogni angolo, regge il primo piano e reagisce bene a ogni luce.

    **Da non fare:** prendere il disegno del volto e incollarlo sul modello 3D come un adesivo. Disegno e forma non combaciano al millimetro, e il disegno contiene già le sue luci: compaiono aloni, occhi e bocca doppi, ombre che non seguono la luce del gioco. Sui vestiti e sul corpo, dove uno scarto di pochi millimetri non si nota, riportare le viste approvate ha funzionato.

    **Come si fa (metodo usato per Wren)**
    1. **Forma:** testa generata da viste ravvicinate (§3.9), con Meshy per la forma e Tripo per la pelle, unite in Blender.
    2. **Colore:** si porta la tinta della pelle verso quella della tavola, confrontando gli stessi punti del viso.
    3. **Dettagli:** lentiggini, rossore, pori, sopracciglia e peli corti si aggiungono in Blender, punto per punto, con passaggi sfumati.
    4. **Difetti:** se un difetto è solo nel colore si corregge in Blender; se è nella forma o viene dalla tavola, si corregge la tavola e si rigenera.
    5. **Occhi e capelli:** si fanno a parte (§3.9, §3.13).
    6. **Controllo:** stesso ritaglio affiancato alla tavola, mai a memoria; primi piani di Blender e di Godot, con più luci e distanze (E-22). Il sì finale è di Valerio.
11. **Interni a misura di Wren.** Stanze, mobili e oggetti sono proporzionati a Wren (1,80 m, corpo largo 0,70 m). Dall'ingresso servono almeno 6 m² percorribili con 0,55 m di spazio attorno a lui, e ogni uscita si raggiunge a piedi. Se la stanza è stretta si allarga l'edificio, anche all'esterno, senza rimpicciolire i mobili. Prima di unire guarda la stanza con Wren in scena. Misure e strumento: [README degli interni](../assets/art/3d/environments/hollow_plains/interiors/README.md).
12. **Memoria video.** Oggi non c'è un limite fisso: il gioco è all'inizio e va ancora ottimizzato. L'unico dato certo è la scheda di riferimento, 6 GB, condivisa con Windows e gli altri programmi aperti.
    - **Come si misura:** sul PC di riferimento, a 2560×1440 e 1920×1080, con Wren e le armi in scena (`tools/godot/verify_vram.tscn` o il monitor di Godot). Una misura senza di loro non vale (E-134).
    - **Che cosa si registra:** picco per livello e scena, condizioni della prova e confronto con la prova precedente.
    - **Quando si interviene:** la memoria si esaurisce, compaiono scatti durante il caricamento, o cresce senza una ragione nota. Si interviene secondo §1.10.
    - **Budget:** si fisserà più avanti, a ottimizzazione fatta e con le misure in mano.
    - **Compressione sempre:** nessuna texture 3D resta in memoria senza compressione. Quelle versionate si salvano con `compress/mode=2` e `compress/high_quality=true` (la CI blocca quelle non compresse). Eccezione: un'immagine di ruvidità e occlusione (`_orm`) può stare in BC1, con `high_quality=false`, se a 0,5 m, controluce, asciutta e bagnata, a mezzogiorno e al tramonto, meno dell'1% dei pixel cambia di oltre 8 su 255 e nel gioco i riflessi restano uguali a occhio; quelle estratte da Godot dai `.glb` si comprimono con `tools/godot/memory_lens/import_compresso.bat` (o `.sh`) dopo ogni aggiornamento, su ogni copia che si gioca o si misura. Dettagli: [memoria-texture.md](tech/memoria-texture.md).
13. **Standard tecnici dei modelli 3D** (personaggi, creature, armi, vestiti, oggetti). Un modello è pronto quando supera tutti i controlli, visto nel gioco.

    **Budget.** Non si fissano numeri di triangoli a tavolino: il limite vero è il traguardo di prestazioni (§1.8), tenendo d'occhio la memoria video (§3.12), e il conto dipende anche da ombre, materiali, capelli e quantità di modelli in scena.
    - Per ogni categoria (protagonista, personaggio, arma, oggetto) il primo modello approvato si misura sul PC di riferimento, e quei valori diventano il suo budget.
    - Ogni pull request dichiara triangoli per livello di dettaglio, texture, materiali, memoria video e tempo per fotogramma, a confronto con il budget.
    - Riferimento attuale: Wren definitivo ha 302 mila triangoli da vicino, 133 mila da 4 m e 28 mila da 14 m. È ancora da misurare sul PC, quindi non è un budget approvato.

    **Controlli**
    - **Forma:** sagoma riconoscibile a distanza di gioco; proporzioni credibili; niente parti fuse o sospese.
    - **Volto e mani:** occhi modellati a parte (iride, pupilla, riflesso, palpebra), dita separate, nessuna zona impastata in primo piano.
    - **Materiali PBR:** colore senza luci o ombre dipinte, rugosità e metallo coerenti, rilievo nella normale; pochi materiali per modello.
    - **Topologia e scheletro:** anelli di facce dove si piega, al massimo 4 ossa per vertice, pose estreme senza collassi né compenetrazioni.
    - **Distanza:** almeno due livelli di dettaglio più leggeri, ciascuno circa a metà del precedente, senza salti visibili.
    - **Integrazione:** scala reale, origine e collisioni corrette, ombre e luce giuste in Godot.
    - **Peso:** triangoli, materiali e memoria video dichiarati nella pull request (§3.16).

    Prima dell'approvazione: primi piani di volto e mani, giro completo e confronto con il concept (§3.5). Gli oggetti semplici si fanno con pezzi riutilizzabili.
14. **Varietà coordinata.** Il giocatore deve sentire un luogo unico, non copie dello stesso pezzo.
    - **Prima l'identità del luogo:** pochi materiali, una famiglia di forme, una gamma di colori e una logica costruttiva, scritte prima di modellare.
    - **Poi la variazione, con una ragione:** funzione, età, ricchezza di chi abita, esposizione a sole, vento e acqua.
    - **Su tre scale:** sagome diverse da lontano, aperture e tetti a media distanza, usura e oggetti da vicino.
    - **Punti di riferimento:** ogni zona ha almeno un elemento riconoscibile, che aiuta a orientarsi.
    - **Riuso senza ripetizione:** i pezzi del kit si combinano, si ruotano e si alterano; due uguali non stanno affiancati nella stessa inquadratura.
    - **Controllo:** foto dalle posizioni di gioco; se si nota la copia o un elemento sembra di un altro mondo, si corregge.

15. **Animazioni da riferimenti veri.** Valgono i criteri di §1.7.

    | Passo | Cosa si fa | Controllo |
    |---|---|---|
    | 1. Intento | Che cosa comunica la mossa, quanto dura, quando colpisce e quando si può interrompere | Coerente con il combattimento |
    | 2. Riferimento | Video vero dello stesso movimento, con attrezzo simile, ripreso di lato e di fronte quando si può | Il video si vede intero; fonte annotata |
    | 3. Pose chiave | Partenza, preparazione, contatto, seguito, recupero, con angoli e tempi presi dai fotogrammi | Tavola con il fotogramma vero accanto a ogni posa |
    | 4. Rifinitura | Peso, archi, appoggio dei piedi, vestiti e capelli; adattamento alla durata di gioco | Soglie del §1.8 |
    | 5. In gioco | Transizioni, risposta ai comandi, impatto, suono ed effetti | Video da vicino, alla distanza di gioco e rallentato |

    **Solo da video veri (D-094).** Vale per ogni mossa, anche la più semplice:
    - Link del video e secondi esatti si scrivono prima di aprire Blender; ogni posa dichiara da quale secondo viene.
    - A Valerio non si presentano pose scritte a mano, pose prese solo da archivi di movimento (CMU e simili) o scheletri stilizzati al posto del fotogramma. Un archivio può aiutare a rifinire, mai sostituire il video.
    - Se il video giusto non si trova, ci si ferma e lo si dice a Valerio. Per i video non liberi vale D-106.
    - **Deroga:** solo per il passo furtivo il riferimento è un video generato con Higgsfield (D-108, D-119).

    Per le creature che non esistono si parte dall'animale o dal corpo vero più simile per peso e struttura. Il gioco viene prima della copia: un tempo si può accorciare se i comandi rispondono meglio, e si dichiara. Il giudizio finale è di Valerio.

16. **Texture e memoria video.** Si completa con §3.12.
    - **Formato:** compressione per la scheda video (BC7 o equivalente) con mipmap, mantenendo il 4K dove si vede da vicino.
    - **Risoluzione secondo l'uso:** 4K per protagonista, volti e superfici da primo piano; meno per ciò che resta lontano o piccolo. Ridurre una texture già approvata richiede il sì di Valerio (§1.10).
    - **Senza sprechi:** materiali e texture condivisi, mappe unite quando si può, niente copie della stessa immagine.
    - **Controllo:** primi piani prima e dopo, senza bande, blocchi o perdita di dettaglio.
    - **Misura:** la pull request che aggiunge modelli o texture indica la memoria video prima e dopo, con Wren e le armi in scena.

17. **Ogni cosa modellata funziona davvero (regola di Valerio, 1/1/2027: «pensa sempre che ciò che modelli deve essere funzionale e funzionante anche nella realtà, nei limiti del possibile ovviamente»).** Prima di modellare si scrive in una riga a che cosa serve e che cosa la regge: ogni peso arriva a terra o all'acqua, ogni parte mobile ha il suo perno e lo spazio per muoversi, ciò che galleggia sposta abbastanza acqua e ha fondale sotto. Dove si può, un test lo controlla. Se il percorso di gioco obbliga a un'eccezione, la si scrive nella scheda.

## 4. Controlli ed errori

1. **Imparare dagli errori.** Ogni errore si registra (punto 2). Diventa una regola solo se può ripetersi o ha fatto un danno serio: in quel caso proponila al coordinatore. Meglio ancora un controllo automatico che lo impedisca.
2. **Registro degli errori.** Nel registro ([ERRORI.md](ERRORI.md), un file per errore in `docs/errori/`) vanno i tuoi errori e le correzioni chieste da Valerio: che cosa è successo, la causa vera, la soluzione e come evitarlo. Prima di un lavoro, cerca lì gli errori dello stesso argomento (`grep -ril "parola" docs/errori/`). Un errore nuovo si crea con `python3 tools/errori/errori.py nuovo "titolo"`: non si assegnano numeri.
3. **Apri ciò che consegni.** Ogni file si apre e si guarda prima di consegnarlo o unirlo: immagini, modelli, audio, video e documenti. Con `file` si scopre se è un puntatore Git LFS invece del file vero (E-08).
4. **Controlli rossi.** Non unire una pull request con un controllo rosso. Un controllo deve contare anche i test falliti, non solo quelli in corso (E-09).
5. **CI.** Dopo una modifica alla CI verifica un giro completo su `main` (E-10).
6. **Prova nel gioco.** Ciò che il giocatore vede o sente si prova in Godot, con la camera e la luce del gioco, camminandoci e usandolo. Poi primi piani e confronto con il concept approvato (§1.8). La prova (immagine o video) resta salvata (E-12, E-13).
7. **Prima di ogni commit** controlla con `git diff --cached` che non ci siano file `.import` né texture estratte da Godot (E-18..E-21).
8. **Dopo ogni export** verifica che i GLB siano quelli appena creati (data e ora) e che, riaperti in Godot, abbiano materiali, scala, scheletro e animazioni (E-18..E-21).
9. **Spazio su disco.** Prima di commit, rebase ed export controlla lo spazio libero e fermati sotto i 3 GB (E-18..E-21).
10. **Pulizia a fine lotto.** Dopo il merge, verificato che i file finali siano su `main` e che non resti lavoro non salvato, rimuovi i tuoi worktree e svuota la tua cartella `_work`. Non toccare quelli delle altre sessioni (E-21).
11. **File e spazio su GitHub.**
    - **Su `main` solo i file finali:** GLB con texture incorporate (LOD1 e LOD2 a 2K e 1K), README, script, `.toml` ed evidenze JPEG. `.blend`, PNG separati e intermedi restano sul PC, su OneDrive o in `/mnt/project-files` (lì le immagini vanno in un archivio tar, perché il servizio può modificarle).
    - **Git LFS:** limiti, cache condivisa e come si scarica sono in §1.15.
    - **Soglie:** la qualità non si riduce per lo spazio; se serve, Valerio alza il budget. Oltre 1 GiB al giorno, o 150 MB per un solo modello, controlla che non ci siano doppioni o versioni intermedie. Se ci si avvicina al limite (`git lfs ls-files -s`) avvisa il coordinatore. Dettagli: `docs/stato/spazio-github.md`.
12. **Blender e Godot a confronto.** Prima di unire, ogni modello 3D passa da `tools/godot/model_lab/model_lab.py`; le foto di Godot si fanno solo in Forward+ e le texture si completano con `tools/blender/pad_textures.py` (E-42). Cause e rimedi: README di `tools/godot/model_lab/`.
13. **Tecniche.** Chi prova, adotta, spegne o scarta una tecnica o uno strumento aggiorna la sua scheda in [tecniche/](tecniche/) nella stessa pull request, con il motivo, e lancia `python3 tools/tecniche/tecniche.py genera`, che rifà [TECNICHE.md](TECNICHE.md).

## 5. Sospensioni

- **Trama:** rimandata; la nuova si svilupperà più avanti.
- **Steam:** rimandato finché Valerio non lo chiede.

## 6. Misure di fluidità sul PC di riferimento

Una prova vale solo se si può ripetere e confrontare. Condizioni di base e strumenti: [misure-prestazioni.md](tech/misure-prestazioni.md).

1. **Protocollo.**
   - **Prima si concorda con Valerio** la prova, dicendo quanto dura; si fa a PC libero.
   - **Condizioni fisse:** GTX 1660 Super, Forward+, impostazioni di gioco, senza sincronia verticale, Wren e armi in scena, stessa versione del gioco dichiarata, programmi chiusi.
   - **Scene fisse:** partenza, punto più pesante di ogni zona e un percorso in corsa e in combattimento, con ora e meteo indicati.
   - **Ripetizioni:** scaldare il gioco, poi almeno 3 giri; vale il valore centrale. Se i giri differiscono di oltre il 5%, si cerca la causa prima di usare i numeri.
   - **Risoluzioni:** 2560×1440 (vale per il traguardo) e 1920×1080 (per confronto), controllando la misura vera dell'immagine.

   | Dato | Che cosa registrare | Soglia |
   |---|---|---|
   | Tempo per fotogramma, GPU e CPU | medio, 1% peggiore, massimo | 16,7 ms anche nell'1% peggiore (D-086) |
   | Scatti | quanti fotogrammi oltre 33 ms e dove | zero nel percorso |
   | Memoria video e RAM | picco | nessun limite fisso: confronto e segnali del §3.12 |
   | GPU | temperatura media e massima, uso, frequenza, consumo | si annotano i cali di frequenza |
   | CPU | temperatura media e massima, uso, frequenza | come sopra |

   Ciò che non si può leggere si scrive come mancante.

2. **Trovare che cosa pesa.**
   - Prima si stabilisce se il limite è la GPU o la CPU, confrontando i due tempi e abbassando la risoluzione: se il tempo scende, il limite è nella GPU.
   - Poi si spegne una voce alla volta (ombre, luci, acqua, vegetazione, particelle, effetti di schermo, personaggi, fisica) nella stessa inquadratura, e si annota quanti millisecondi e quanta memoria si liberano. Strumenti: `tools/godot/cost_lens`, `gpu_cost_map`, `memory_lens`.
   - Le voci si ordinano per costo. Per ognuna si indica l'intervento, il guadagno atteso, il rischio per la resa (§1.10) e il lavoro richiesto; si parte da chi rende di più senza perdite visibili.
   - Dopo ogni intervento si rimisura: un guadagno non misurato non si dichiara.

3. **Resoconto per Valerio,** in questo ordine e in parole semplici:
   1. **Esito:** il traguardo è raggiunto o no, e dove no.
   2. **Tabella** per scena e risoluzione, in fotogrammi al secondo (medi e 1% peggiore), con scatti e memoria video. A Valerio risultati e confronti si danno in fps, non in millisecondi.
   3. **Confronto** con la prova precedente, con la differenza per ogni voce: meglio, uguale o peggio. Si confronta solo a parità di condizioni.
   4. **Le tre voci che pesano di più,** con l'intervento proposto e il guadagno atteso in fps.
   5. **Cosa non è stato misurato** e perché.

   I dati completi e le condizioni si salvano nel repository, per la prova successiva.

4. **Registro delle prove (D-088).** Ogni prova si registra in `docs/misure/REGISTRO.md` (nel ramo del gioco): data, scena, commit, viste, fps e ms nelle due risoluzioni, memoria, temperature e limiti di confronto.
   - Il registro si genera, non si scrive a mano: `python3 tools/misure/registro.py`. I sensori li legge `tools/misure/sensori.py`, avviato da `giro_misure.py`; la regolarità si misura camminando (`tools/godot/harbour_walk.tscn`).
   - La temperatura della CPU su Windows non si legge: si segna come mancante, non si stima.
   - Ogni giro aggiorna la classifica delle voci che pesano di più e il confronto con i giri precedenti.

## Come si aggiunge o si cambia una regola

Il regolamento deve restare corto e senza contraddizioni: una sola persona lo scrive, il coordinatore.

1. **Da dove nasce.** Da una richiesta di Valerio, oppure da una proposta di una sessione dopo un errore o un metodo che ha funzionato (§4.1). Solo la richiesta o il sì di Valerio la rende una regola.
2. **Come si propone.** La sessione manda al coordinatore il testo, la sezione, il motivo e un esempio. Non modifica il file da sola.
3. **Controlli prima di scrivere.** Esiste già una regola simile? Si aggiorna quella invece di aggiungerne una. Ne contraddice un'altra? Vale la decisione più recente di Valerio, e la vecchia si corregge o si toglie. Si può verificare? Se no, si riscrive.
4. **Come si scrive.** Poche frasi chiare: che cosa fare, quando e come si controlla. Senza parole di Valerio copiate né racconti; data e riferimento alla decisione. I dettagli lunghi vanno nelle guide, con un link.
5. **Dove si registra.** Il coordinatore aggiorna il file con una pull request; se è una decisione, anche [DECISIONS.md](DECISIONS.md); se cambia il progetto, `STATO_PROGETTO.md`. Le sessioni già aperte che ne sono toccate vengono avvisate.
6. **Manutenzione.** A fine di ogni fase si rilegge il file: le regole superate si tolgono, non si accumulano.
