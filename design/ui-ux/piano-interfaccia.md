# Piano: menu, scritte a schermo e dialoghi

Sessione interfaccia, 22 dicembre 2026. **Proposta (P-10)**: stile e scelte del §9 li decide Valerio. Parte da D-004, D-026, D-050, D-052, D-057 e dal §8 di [meccaniche-di-gioco.md](../mechanics/meccaniche-di-gioco.md).

## 1. In breve

- **91 elementi** in 9 gruppi (§4). Di questi ne esistono 16 (e 13 in parte), quasi sempre in forma provvisoria.
- **Stile unico: "il quaderno e i fogli sciolti".** I menu sono il quaderno di Wren, le scritte in gioco sono foglietti e inchiostro, il mondo resta senza filtro.
- **Ordine:** prima il kit comune, poi dialoghi e scritte che servono al vertical slice, poi titolo, pausa, opzioni e salvataggi, infine il quaderno completo.
- **Due problemi trovati:** il progetto non ingrandiva l'interfaccia con la finestra (risolto con il kit), e il carattere "da incisione" IM Fell non ha la **Ḫ** di Ḫumbaba.

## 2. Stile

Tavole di riferimento (concept, le parole disegnate dall'AI non sono testi veri):

![Testi a schermo](../../assets/art/concept/ui/testi-a-schermo-tavola-2026-12-22.jpg)

![Menu](../../assets/art/concept/ui/menu-tavola-2026-12-22.jpg)

Bozzetti con i caratteri e i testi veri, a 1920 × 1080:

![Dialogo](../../assets/art/concept/ui/bozzetto-dialogo-2026-12-22.jpg)

![Pausa](../../assets/art/concept/ui/bozzetto-pausa-2026-12-22.jpg)

### Regole

| Tema | Regola |
| --- | --- |
| Materiali | Carta `#F2E6CB` con bordo strappato per ciò che è di passaggio, pagina rilegata per ciò che resta (quaderno, opzioni) |
| Colori | Testo e linee seppia `#2B1D14`, mai nero puro. Oro `#D9A441` solo per ciò che si può scegliere o usare. Grafite `#6E6A64` per il testo secondario e grande |
| Selezione | Sottolineatura d'oro disegnata da un pennino **e** pennino a lato: mai il solo colore |
| Movimento | Il foglio entra in 0,15-0,25 s; la riga nuova si scrive; si gira pagina per cambiare scheda. Con "riduci movimento" tutto è una dissolvenza |
| Suono | Carta, pennino, sigillo. Da chiedere alla sessione audio |
| Icone | Incisione a un colore, riconoscibili a 48 px, forma diversa per ogni significato |
| Ornamenti | Edera e angoli solo nei menu a schermo pieno; le scritte in gioco sono pulite |

### Caratteri (tutti OFL, copertura controllata sui file)

| Uso | Carattere | Ḫ ḫ | Nota |
| --- | --- | --- | --- |
| Titoli, nomi di chi parla | IM Fell English SC | no | Con EB Garamond come ripiego automatico (`FontVariation.fallbacks`) |
| Testo corrente, menu, dialoghi | EB Garamond | sì | Carattere principale |
| Note a mano di Wren, lettere | Caveat | no | Stesso ripiego. Mai per testo obbligatorio |
| Alta leggibilità (opzione) | Andika | sì | Sostituisce tutti gli altri (§8 delle meccaniche) |

### Misure (a 1920 × 1080)

| Cosa | Valore |
| --- | --- |
| Impostazioni del progetto | base 1152 × 648 (come le schermate esistenti), `stretch/mode = canvas_items`, `aspect = expand`; nel codice `UiKit.px()` converte le misure a 1080p |
| Margine di sicurezza | 5% per lato |
| Testo minimo | 28 px; dialoghi e sottotitoli 32-34 px; titoli 56-72 px |
| Tre dimensioni del testo | 100%, 125%, 150%: i riquadri crescono in altezza, non tagliano mai |
| Contrasto | almeno 4,5:1 per il testo, 3:1 per icone e testo grande |

## 3. Spazi per i testi degli NPC

Misurati sui 7 file `.dialogue` di oggi: 935 righe (metà sotto i 69 caratteri, 95 su 100 sotto i 100, la più lunga 118), 99 risposte (la più lunga 58), 51 etichette di chi parla.

| Spazio | Quando | Dove | Capienza | Comportamento |
| --- | --- | --- | --- | --- |
| **Riquadro di dialogo** | conversazioni e scene | in basso, 1320 × 212 | 2 righe da circa 75 caratteri; 3 con testo grande o italiano | testo a scrittura, un tasto completa e uno avanza; registro rileggibile |
| **Targhetta del nome** | dentro il riquadro | sopra il testo | 30 caratteri | ritratto inciso per i personaggi con nome, emblema del mestiere per gli altri |
| **Risposte** | scelte | colonna sopra il riquadro, a destra | 2-4 risposte, 60 caratteri, 2 righe l'una | mai a tempo; la prima ha il focus |
| **Fumetto di passaggio** | battute di paese, inseguimenti | sopra la testa | 40 caratteri, 1 riga | 3 s, al massimo 2 insieme, sparisce oltre 12 m |
| **Sottotitolo** | scene, voci, suoni importanti | in basso al centro, fondo seppia | 2 righe da 45 caratteri | suoni tra parentesi quadre con la direzione |
| **Nome e tasto sopra un NPC** | quando si può parlare | sopra la testa | 24 caratteri più il tasto | solo quello più vicino |
| **Lettera o cartello** | oggetti da leggere | foglio al centro | pagine da circa 600 caratteri | si sfoglia; anche in carattere leggibile |
| **Lettura della pagina** | rifugio e Passage | il quaderno | la riga letta si illumina | voce e testo insieme |

Il sistema è Dialogue Manager, già nel progetto: si scrive un **balloon nostro** che usa il suo esempio come base, senza toccare i testi della sessione trama. Italiano e inglese passano per `locale/*.po`, con un margine del 30% di lunghezza.

## 4. Elenco completo

Stato: **C'è** (nel gioco, da vestire con lo stile), **Parziale**, **Da fare**. Fase del §6. "Con" indica la sessione che ha già il sistema: questo piano dà lo stile, non rifà il lavoro.

### A. Avvio e sistema

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| A01 | Schermata dei loghi e avviso di salvataggio automatico | Da fare | 4 |
| A02 | Scelta della lingua al primo avvio | Parziale | 2 |
| A03 | Preset di accessibilità (vista, udito, movimento) | C'è | 2 |
| A04 | Schermata del titolo (Continua, Nuova storia, Carica, Opzioni, Crediti, Esci) | Da fare | 2 |
| A05 | Nuova partita e scelta dello slot | Da fare | 2 |
| A06 | Aspetto iniziale di Wren | Parziale | 2 |
| A07 | Caricamento, con una riga del Bestiario | Da fare | 2 |
| A08 | Introduzione e cartigli di capitolo | Da fare | 2 |
| A09 | Titoli di coda | Da fare | 4 |
| A10 | Schermata di errore o salvataggio rovinato | Da fare | 2 |

### B. Pausa e opzioni

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| B01 | Menu di pausa | Da fare | 2 |
| B02 | Opzioni: Gioco (lingua, aiuti, numeri di danno) | Da fare | 2 |
| B03 | Opzioni: Video (schermo, risoluzione, qualità, luminosità) | Da fare | 2 |
| B04 | Opzioni: Audio | C'è | 2 |
| B05 | Opzioni: Comandi e rimappatura (tastiera, mouse, pad) | Da fare | 2 |
| B06 | Opzioni: Visuale e camera | Da fare | 2 |
| B07 | Opzioni: Testo e sottotitoli | Da fare | 2 |
| B08 | Opzioni: Accessibilità (segnali, colori, movimento) | Parziale | 2 |
| B09 | Opzioni: Pagine a matita (con combattimento, PR 358) | Parziale | 2 |
| B10 | Salva e carica (segnalibri) | Da fare | 2 |
| B11 | Conferme (esci, sovrascrivi, ripristina) | Da fare | 2 |
| B12 | Regolazione della luminosità e dell'area sicura | Da fare | 4 |

### C. Quaderno di Wren

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| C01 | Cornice del quaderno con schede laterali | Parziale (schede Pagine, Banco, Kit, Mappa in alto, anche con LB/RB) | 3 |
| C02 | Indice delle creature per terra | Parziale | 3 |
| C03 | Pagina della creatura (tre stati) | C'è | 3 |
| C04 | Appunti e collegamento di una riga | Parziale | 3 |
| C05 | Missioni | Da fare | 3 |
| C06 | Racconti raccolti e fonti | Da fare | 3 |
| C07 | Mappa | C'è | 3 |
| C08 | Pagina di Wren: Passage e slot | Da fare | 3 |
| C09 | Albero delle abilità (con inventario) | C'è (si apre dalla scheda Kit) | 3 |
| C10 | Kit da caccia (con inventario) | C'è (scheda Kit: cintura, scorte, rastrelliera) | 3 |
| C11 | Banco delle armi (con inventario) | Parziale | 3 |
| C12 | Aspetto e vestiti di Wren | C'è | 3 |
| C13 | Collezionabili per terra (con inventario) | C'è a Stillmere (25 pezzi, pagina Raccolte); altre terre e interni da fare | 3 |
| C14 | Pagine d'aiuto | Parziale | 3 |
| C15 | Statistiche e tempo di gioco | Da fare | 4 |

### D. Rifugio, commercio e ricompense

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| D01 | Lettura alla sosta (salva, riposa, cambia Passage) | Parziale | 3 |
| D02 | Passa il tempo fino ad alba o notte | Da fare | 3 |
| D03 | Mercante leprecauno (con inventario) | Da fare | 3 |
| D04 | Rastrelliera e dispensa (con inventario) | Da fare | 3 |
| D05 | Ricompensa di pagina e paga della Chancery | Da fare | 3 |
| D06 | Mensola della locanda | Da fare | 4 |

### E. A schermo mentre si gioca

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| E01 | Vita, stamina e Flow | C'è | 1 |
| E02 | Nome della creatura e Resolve | C'è | 1 |
| E03 | Mirino | C'è | 1 |
| E04 | Minimappa a pagina strappata | C'è | 1 |
| E05 | Bussola con i segni del giocatore | Da fare | 3 |
| E06 | Ruota degli strumenti | C'è | 1 |
| E07 | Passage attivo | C'è | 1 |
| E08 | Icona di Inkweight e meteo | Da fare | 3 |
| E09 | Agganci delle parti e segnali fuori schermo (con combattimento, PR 358) | Parziale | 1 |
| E10 | Barra della formula (Catalogue) | C'è | 1 |
| E11 | Indicatore del lancio con la fionda o l'arco | Parziale | 1 |
| E12 | Velo di Wren che sbiadisce (vita bassa) | Da fare | 1 |
| E13 | Indizi di studio evidenziati | Da fare | 3 |

### F. Avvisi e suggerimenti

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| F01 | Tasto di interazione sopra oggetti e persone | Da fare | 1 |
| F02 | Suggerimento di comando, una riga | C'è | 1 |
| F03 | Nota a margine: riga nuova | C'è | 1 |
| F04 | Oggetto o moneta raccolti | Da fare | 1 |
| F05 | Missione iniziata, aggiornata, conclusa | Da fare | 1 |
| F06 | Passage imparato | C'è | 1 |
| F07 | Nome del luogo entrando in una zona | Da fare | 1 |
| F08 | Salvataggio automatico in corso | Da fare | 1 |
| F09 | Creatura fuggita | C'è | 1 |
| F10 | Controller scollegato | Da fare | 2 |
| F11 | Coda degli avvisi (uno alla volta, mai sopra un dialogo) | Da fare | 1 |

### G. Dialoghi e testi degli NPC

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| G01 | Riquadro di dialogo | Da fare | 1 |
| G02 | Targhetta del nome | Da fare | 1 |
| G03 | Ritratti incisi ed emblemi | Da fare | 1 |
| G04 | Risposte | Da fare | 1 |
| G05 | Fumetto di passaggio | Da fare | 1 |
| G06 | Sottotitoli di scena | Da fare | 1 |
| G07 | Sottotitoli dei suoni con direzione | Da fare | 1 |
| G08 | Registro della conversazione | Da fare | 2 |
| G09 | Lettere, lapidi e cartelli | Da fare | 1 |
| G10 | Bande da scena e salto della scena | Da fare | 2 |

### H. Momenti speciali

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| H01 | Creatura tornata nella pagina | Parziale | 1 |
| H02 | Wren cade e torna al rifugio | Da fare | 1 |
| H03 | Caccia persa | Da fare | 2 |
| H04 | Fine di un capitolo | Da fare | 3 |
| H05 | Finale: il libro aperto | Da fare | 4 |
| H06 | Modalità foto | Da fare | 4 |

### I. Kit comune (sotto a tutto)

| ID | Elemento | Stato | Fase |
| --- | --- | --- | --- |
| I01 | Tema Godot (colori, caratteri, stili) | Da fare | 0 |
| I02 | Foglio e pagina riutilizzabili (nove riquadri) | Da fare | 0 |
| I03 | Pulsante, scheda, cursore, casella, elenco | Da fare | 0 |
| I04 | Glifi di tastiera, Xbox e PlayStation che seguono l'ultimo usato | Da fare | 0 |
| I05 | Pila delle schermate (indietro, pausa, focus) | Da fare | 0 |
| I06 | Puntatore del mouse a pennino | Da fare | 0 |
| I07 | Icone di strumenti, materiali, stati | Parziale | 0 |
| I08 | Animazioni e suoni comuni | Da fare | 0 |

## 5. Come si naviga

```text
Titolo ─ Continua / Nuova storia / Carica / Opzioni / Crediti / Esci
Gioco ─ Esc o Start → Pausa ─ Riprendi / Quaderno / Opzioni / Carica l'ultima lettura / Titolo
      ─ Tab o Select → Quaderno ─ Pagine · Banco · Kit · Mappa   (schede di I-76; Wren e Aiuto dentro)
      ─ Rifugio → Lettura alla sosta ─ Leggi · Passage · Banco · Aspetta
```

Ogni schermata si usa con solo il pad e con solo la tastiera, apre con un elemento già selezionato, si chiude con lo stesso tasto "indietro" e ridà il focus a chi l'ha aperta.

## 6. Piano di lavoro

| Fase | Cosa | Finita quando |
| --- | --- | --- |
| 0. Kit | Tema, caratteri, risoluzione, foglio, glifi, pila delle schermate (gruppo I) | Una schermata di prova passa il controllo a 1280×720, 1920×1080 e 2560×1080 |
| 1. Parlare e capire | Dialoghi, sottotitoli, fumetti, avvisi; HUD vestito con il tema (E, F, G) | La scena dell'approdo di Stillmere si gioca tutta con il nostro riquadro, in inglese e italiano |
| 2. Guscio | Titolo, pausa, opzioni, salvataggi, caricamento (A, B) | Si va dal titolo al gioco e ritorno con solo il pad |
| 3. Quaderno e rifugio | Le schede e il mercante, insieme alla sessione inventario (C, D) | Screenshot di ogni scheda in `production/qa/evidence/` |
| 4. Rifiniture | Loghi, crediti, finale, foto | Verso la fine dello slice |

Ogni fase: codice in `src/ui/`, test in `tests/`, screenshot conservati.

**Crediti:** spesi 0,50 (saldo 221,12 prima). Restano da fare, in ordine: ritratti incisi (una tavola ogni 6-8 personaggi), icone degli strumenti, ornamenti. Stima 3-4 crediti con Muse, prima di ogni lotto si ricontrolla il saldo e la riserva di 100.

## 7. Chi fa cosa

| Parte | Sessione |
| --- | --- |
| Kit, dialoghi, sottotitoli, avvisi, titolo, pausa, opzioni, salvataggi | Interfaccia (questa) |
| Banco, Kit, albero, collezionabili, mercante: regole e contenuti | Inventario e abilità |
| HUD di combattimento, segnali, Pagine a matita | Combattimento |
| Testi, nomi, chi parla | Trama |
| Suoni dell'interfaccia | Audio |

## 8. Conflitti trovati

1. Il §8 delle meccaniche dice "nessuna minimappa"; D-052 approva la minimappa tonda. Vale D-052; il documento va allineato (sessione meccaniche).
2. `art-direction.md` descrive la vita come macchia d'inchiostro con calamaio; D-052 approva la barra a tre tratti. Vale D-052 (sessione art direction).
3. `art-direction.md` e `ui_palette.gd` riservano il rosso alla Cancelleria, il cui ruolo è stato rifiutato (P-07). Nell'interfaccia il rosso non si usa finché P-07 è aperta.

## 9. Scelte per Valerio

1. **Come parlano gli NPC.** Consigliato: riquadro in basso con ritratto inciso, fumetto solo per le battute di passaggio. Alternative: fumetti sopra la testa per tutto; riquadro senza ritratti (meno lavoro).

## 10. Skill usate

`game-ui-ux` (scala, margine di sicurezza, focus, pila delle schermate, misure minime del testo) e `godot-ui-control` (impostazioni di stretch, tema, focus, prova a più risoluzioni). `ux-design` servirà schermata per schermata nelle fasi 1-3.

## 11. Kit comune (fase 0, fatto il 22/12)

`src/ui/kit/` (UiKit, PaperPanel, ScreenStack, InputGlyphs), `assets/ui/` (caratteri OFL, pezzi dipinti, tema). Prova: `tools/godot/capture_ui_kit.tscn`; screenshot in `production/qa/evidence/ui-kit/`. Restano del gruppo I: puntatore a pennino, icone, animazioni e suoni.

![Kit](../../production/qa/evidence/ui-kit/kit-1920x1080.jpg)

## 12. Riquadro di dialogo (fase 1, fatto il 22/12)

`src/ui/dialogue/dialogue_balloon.gd` (`DialogueBalloon.open(parent, risorsa, cue, stati, scala_testo)`): foglio in basso, targhetta, anello del ritratto, risposte su biglietti, testo da 100% a 150%. Il ritratto mostra l'iniziale finché non esiste `assets/ui/portraits/<nome>.png`. Prova: `tools/godot/capture_dialogue.tscn`.

`NpcTalk` (nodo di `stillmere_world.tscn`) mostra il suggerimento «Parla» al molo (POI S04a), ferma il gioco e apre la scena dell'approdo; i testi italiani sono in `locale/it.po`; la risposta scelta è indicata dalla penna e dalle altre attenuate.

Pim e il barcaiolo sono all'approdo (`Villager`), con i ritratti dai modelli; chi parla gesticola. Le scelte sono in `GameSession.story` (`StoryState`) e finiscono nel salvataggio.

![Dialogo](../../production/qa/evidence/dialogue/dialogo-risposte.jpg)

## 13. Comandi (I-101, fatto il 22/12)

`ControlsScreen`, dal libro: tastiera e controller per ogni azione, scambio se l'input è già usato, salvataggio in `user://settings.cfg`, ripristino. Esc e Start restano alla pausa. Fatta sul kit, senza l'add-on Maaack (avrebbe richiesto di rifarne tutto lo stile). Manca: nomi PlayStation nella schermata e sensibilità/inversione della camera.

![Comandi](../../production/qa/evidence/dialogue/comandi.jpg)

## 14. Menu principale, pausa, grafica e suggerimenti (22/12)

Il gioco si apre su `src/ui/menu/main_menu.tscn`: scelta della terra (Stillmere, Cedar Deep, Hollow Plains, campo di prova), Grafica, Audio, Comandi, Lingua, Esci. Entrando dal menu, `PlayKit` aggiunge alla terra HUD, libro, suggerimenti e menu di pausa (Esc o Start) se la scena non li ha.

Grafica (`GraphicsSettings`, `user://settings.cfg`): schermo intero, dimensione finestra, qualità, risoluzione 3D, antialiasing, sincronia verticale, limite fotogrammi.

Suggerimenti a schermo per fionda, palline della fionda e Passo: una riga, una volta sola, va via da sola dopo 14 secondi. Il testo della fionda descrive il comando nuovo (tieni per mirare, lascia per tirare) della sessione armi.

![Menu](../../production/qa/evidence/menu/menu.jpg)

![Suggerimento](../../production/qa/evidence/menu/suggerimento.jpg)

## 15. HUD in pergamena (22/12)

Barra di vita, suggerimenti, richieste di azione, note a margine, «Parla» e scritte delle porte stanno su strisce di carta strappata (`PromptSlip`, `src/ui/kit/prompt_slip.gd`); la mappa tonda usa la stessa carta. In basso al centro richiesta di azione, formula e suggerimento stanno in un'unica colonna, così non si coprono; la scritta delle porte sta sopra. Le scritte sui luoghi (`Station`) sono a schermo, non più nel mondo.

![Stillmere](../../production/qa/evidence/menu/pergamena-stillmere.jpg)

![Pianure](../../production/qa/evidence/menu/pergamena-pianure.jpg)

## 16. Menu, gamepad e transizioni a 1080p (23/12)

- **Menu iniziale:** il dipinto di Stillmere (concept 03, `assets/ui/menu/backdrop.jpg`) si muove lentissimo dietro la pagina, che sta a sinistra. Voci a 34 px.
- **Gamepad:** A sceglie e B torna indietro in ogni menu (`ui_accept` e `ui_cancel` in `project.godot`). Richieste a schermo, suggerimenti e piè di pagina dei menu nominano il tasto dell'ultimo dispositivo usato (`GameSession.glyphs`, `HintData.key_label`).
- **Transizioni:** menu, pausa e riquadro di dialogo salgono in dissolvenza; tra menu e terre c'è il buio del libro chiuso (`ScreenFade`). Con «riduci movimento» restano solo le dissolvenze.
- **Dialoghi:** mentre si parla la barra, la mappa e i suggerimenti si nascondono.
- **Audio:** stessa pagina degli altri menu, con cursori a goccia d'inchiostro.

![Schermate](../../production/qa/evidence/menu/tavola-schermate-1080p.jpg)

## 17. Menu e sottomenu: la tavola illustrata (24/12)

Valerio ha scelto lo stile **C** tra tre proposte: nessun foglio di carta, parole sul dipinto sotto un velo d'inchiostro, oro per ciò che è scelto, **Fraunces** per i titoli e **Alegreya Sans** per il resto (OFL, coprono Ḫ). Vale per i menu; scritte a schermo, dialoghi e quaderno restano in pergamena (§2). Sostituisce le regole del §2 solo per i menu.

```text
Titolo ─ Continua / Nuova partita / Carica / Opzioni / Crediti / Esci
Pausa  ─ Riprendi / Opzioni / Torna all'ultima lettura / Menu principale / Esci   (le ultime tre chiedono conferma)
Opzioni ─ Gioco · Video · Audio · Comandi · Accessibilità   (LB/RB, Q/E o clic)
```

- **Segnalibri:** tre, con terra, data e pagine; "Nuova partita" usa il primo vuoto, se sono pieni chiede quale sovrascrivere. Il salvataggio tiene una copia `.bak`.
- **Comandi:** sensibilità e inversione della visuale, poi tutti i tasti.
- **Codice:** `src/ui/menu/` (`menu_style.gd`, `menu_sheet.gd`, `options_hub.gd`, `options_page.gd`, `slots_screen.gd`, `confirm_dialog.gd`, `credits_screen.gd`). Foto: `tools/godot/capture_menus.tscn`.
- **Non c'è ancora:** dimensione del testo, schermata di caricamento con una riga del Bestiario, regolazione di luminosità e area sicura.

![Menu](../../production/qa/evidence/menu/tavola-menu-illustrata.jpg)
