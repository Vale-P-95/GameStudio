# Piano di localizzazione

Per: Prototipo, Narrativa, Bestiario, UI. Non decide lingue di uscita (decisione di Valerio, vedi §6). Obiettivo: non rifare lavoro, quindi scelte da fare subito nel prototipo.

## 0. Verificato e non verificato
| Punto | Stato |
|---|---|
| Godot supporta traduzioni CSV e gettext (.po/.mo) | Verificato (doc Godot 4.7, meta-descrizione) |
| Il progetto ha già `internationalization/locale/translations_pot_files` con 4 file `.dialogue` (project.godot, riga 198) | Verificato nel repo; i file in `design/narrative/dialogue/` sono 7: ne mancano 3 nell'elenco (act3_narrows_floe, act3_pulpwater_stillmere, act3_scrivenhold_ending) |
| Steam, ottobre 2026, lingua dei giocatori (survey hardware/software): inglese 39,04 %, cinese semplificato 21,98 %, russo 10,14 %, spagnolo 4,83 % | Verificato, ma riportato da una testata di terzi (ixbt.games), che cita solo queste quattro lingue |
| Percentuali di tedesco, portoghese brasiliano, francese, giapponese, coreano, italiano, turco, polacco | **Non verificate**: non ho trovato dati leggibili. Lista priorità sotto = ipotesi di buon senso |
| Dettagli di PO su contesto e plurali, generazione POT in Godot | Da conoscenza generale: la pagina doc era troncata; da confermare in progetto |
| Cinese semplificato in crescita su Steam | Verificato (GamingOnLinux, settembre 2026, senza cifre) |

## 1. Formato: PO (gettext), non CSV
Raccomandazione: **PO**.
- Il sistema Dialogue Manager in uso genera già POT dai `.dialogue` (setting presente nel repo): un solo flusso per dialoghi e testi UI.
- PO ha contesto (`msgctxt`) e plurali nativi; CSV no (da confermare in progetto), e un testo con virgole o a capo in CSV si rompe facilmente.
- Strumenti di traduzione (Poedit, Weblate, servizi di traduttori) leggono PO.
- Un file `.po` per lingua in `locale/`, sorgente = inglese (vedi §2).

## 2. Lingua sorgente
Oggi testi e design sono in italiano. Consiglio: **testi di gioco scritti in inglese come lingua sorgente** (la pagina Steam e il mercato principale lo richiedono), italiano come prima traduzione. Chiavi stabili e leggibili (§3), non il testo come chiave, così riscrivere una frase non invalida le traduzioni. Decisione per Narrativa/Valerio: se la prima stesura resta in italiano, tradurre in inglese subito prima del vertical slice.

## 3. Struttura delle chiavi
Formato `AREA.ENTITA.CAMPO`, maiuscolo, senza spazi, niente numeri progressivi dove esiste un nome.

| Contenuto | Esempio di chiave |
|---|---|
| UI | `UI.MENU.PLAY`, `UI.HUD.RESOLVE` |
| Bestiario, pagina creatura | `BEST.HODAG.NAME`, `BEST.HODAG.HABITAT`, `BEST.HODAG.LORE_1`, `BEST.HODAG.WEAKNESS`, `BEST.HODAG.LINE_1` (righe della pagina, una chiave per riga) |
| Passage e Warden | `PASSAGE.BELLOW.NAME`, `PASSAGE.BELLOW.DESC` |
| Oggetti, armi | `ITEM.SWORD_REED.NAME`, `ITEM.SWORD_REED.DESC` |
| Missioni | `QUEST.SQ01.TITLE`, `QUEST.SQ01.STEP_2` |
| Dialoghi | ID di Dialogue Manager `[ID:...]` per riga, derivato da scena e parlante, es. `DLG.STILLMERE.JETTY.WREN_01` |
| Luoghi | `LOC.STILLMERE.NAME`, `LOC.THE_SINK.NAME` |

Regole: una riga di pagina del Bestiario = una chiave (le pagine sono la meccanica: le righe sbloccate sono la valuta di progressione, quindi devono poter essere tradotte e conteggiate separatamente). Nomi proprietari (Wren, Stillmere, The Sink, Passage, Warden) sono voci di un glossario (`docs/glossario.md`), da non tradurre o da tradurre solo con approvazione. Un `msgctxt` per distinguere omonimi (es. "Read" verbo del Bestiario contro "Read" etichetta).

## 4. Cosa impostare subito nel prototipo
1. **Nessuna stringa nel codice**: ogni testo visibile passa da `tr("CHIAVE")` o da `tr_n` per i plurali. Regola di PR: niente testo hardcoded.
2. Aggiungere i 3 `.dialogue` mancanti a `translations_pot_files` e abilitare la generazione ID per riga.
3. **Cartella `locale/`** con `source.pot` (generato) e `en.po`, `it.po`.
4. **Cambio lingua a runtime** (`TranslationServer.set_locale`) nel menu opzioni, salvataggio nelle impostazioni.
5. **Font**: scegliere un font principale con copertura latina estesa e cirillica, e prevedere un font di ripiego per cinese/giapponese/coreano (set di caratteri grande; usare font di sistema o un font aperto, licenza da controllare). Ripiego font via `FontVariation`/fallback del tema.
6. **UI elastica**: nessuna etichetta a larghezza fissa; i testi tedeschi e russi sono più lunghi dell'inglese (stima 20-35 %, da misurare). Layout con Container, wrap e testo scalabile; le pagine del Bestiario sono la parte più a rischio: prevedere altezza flessibile o scorrimento.
7. **Testi nelle immagini**: nessun testo cotto in texture o shader (i render generati con Higgsfield devono restare senza testo, già nel vincolo). Le pagine del Bestiario sono UI, non immagini con testo.
8. **Voce**: se il doppiaggio non c'è (decisione aperta in `docs/DECISIONI-APERTE.md`), tutti i testi sono sottotitoli: nessun lavoro di sincronizzazione.
9. **Formattazione**: numeri, date e plurali via tr_n e formattazione per lingua; niente concatenazione di frasi (ordine delle parole cambia da una lingua all'altra): usare segnaposto `{nome}`.
10. **Pseudo-localizzazione** (`ǍǍ Testo [xxxxx]`, +30 % lunghezza) in una build di test per trovare stringhe hardcoded e testi troncati. Godot ha l'opzione di pseudolocalizzazione nelle impostazioni (da verificare in 4.7).

## 5. Pipeline di lavoro
1. Narrativa/Bestiario scrivono nel `.dialogue` o nelle risorse dati con chiavi (§3).
2. Generazione POT (Godot / Dialogue Manager) → `locale/source.pot`.
3. Traduzione in `xx.po` (traduttori o servizio), con glossario e note di contesto per ogni voce (chi parla, dove appare).
4. Controllo: script che conta le chiavi mancanti per lingua e le stringhe oltre la lunghezza massima della UI; screenshot per lingua in `production/qa/evidence/`.
5. Test su GTX 1660 non cambia: il costo è memoria font (CJK pesante), da misurare.
Traduzione automatica: solo come bozza, mai senza revisione, e secondo la politica IA ancora aperta (decisione 8 di DECISIONI-APERTE).

## 6. Lingue per Steam
Dati verificati (ottobre 2026): EN 39,04 %, ZH-Hans 21,98 %, RU 10,14 %, ES 4,83 %. Il resto è ipotesi.

| Fase | Lingue | Motivo |
|---|---|---|
| Lancio demo / Next Fest | EN (sorgente), IT | Pagina Steam in inglese obbligatoria in pratica; IT è la lingua del team |
| Lancio 1.0 (proposta) | + ZH-Hans, RU, ES (latino e Spagna), DE, FR, PT-BR, JA, KO | ZH, RU, ES sono le più grandi tra quelle verificate; le altre sono le lingue consuete delle vendite indie, **da confermare con dati** prima di spendere |
| Dopo | PL, TR, ZH-Hant | solo se i dati lo giustificano |

Per i testi del Bestiario (molti, brevi, ricchi di nomi mitologici) la stima costo traduzione va fatta sul conteggio parole: oggi non esiste; chiedere a Bestiario un conteggio per creatura (≈104 creature). I nomi di creature mitologiche vanno tradotti con la forma locale consolidata dove esiste (es. nomi russi per creature slave), con il glossario.

## 7. Decisioni aperte (non le prendo io)
- Lingua sorgente: IT o EN (§2).
- Quante lingue al lancio e budget traduzione (decisione 2 e 8 di `docs/DECISIONI-APERTE.md`).
- Font CJK: licenza e peso.

Skill usate: `localize`, `godot-gdscript`, `dialogue-manager`, `verifica-fonti`, `game-ui-ux`.
