# Riepilogo della notte per Valerio

Aggiornato dalla sessione di coordinamento a ogni giro notturno. Ultimo aggiornamento: **21/12/2026, 05:50 UTC** (giro 3). Il registro dei controlli è in [ATTIVITA-NOTTE.md](ATTIVITA-NOTTE.md). Dalla mezzanotte e mezza sono state unite circa 80 pull request (dalla 109 alla 193).

## Cosa è stato unito, per area

| Area | Cosa c'è di nuovo |
| --- | --- |
| **Trama** | Una forma sola per le creature e Cancelleria da ripensare (D-046). Tre macrotrame senza Cancelleria (A Il Divoratore, B Due libri, C La cucitura), con dettaglio, scalette capitolo per capitolo e sintesi per la scelta. Stillmere e prima versione giocabile nelle tre trame. Testi di pagina del Bestiario per Stillmere e Cedar Deep. Atto II allineato a D-046. Spunti da folklore e letteratura, fonti verificate, dieci secondarie proposte |
| **Bestiario** | Schede di dettaglio per tutte le terre, una forma per creatura (D-046), audit di coerenza, verifica delle fonti di 34 creature, prompt per le coppie 3D 1-12, indice visivo |
| **Meccaniche** | Armi modulari, consumabili e valuta; incontri dello slice e Bestiario come Resource; progressione di Wren; idee di accessibilità e UI |
| **Art direction** | Bibbia visiva di Stillmere; stile c su hodag, kappa, Tarantasio, Khodumodumo e Orochi; concept di Cedar Deep, Hollow Plains ed Eight Vales; ottimizzazione per la GTX 1660 Super |
| **Livelli** | Blockout giocabile di Stillmere e di Cedar Deep con trigger, acqua, luci, terreno e vegetazione; layout di Cedar Deep; onboarding dei primi 15 minuti |
| **Prototipo Godot** | Wren in 3D, attraversamento, moveset del bastone, fionda, difese, oggetti rapidi, mantello e numeri dei danni; schermata di personalizzazione e sei look; banco e interfaccia del Bestiario; incontri con creature comuni e boss non letali di Stillmere e Cedar Deep; hodag con modello 3D |
| **Audio** | Direzione audio, effetti e firme sonore (Wren, Stillmere, Cedar Deep) |
| **Mercato e pitch** | Note di mercato, pitch con bozza Steam e 15 momenti memorabili, piano del teaser da 60 secondi, piano di produzione dallo slice alla demo, piano di localizzazione |
| **Coerenza e regole** | Glossario unico; Passage e Warden ovunque, arena The Sink, personaggi allineato a Wren; chiarimenti su Reading, stati della pagina e Guardian; C-13 chiuso (As found di leshy, curupira e Ḫumbaba, curupira Hunt); registro notturno; revisione critica della notte |

## Cosa decidi tu

Le dodici decisioni sono in [DECISIONI-APERTE.md](DECISIONI-APERTE.md), in ordine di urgenza, ognuna con opzioni e consiglio. Le prime quattro bloccano più lavoro:

1. **Quale trama** (A, B o C). Consiglio: A con il finale di C.
2. **Quanto fare con Higgsfield.** Consiglio: B (circa 50 creature in 3D, circa 1.490 crediti; saldo ora 279,5).
3. **Voce, compositore e budget audio.**
4. **Titolo, Wren e termini.**

Altre che aspettano te: pronomi di Wren, makara a Stillmere e selkie al Floe, quando aprire la pagina Steam, politica sull'IA, cancellazione dei branch `claude/*` già uniti (P-05, le sessioni cloud non possono farla).

## Residui in attesa della trama (P-07)

Dipendono dal ruolo della Cancelleria. Li sistema la sessione trama subito dopo la scelta della macrotrama:

- Il **sigillo rosso** e le creature "corrette" compaiono ancora in `trama.md`, `bibbia-narrativa.md`, `scaletta.md`, `capitoli-prologo-atto1.md`, `vertical-slice.md`, `world-lore.md` e nella bibbia visiva di Stillmere.
- Circa venti documenti usano ancora la Cancelleria: missioni, capitoli, personaggi, regioni, scaletta, pagine del Bestiario, i livelli di Stillmere e Cedar Deep.
- Termini ancora da sostituire (Passo, Custode, The Hollow) nelle proposte di trama e in `nomi.md`; la moneta "chancery marks" e il termine Redactor.
- Dieci documenti sulla stessa scelta da fondere o archiviare dopo la decisione (`design/narrative/archivio/`).

## Altro da sapere

- Un solo conflitto aperto di rilievo tra sessioni: nessuno nelle meccaniche. I conflitti noti sono in [DECISIONS.md](DECISIONS.md).
- Nessun ID duplicato in DECISIONS.md e nessun file troncato all'ultimo controllo.
- Il prototipo ha ancora aperta la voce `translations_pot_files` di `project.godot` (4 file elencati su 7 di dialogo).
- Skill mancanti segnalate: in [SKILLS.md](SKILLS.md).
