# Stati della pagina: tre proposte di resa visiva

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
