# Roadmap: prima il gioco, poi Steam

> **Il quadro completo e aggiornato del gioco è in [PROGETTO.md](PROGETTO.md).** Le fasi di questa roadmap descrivono il piano iniziale verso Steam; dove non coincidono, vale PROGETTO.md.

Studio: one-person indie studio (Valerio). Obiettivo: pubblicare su Steam almeno un videogioco originale.
Orizzonte: **9–12 mesi**. Le durate sono stime per uno sviluppatore solo, part-time o full-time ridotto, con forte uso di AI e tool.

> **Priorità attuale: creare il gioco.** La pubblicazione su Steam (fasi 6–8) è **in pausa** e si riprende quando il gioco è in Beta o quasi. Le fasi 0–5 non richiedono account Steam né spese.
>
> Quando si riprende la pubblicazione, conviene aprire presto la pagina "Coming Soon": le wishlist si accumulano nel tempo.

Dati verificati il 20/12/2026: vedi [Fonti](#fonti). Le regole Steam cambiano: ricontrollare la documentazione Steamworks prima di ogni scadenza.

---

## Stato al 2/1/2027

- **Siamo in un solo scenario:** il porto di The Narrows con le tre zone (Cantina del mare, Cava e pineta, Secca del relitto), Wren e le sue animazioni. Il gioco si prova dal ramo `claude/project-thread-so3ybj`, non ancora unito a `main`.
- **In lavorazione:** il mare, punto centrale e valore aggiunto del gioco (obiettivo, D-141, D-148); l'ampliamento con molo vecchio, saline, mulino e cittadina di levante (D-132, D-142); animazioni e presa della spada; materiali; fluidità (60 fps a 2560 × 1440, D-086).
- **Non ancora decisi:** mondo aperto o zone (D-100), titolo (D-101), trama, personaggi e creature.
- **Fasi sotto:** sono il piano iniziale. Bestiario, trama e vertical slice con creature della fase 1 e 2 sono archiviati.
- Dettagli: [PROGETTO.md](PROGETTO.md) e [stato per argomento](stato/README.md).

## Stato al 28/12/2026 (storico)

- **Si lavora solo su The Narrows, Wren e le sue animazioni.** Trama, creature e altre terre sono in pausa per scelta di Valerio (27/12).
- **Obiettivo fissato (D-079):** la mappa definitiva è il porto più Cantina del mare, Cava e pineta, Secca del relitto, approvata sulla carta. Ordine: grigio delle tre zone (in corso), porto a livello finale con i tre attacchi, poi le zone una alla volta.
- **Fasi del lavoro su The Narrows:** 0 stile e concept (siamo qui), 1 angolo campione, 2 volumi in grigio e modello di Wren, 3 produzione, 4 rifinitura. Pezzi delle fasi 1 e 2 sono già partiti.
- Dettagli: [Narrows](stato/narrows.md), [Wren](stato/wren.md).

## Stato al 21/12/2026 (storico)

- **Fase 0 (setup): completata.** Repo, Godot 4.7.2, addon, skill, PC ([SETUP_PC.md](SETUP_PC.md)), regole condivise tra sessioni ([COORDINATION.md](COORDINATION.md), [DECISIONS.md](DECISIONS.md)).
- **Fase 1 (concept): fatta.** Direzione in [ADR 0002](decisions/0002-direzione-gioco.md); bestiario di 104 creature; trama, meccaniche, art direction e livello di Stillmere scritti e in revisione continua.
- **Fase 2 (vertical slice): in corso.** Wren in 3D (variante H, 46 animazioni), prima pipeline Higgsfield + Blender per le creature (Bonnacon, Tarantasio, Ḫumbaba), sprint libero nel prototipo Godot, dialoghi del slice in Dialogue Manager 4.
- **Da rivedere (21/12/2026):** Valerio ha chiesto di ripensare da capo la trama, in particolare il ruolo della Cancelleria (anche eliminandola), tenendo l'idea di base: le creature sono sfuggite dal libro e vanno riportate indietro. Il lavoro è della sessione trama; fino alla decisione i documenti di design che dipendono dalla Cancelleria sono provvisori.
- **Fasi 6–8 (Steam): in pausa.**

Il registro delle attività notturne è in [ATTIVITA-NOTTE.md](ATTIVITA-NOTTE.md).

## Panoramica

| Fase | Nome | Durata stimata | Mese indicativo |
|---|---|---|---|
| 0 | Setup studio e tool | 1–2 settimane | M1 |
| 1 | Ideazione e scelta concept | 3–4 settimane | M1–M2 |
| 2 | Prototipo / vertical slice | 6–8 settimane | M2–M4 |
| 3 | Pre-produzione | 3–4 settimane | M4–M5 |
| 4 | Produzione (→ Alpha) | 3–4 mesi | M5–M8 |
| 5 | Beta e playtest | 6–8 settimane | M8–M10 |
| 6 | Steam: store page, demo, Next Fest | **in pausa**, dopo la fase 5 | da decidere |
| 7 | Lancio | 2–4 settimane | M10–M12 |
| 8 | Post-lancio | 1–3 mesi | M11+ |

Le fasi 6–8 (pubblicazione) sono **rimandate**: per ora si lavora solo sulle fasi 0–5. Le durate di 6–8 restano indicative.

---

## Fase 0 — Setup studio e tool
- **Obiettivo:** ambiente di lavoro pronto, nessun attrito tecnico per i mesi successivi.
- **Deliverable:**
  - Repo GitHub con struttura, issue template, project board (Kanban).
  - Engine scelto: Godot 4.7.2 (vedi [ADR 0001](decisions/0001-engine.md)).
  - Stack tool definito ([TOOLS.md](TOOLS.md)): si parte con tool **gratuiti**; un abbonamento AI si valuta solo quando serve davvero (vedi "Costi" in TOOLS.md).
  - Cartella progetto locale + backup (Git LFS per asset pesanti, backup offsite).
- **Criterio di uscita:** un progetto "hello world" dell'engine buildato ed eseguito, committato su GitHub.
- **Durata:** 1–2 settimane.

## Fase 1 — Ideazione e scelta concept
- **Obiettivo:** scegliere UN concept con buon rapporto appeal/fattibilità.
- **Deliverable:**
  - 3 pitch su [PITCH_TEMPLATE.md](PITCH_TEMPLATE.md), con griglia di valutazione compilata.
  - Ricerca di mercato: 5–10 giochi comparabili su Steam per tag, prezzo, numero recensioni, data uscita.
  - 3 prototipi grezzi da **max 1 settimana ciascuno** (solo core loop, grafica placeholder).
  - Decisione scritta (ADR `0002-concept.md`).
- **Criterio di uscita:** un concept scelto, il cui prototipo è "divertente in 30 secondi" per almeno 3 persone esterne.
- **Durata:** 3–4 settimane.

## Fase 2 — Prototipo / vertical slice
- **Obiettivo:** dimostrare che il gioco funziona e che lo stile visivo è realizzabile con la pipeline scelta.
- **Deliverable:**
  - Vertical slice: 5–15 minuti di gioco con qualità vicina a quella finale (arte, audio, UI, game feel).
  - Prima versione del look (base per l'art bible).
  - Screenshot e gif di gameplay (utili per playtest e, più avanti, per Steam).
  - Engine confermato (ADR 0001 chiuso).
- **Criterio di uscita:** playtest con 5+ persone; il core loop regge senza spiegazioni.
- **Durata:** 6–8 settimane.

## Fase 3 — Pre-produzione
- **Obiettivo:** pianificare tutto ciò che serve per produrre senza improvvisare.
- **Deliverable:**
  - GDD completo da [GDD_TEMPLATE.md](GDD_TEMPLATE.md).
  - Art bible: palette, proporzioni, risoluzione, regole di stile, esempi ok/non ok.
  - Pipeline asset AI documentata: prompt base, seed/reference, ritocco manuale (Aseprite/Krita/Blender), naming, registro della provenienza di ogni asset (necessario per il questionario AI di Steam e per le licenze).
  - Lista contenuti (livelli, nemici, oggetti, musiche) con stima ore; backlog in milestone.
  - Scope tagliato: lista "must / should / could / won't".
- **Criterio di uscita:** backlog stimato che sta nei mesi rimasti con almeno il 20% di margine.
- **Durata:** 3–4 settimane.

## Fase 4 — Produzione (milestone Alpha)
- **Obiettivo:** gioco completo dall'inizio alla fine, anche se non rifinito.
- **Deliverable:**
  - Tutte le feature implementate, tutti i contenuti presenti (anche placeholder di qualità).
  - Build settimanale giocabile; devlog facoltativo.
- **Criterio di uscita (Alpha):** giocabile dall'inizio alla fine senza crash bloccanti; nessuna feature nuova dopo questo punto.
- **Durata:** 3–4 mesi.

## Fase 5 — Beta e playtest
- **Obiettivo:** rifinire, bilanciare, eliminare i bug.
- **Deliverable:**
  - Content complete + bilanciamento.
  - Playtest esterni (amici, Discord, itch.io privato) con form di feedback.
  - Bug tracker a zero bug critici/alti.
  - Opzioni: rebinding controlli, supporto controller, impostazioni grafiche/audio, salvataggi robusti.
  - Localizzazione (almeno EN + IT; valutare altre lingue in base al target).
- **Criterio di uscita (Beta → Release Candidate):** 0 bug bloccanti, sessione completa testata su almeno 2 PC diversi, gioco pronto per essere pubblicato.
- **Durata:** 6–8 settimane.

## Fase 6 — Steam: Coming Soon, demo, Next Fest (IN PAUSA)

> Rimandata per scelta: si riprende quando il gioco è in Beta. Include anche l'integrazione Steamworks (achievement, cloud save).
- **Obiettivo:** massimizzare le wishlist prima del lancio.
- **Deliverable:**
  - **Pagina Coming Soon pubblica appena si riprende la pubblicazione**: capsule art, descrizione, tag corretti, trailer, 5+ screenshot di gameplay.
  - Demo gratuita su Steam (pagina demo separata).
  - Partecipazione a **una** Steam Next Fest (ogni gioco può partecipare a una sola edizione: sceglierla bene, idealmente 1–4 mesi prima del lancio).
  - Press kit, lista di creator/stampa da contattare, Discord del gioco.
- **Criterio di uscita:** pagina pubblica da più di 2 settimane, demo pubblicata, Next Fest fatta (o scelta consapevole di non farla).
- **Durata:** da definire quando si riprende (almeno 2–3 mesi prima del lancio).
- **Note Next Fest (verificato):** le edizioni sono a febbraio, giugno e ottobre. L'edizione di **febbraio 2027 risulta CANCELLATA**; quella di **giugno 2027** è 14–21 giugno, registrazione entro il 25 aprile 2027, build e store page in review entro il 10 maggio (Press Preview) o il 24 maggio. Requisiti: gioco non ancora uscito, store page pubblica, demo giocabile all'avvio, nessuna partecipazione precedente. ([fonte](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest), [giugno 2027](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/june_2027))

## Fase 7 — Lancio
- **Obiettivo:** uscita pulita, nella data scelta, con la massima visibilità.
- **Deliverable:**
  - Data scelta evitando grandi uscite e i saldi Steam maggiori; prezzo e sconto lancio definiti.
  - Build finale in review con largo anticipo (vedi checklist: Valve a novembre 2026 indicava fino a 12 giorni lavorativi).
  - Trailer di lancio, annuncio a wishlist (automatico da Steam), post social, email a creator/stampa.
  - Piano hotfix pronto per giorno 1–3.
- **Criterio di uscita:** gioco acquistabile; nessun bug bloccante aperto nelle prime 72 ore.
- **Durata:** 2–4 settimane (preparazione finale + settimana di lancio).

## Fase 8 — Post-lancio
- **Obiettivo:** stabilizzare, ascoltare la community, imparare per il prossimo gioco.
- **Deliverable:**
  - Patch correttive, risposte alle recensioni, 1–2 update di contenuto se sensato.
  - Partecipazione ai saldi stagionali.
  - Post-mortem scritto in `docs/` (numeri: wishlist, conversione, vendite, refund; cosa rifare/non rifare).
- **Criterio di uscita:** gioco stabile; post-mortem completato; decisione sul progetto successivo.
- **Durata:** 1–3 mesi.

---

## Steamworks checklist (per quando si riprende la pubblicazione)

| # | Voce | Stato | Note verificate |
|---|---|---|---|
| 1 | Creare account Steamworks e firmare NDA + Steam Distribution Agreement (firma elettronica) | ☐ | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| 2 | Pagare lo **Steam Direct fee**: **100 USD (o equivalente) per ogni gioco**, non rimborsabile, **recuperato** quando il prodotto supera **1.000 USD di Adjusted Gross Revenue** | ☐ | [App fee](https://partner.steamgames.com/doc/gettingstarted/appfee). L'IVA può essere addebitata dove applicabile. La fattura va all'utente Steam che paga, non a un'azienda |
| 3 | Dati identificativi legali: il nome deve coincidere con i documenti bancari e fiscali | ☐ | Decidere prima se pubblicare come persona fisica o come ditta/P.IVA (chiedere a un commercialista, *da verificare* il regime fiscale italiano più adatto) |
| 4 | Dati bancari: routing/SWIFT, IBAN/numero conto, indirizzo banca; intestatario uguale al nome dell'onboarding | ☐ | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| 5 | Questionario fiscale (tipo W-8BEN per chi non è USA, per applicare il trattato Italia–USA): la verifica può richiedere **2–7 giorni lavorativi** e non si può modificare finché non è completata | ☐ | [Onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) |
| 6 | Verifica identità | ☐ | Il processo esatto (documenti richiesti) è *da verificare* dentro Steamworks al momento dell'iscrizione |
| 7 | **Attesa di 30 giorni** tra il pagamento del fee e la data in cui si può pubblicare | ☐ | Pagare il fee molto prima del lancio (fase 0–2) |
| 8 | Store page in review: inviarla **almeno 7 giorni (lavorativi) prima** di quando la vuoi online. Review tipica 3–5 giorni lavorativi | ☐ | [Coming Soon](https://partner.steamgames.com/doc/store/coming_soon), [Releasing](https://partner.steamgames.com/doc/store/releasing) |
| 9 | Pagina **Coming Soon pubblica per almeno 2 settimane** prima del lancio | ☐ | [Coming Soon](https://partner.steamgames.com/doc/store/coming_soon) (minimo tecnico: nella pratica, aprirla mesi prima) |
| 10 | Build in review: si può inviare solo dopo aver inviato la store page. Obiettivo dichiarato da Valve 3–5 giorni, ma a **novembre 2026 fino a 12 giorni lavorativi** per via delle re-review | ☐ | [VGC, 4/11/2026](https://www.videogameschronicle.com/news/steam-says-its-running-behind-when-reviewing-pre-release-games-because-of-how-many-re-reviews-it-has-to-do/). Prevedere almeno 3–4 settimane di margine |
| 11 | Pre-checklist build (nuove regole riportate a nov. 2026): far girare il gioco tramite Steam per almeno 5 minuti, dichiarare i redistributable (DirectX, VC++, .NET), achievement pronti, Steam Cloud funzionante se presente, almeno 5 screenshot marcati come gameplay | ☐ | [VGC](https://www.videogameschronicle.com/news/steam-says-its-running-behind-when-reviewing-pre-release-games-because-of-how-many-re-reviews-it-has-to-do/) |
| 12 | **Questionario contenuti: divulgazione AI generativa.** Due categorie: **Pre-Generated** (contenuti creati con AI durante lo sviluppo e inclusi nel gioco: arte, suoni, testi, localizzazione…) e **Live-Generated** (generati a runtime: servono anche i *guardrail* contro contenuti illegali). Il focus è su ciò che il giocatore consuma; l'uso di AI come strumento di efficienza (es. assistente di codice) non è il focus della sezione. Valve valuta l'output AI come qualunque altro contenuto | ☐ | [Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), [PC Gamer](https://www.pcgamer.com/software/ai/steam-updates-ai-disclosure-form-to-specify-that-its-focused-on-ai-generated-content-that-is-consumed-by-players-not-efficiency-tools-used-behind-the-scenes/). Tenere un registro della provenienza degli asset per compilarlo con precisione |
| 13 | Integrazione SDK Steamworks (achievement, cloud, overlay) e test con App ID reale | ☐ | Plugin per engine: vedi [ADR 0001](decisions/0001-engine.md) |
| 14 | Demo: app separata, con propria review | ☐ | Per Next Fest: review build entro 3 settimane dall'evento (5 per Press Preview) |
| 15 | Prezzo, regioni, rating età/contenuti, lingue supportate | ☐ | |

---

## Fonti
- Steam Direct fee: https://partner.steamgames.com/doc/gettingstarted/appfee
- Onboarding (fiscale, bancario, 30 giorni, 2 settimane Coming Soon): https://partner.steamgames.com/doc/gettingstarted/onboarding
- Coming Soon (7 giorni lavorativi, 2 settimane): https://partner.steamgames.com/doc/store/coming_soon
- Releasing (review store page 3–5 giorni lavorativi): https://partner.steamgames.com/doc/store/releasing
- Review build fino a 12 giorni lavorativi (nov. 2026): https://www.videogameschronicle.com/news/steam-says-its-running-behind-when-reviewing-pre-release-games-because-of-how-many-re-reviews-it-has-to-do/
- Divulgazione AI: https://partner.steamgames.com/doc/gettingstarted/contentsurvey
- Next Fest: https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest
