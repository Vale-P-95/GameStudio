# Stati della pagina: tre proposte di resa visiva

> **SUPERATO il 21/12/2026 (D-046).** Valerio ha abbandonato gli stati visivi delle creature: una sola forma, quella intera. Questo documento resta come storia delle prove (tavola 6 e prove d'inchiostro). Non produrre nuove versioni amorfe, tagliate o redatte.

20 dicembre 2026 · Proposta, da approvare · Autore: sessione "Art direction"

Valerio non ha capito la tavola 6 (il Bonnacon in tre stati), sia come idea sia come resa. Questo documento dice perché, e propone tre rese più leggibili. Il concetto lo ripensa la sessione trama; qui si decide solo come si vede. Meccaniche di riferimento: `design/mechanics/meccaniche-di-gioco.md` (le parti bianche sono "non scritte"; ogni riga mancante è un segnaposto con la sua categoria).

## Perché la tavola 6 non funziona

1. **Tre versioni affiancate della stessa creatura** sembrano tre varianti da scegliere. In realtà "tagliata" è lo stato naturale di una creatura selvatica, "intera" è dove si arriva giocando, e "redatta" o "corretta" riguarda solo le creature della Cancelleria. Non sono tre facce dello stesso mostro.
2. **Il bianco non dice cosa manca.** Una zampa bianca è una zampa senza motivo: nulla la lega a una riga della pagina.
3. **Le barre nere su tutto il corpo** si leggono come strisce o come una gabbia, non come censura.
4. **Manca il verbo.** Lo stato non è una cosa da guardare ma qualcosa che il giocatore cambia scrivendo.

## Tre proposte

Immagini in `assets/art/concept/page-states/`. Costo della prova: 4,5 crediti.

### A, la pagina e il corpo (spiega l'idea)

Una creatura sola e la sua pagina. Le righe vuote della pagina hanno ciascuna un'icona di categoria (aspetto, luogo, abitudine, paura, racconto) e le parti bianche del corpo hanno la stessa icona, unite da un filo d'oro tratteggiato. Il bianco smette di essere un difetto grafico e diventa **la riga che manca, disegnata sul corpo**.

- Uso: schermata del Bestiario, tutorial, tavola di spiegazione nel menu.
- Pro: spiega la regola senza una parola. Si aggancia alle "righe mancanti" già nelle meccaniche (I-38).
- Contro: serve una schermata, non basta il mondo di gioco.

### B, la sequenza di un incontro (spiega il verbo, consigliata)

La stessa creatura in tre momenti: **Incontro** (parti bianche, con il contorno tratteggiato di ciò che manca), **Scrittura** (un nastro d'inchiostro dal libro alla parte bianca, il colore si allarga dal bordo), **Completa** (colori pieni, filo d'oro). Non ci sono più tre alternative: c'è un prima e un dopo e un gesto in mezzo.

- Uso: tavola di presentazione del gioco, trailer, tutorial della prima creatura.
- Pro: si capisce da sola e mostra anche il gesto del giocatore. È già come funziona il gioco (Annotare colora una parte).
- Contro: è una sequenza, quindi va ripetuta per ogni creatura che si vuole spiegare.

### C, la creatura corretta è un'altra cosa (separa i due concetti)

La correzione della Cancelleria non è uno stato in più del Bonnacon. Si mostra su una creatura che la subisce davvero (qui il kelpie di Lady Ilda), **prima e dopo**: libera è calda, irregolare, con i colori suoi; corretta è raddrizzata, grigio-azzurra, con tratti neri di cancellatura e segni rossi da correttore nel margine. Non più barre su tutto il corpo, ma segni di penna sopra una creatura più povera.

- Uso: scena della Cancelleria, tavola del Redactor, tutorial del "sciogli la correzione".
- Pro: separa nettamente "mancano parti" (natura) da "è stata corretta" (potere), e il rosso e il grigio richiamano la Cancelleria già vista in Ostrand e Scrivenhold.
- Contro: richiede due versioni di ogni creatura corretta (circa 25 nel gioco).

## Raccomandazione

Usare **B per spiegare il verbo, A come tavola del Bestiario, C solo per le creature corrette**, e togliere la "redatta" come stato del Bonnacon: la redazione resta un'azione della Cancelleria sulle pagine, non una variante da affiancare. Nello shader (`storybook_world.gdshader`) i valori `page_state` 0, 1 e 3 restano come sono; il 2 (barre) si usa solo sul testo della pagina e sui rari casi di creatura appena redatta, ed è facile da togliere.

Da decidere con la sessione trama: quale riga manca al Bonnacon e quale parte del corpo diventa bianca per quella riga. Nella prova ho usato occhi, uno zoccolo e la groppa, come ipotesi.

## Le tre idee della sessione trama, rese sul Bonnacon

La sessione trama, con la nuova origine (D-042: la creatura nasce informe da una sorgente di inchiostro vivo e diventa ciò che di lei si racconta), propone tre idee. Per il Bonnacon la pagina dice solo "Burns.": nitida e a colori è la parte che brucia, manca la riga "le corna sono ricurve su sé stesse e non feriscono: non combatte, fugge". Le tre rese sono in `assets/art/concept/page-states/` (4,5 crediti).

| Idea | Come si vede | La mia lettura |
| --- | --- | --- |
| **1. Due stati: incerta e intera** (consigliata dalla trama) | Incerta: nitido solo ciò che la pagina nomina, il resto è inchiostro che sfuma e cola. Intera: forma, colore e filo d'oro. La Cancelleria non è un terzo stato: è una creatura incerta con un sigillo rosso | **È la resa più leggibile del corpo.** L'inchiostro che cola dice "non ancora formata" senza spiegazioni, non si confonde con la neve né con una zebra, e usa il materiale che il gioco ha già (l'inchiostro vivo). Il bianco carta non serve più per il corpo, quindi sparisce il problema col bianco |
| **2. Tre stati come un percorso** | Tagliata (parti bianche) verso intera, e la creatura corretta mostrata a parte, con sigillo e forbici per sciogliere la correzione | Più chiara della tavola 6 perché ha una direzione, ma resta più carica: tre linguaggi grafici (bianco, colore, barre) |
| **3. Nessuno stato sul corpo** | Creatura sempre intera e fedele al mito; righe mancanti e barre nere solo sulla pagina; la creatura della Cancelleria porta un sigillo di ceralacca con un filo rosso | Costa meno da produrre e si capisce subito. Perde il pilastro "una pagina mutilata si legge a colpo d'occhio" sul corpo, e in combattimento non si vede cosa la creatura sa o non sa |

**Raccomandazione:** idea 1 per il corpo, con il sigillo rosso della Cancelleria dell'idea 3 (è un oggetto, quindi si legge anche in bianco e nero e non richiede uno stato in più nello shader). Il mio piano tecnico, se Valerio sceglie questa:

- `page_state` passa da quattro a due valori (incerta e intera); il sigillo diventa un piccolo oggetto sulla creatura.
- L'incerta riusa il dissolvimento con rumore già nello shader (il fronte dell'inchiostro che torna) ma con soglia invertita: la parte non nominata resta in lavaggio seppia con colature, e il passaggio a "intera" è la stessa animazione di oggi.
- Le colature sono una texture scorrevole nel vertice basso della parte incerta; costo da misurare ma dello stesso ordine del resto.

Resta valido il resto del documento: la proposta A (pagina e corpo) si adatta a qualunque idea, perché lega le righe vuote della pagina alla parte incerta del corpo con lo stesso filo d'oro.

Nota: nell'idea 3 il rendering è più realistico dello stile scelto, perché il modello ha seguito il prompt in modo meno stretto; vale come schema, non come riferimento di stile.

## La creatura d'inchiostro che si fa conoscere (21/12/2026)

Idea di Valerio: finché la creatura non è nota, non si vede con la sagoma esatta e tutti i dettagli, ma come un mostro amorfo d'inchiostro che lascia nitidi solo i dettagli che la pagina già racconta. Prove: `assets/art/concept/page-states/ink1-bonnacon-gradi.jpg`, `ink2-scena-di-gioco.jpg`, `ink3-kappa-gradi.jpg`.

**Parere.** È la risposta giusta al problema della tavola 6, e coerente con D-042 (la creatura nasce informe dall'inchiostro vivo e diventa ciò che se ne racconta). Funziona perché: il verbo è visibile (annotare = l'inchiostro prende forma), non c'è bianco né barre da decifrare, e i dettagli nitidi sono indizi di gioco. Lettura delle prove: la scena di gioco (ink2) è la più riuscita, il kappa (ink3) legge benissimo, nel Bonnacon (ink1) il primo grado è ancora troppo "toro": la sagoma è già corretta. Va ordinato nel prompt e nello shader: al grado 0 la sagoma deve essere una massa senza arti riconoscibili.

**Tre modi per svilupparla.**
1. **Gameplay.** Ogni riga della pagina è un dettaglio nitido sul corpo. Il grado di conoscenza decide cosa si legge in combattimento: da ignota si vedono solo i telegrafi (bagliore bianco = parabile, inchiostro rosso = schivata), da intravista anche le zone dure, da nota i punti deboli. Annotare una parte la fa solidificare, e le parti ancora d'inchiostro si attraversano a metà danno (regola già nelle meccaniche delle parti non scritte).
2. **Shader.** Una maschera di conoscenza per parte (il canale R dei vertex color già in uso, esteso a 0-1) pilota un materiale inchiostro lucido nero con colature; lo stesso `page_progress` oggi usato per il fronte dell'inchiostro fa da transizione. Il contorno sepia si assottiglia con la conoscenza, e le parti nitide restano a colori. Un solo stato in più nel materiale, costo atteso vicino a zero perché riusa il ramo dissolvimento; da misurare.
3. **Coerenza con la trama (D-042).** L'inchiostro è la materia di partenza di ogni creatura: la Cancelleria non toglie dettagli, ma "asciuga" la creatura in una forma corretta con sigillo rosso, mentre il Redattore la copre. Le tre cose (informe, corretta, redatta) restano distinguibili: lucido con colature, opaca con sigillo, barra nera.

Da decidere con Valerio: scegliere tra le idee 1/2/3 sopra; questa si combina con l'idea 1 (due stati) trasformandola in una scala continua con solo i gradi estremi obbligatori.

### Decisione D-045 e applicazione (21/12/2026)

Valerio ha approvato ("Ok mi piace") la creatura d'inchiostro fusa con l'idea 1 della trama. Regola: informe → intravista → intera, **prima ciò che fa paura, per ultimo il volto**; la Cancelleria asciuga la creatura con sigillo rosso; barre nere solo sulla pagina.

- **Tavola 6 rifatta:** `assets/art/concept/page-states/tavola6-creature-inchiostro.jpg` (job 039b268b-2ac7-4a0d-958b-b577e64b8ac1). Il primo grado non ha più testa, corna né zampe: colonne che colano. Il modello ha prodotto quattro pannelli invece di tre; leggono comunque bene la scala (informe, groppa formata, quasi intera, scritta). Resta un'ombra di "toro" nella massa: nello shader e nel modello 3D la massa informe va tenuta bassa e senza arti.
- **Shader:** `storybook_world.gdshader` ha il nuovo `page_state` 4 (inchiostro) e `page_knowledge` 0-1. Ordine di rivelazione nel canale G dei colori dei vertici (G = 1 si forma subito). Inchiostro lucido a banda, colatura verso il basso, filo d'oro sulla parte che si sta formando. Compila in Godot 4.7.2 headless. Prova nel prototipo con `5` e `K`/`L` (o `--state=4 --knowledge=0.5`); evidenza in `production/qa/evidence/art-style-test/stato-inchiostro-conoscenza-0-05-1.jpg` (render software, colori slavati: vale come prova di funzionamento, non come look finale). Costo su GPU da misurare.
- **Ancora da fare:** contorno che si assottiglia con la conoscenza, sigillo rosso come oggetto, mappatura riga-parte per ogni creatura (a cura di bestiario e trama).
