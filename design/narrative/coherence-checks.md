# Controlli di coerenza delle missioni

Data: 20 dicembre 2026. Fatti con la skill `quest-narrative-coherence`: i cinque passi della skill, una riga per missione sceneggiata. Fonti lette: `docs/world-lore.md` e `docs/quest-registry.md`.

| Passo | M-00 | M-01 | M-02 | M-04 | M-05 | M-06 | M-07 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Mondo letto | sì | sì | sì | sì | sì | sì | sì |
| 2. Registro letto | sì | sì | sì | sì | sì | sì | sì |
| 3. Nessuno scontro con altre missioni | sì | sì | sì | sì | sì | sì | sì |
| 3. Nessuna contraddizione con il canone | sì | sì | sì | corretto | sì | sì | corretto |
| 3. Ogni personaggio è vivo e libero | sì | sì | sì | sì | sì | sì | sì |
| 3. Ogni luogo esiste o viene introdotto | sì | sì | sì | sì | sì | sì | sì |
| 3. Le fazioni agiscono secondo i loro rapporti | sì | sì | sì | sì | sì | sì | sì |
| 3. Ricompense coerenti | sì | sì | sì | sì | sì | sì | sì |
| 4. Elemento del canone richiamato | Compilatrice | Hodag | Uomo selvatico | Tarantasio, Correttore | Ḫumbaba | Khodumodumo | Yamata no Orochi |
| 4. Filo che avanza | Il Bestiario | Il Bestiario | L'uomo selvatico | Il Bestiario, l'uomo selvatico | Gli Unbound | Il Bestiario | Il Bestiario |
| 5. Riga nel registro | sì | sì | sì | sì | sì | sì | sì |

## Cosa è stato trovato e corretto

| Dove | Problema | Correzione |
| --- | --- | --- |
| M-04, scheda di Tarantasio | Il racconto in italiano diceva ancora che un eroe uccise il drago e che poi il lago fu prosciugato | Allineato alle due versioni: qualcuno lo fermò, e dopo il lago si ritirò |
| M-07, sceneggiatura | Dal cielo scendeva una piuma del Simurgh, ma le tre piume arrivano già alla fine di M-04 | Tolta: le tre piume sono già nel cappotto |
| M-07, sceneggiatura | Il serpente era "in pezzi": nel gioco le creature non muoiono | Ora giace "disfatto" e torna sulla pagina |
| S-BO1, S-VA2, F-01 | Davano inchiostro vivo come ricompensa. Regola del mondo: l'inchiostro si recupera solo sciogliendo una correzione | Ricompense cambiate |
| S-AQ3 | Impossibile da completare se l'uomo selvatico viene catalogato in M-04 | La missione si chiude da sola in quel caso |
| Story bible | Il finale diceva che Wren "va avanti come persona" | Allineato alla trama: Wren resta la nuova voce del libro e ha bisogno di qualcuno che lo legga |
| Registro | M-05 e M-07 avevano committenti senza nome | Lord Halvard Fell; Old Tam e Old Edda |

## Elementi nuovi e loro ragione nel mondo

| Elemento | Ragione |
| --- | --- |
| Lord Halvard Fell | È il "signore del bosco" già previsto a Cedar Deep, ora con un nome |
| Maren, Old Tam, Old Edda | Sono l'ultima figlia e i due anziani del racconto del serpente |
| La vecchia nascosta delle Hollow Plains | Richiama la donna nascosta del racconto di Khodumodumo, ed è l'unica che lo ricorda intero |
| I capifamiglia, il mandriano, il carrettiere, i boscaioli | Comparse senza nome, legate al conflitto locale di ogni terra |

## Cosa resta aperto

- La colonna dell'economia nel registro è ancora "Da definire": le quantità spettano al progetto delle meccaniche.
- La scheda di Tarantasio in `design/bestiary/bestiario.md` dice ancora "il lago fu prosciugato". Quel file non è della sessione della trama.

## Atto III: controllo in cinque passi (20 dicembre 2026)

Fatto con la skill `quest-narrative-coherence` su M-08, M-09, M-10, M-11, M-12, M-13 e F-03, prima e dopo la scrittura delle sceneggiature in `act3-*-script.md`.

| Passo | Esito |
| --- | --- |
| 1. Mondo caricato | `docs/world-lore.md` letto per intero |
| 2. Registro caricato | `docs/quest-registry.md`: chi assegna, luoghi, ricompense |
| 3. Validazione | Tre contraddizioni trovate e corrette, vedi sotto. Nessun personaggio in due posti: Master Bren è all'Archivio (M-08), poi a Scrivenhold (M-12, M-13); Tessel ai Narrows, poi a Scrivenhold; Calla sul Floe solo in M-11 |
| 4. Ancoraggio | Ogni missione riprende un filo esistente: la brutta copia (M-08), la famiglia di Pim e l'uomo selvatico (M-09), gli Unbound (M-10, F-03), l'ufficio del Correttore (M-11, M-12), il Bestiario (M-13) |
| 5. Registro | Le righe esistevano già come bozze. Aggiunti il rimando alle sceneggiature e la nota su M-04 |

Contraddizioni trovate e corrette:

- **Il kelpie di Lady Ilda.** La prima stesura del capitolo 9 faceva restituire a Lady Ilda il kelpie corretto, che però viene sciolto in M-03. Ora la creatura è l'hodag corretto dal Correttore alla fine dell'atto I, che nella sceneggiatura dello slice "fa la guardia a una rocca".
- **Lady Ilda vista per la prima volta.** Nel gioco completo riceve Wren già in M-03: la frase è stata tolta.
- **Ḫumbaba nel finale.** M-08 chiede due terre su tre, quindi Cedar Deep può non essere stata giocata. Il racconto di Ḫumbaba è ora tra le brutte copie di Pulpwater Mill, e la scena finale ha una variante per chi non lo ha mai incontrato.

Segnalati dal level design di Stillmere e risolti:

- **M-04 richiede M-03, ma lo slice salta M-03.** Resta così nel gioco completo. Nello slice M-04 si apre dopo M-02: scritto in `vertical-slice.md`, `missioni.md` e nel registro.
- **Dove vive l'uomo selvatico.** La scheda del bestiario dice "boschi fitti delle valli d'alta montagna", la trama diceva "boschi in salita". Sono lo stesso posto: ora la trama dice "i boschi fitti della valle che sale dal lago verso i pascoli alti". La scheda del bestiario non va cambiata.

Elementi nuovi e loro ragione nel mondo:

| Elemento | Ragione |
| --- | --- |
| Ansa, Dorric | Sono i "capi delle due rive" già previsti per M-10, ora con un nome |
| Corwen | Dà un volto ai "rivali" di Tessel previsti per F-03 |
| La custode delle maree | Viene dal racconto del Bakunawa: i suoi movimenti servono da calendario. Presenta M-10 per conto dei due capi, che non stanno nella stessa stanza |
| Il capitano, la medica, i cacciatori | Comparse senza nome, legate al conflitto locale |
| Edmer Reed | Il nome che l'Autore si era tolto dalla pagina, previsto dalla scaletta |

Non controllato: le ricompense in numeri, che spettano al progetto delle meccaniche, e i nomi dei due Passage nuovi (Bakunawa, akhlut, nue).
