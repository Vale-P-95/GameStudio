# Piano di produzione: dal vertical slice di Stillmere alla demo Steam

21 dicembre 2026 · **Proposta** della sessione Ispirazioni, su richiesta del coordinamento. Estende `docs/ROADMAP.md` (fasi 2-6) senza sostituirlo: lì sta il piano generale, qui il dettaglio da oggi alla demo e un'idea della produzione dopo. Le stime di lavoro sono **assunzioni da calibrare** sui primi tre mostri dello slice; i crediti vengono invece dal registro reale (`assets/ai-generated/AI_ASSET_LOG.md`).
Skill usate: `estimate` (metodo), `scope-check`, `pacing-and-the-player-journey`, `verifica-fonti` (numeri dal registro e dalle quote).
Pubblicazione su Steam: in pausa (D-003); il piano arriva alla demo perché richiesto, ma ogni passo Steam resta soggetto a una decisione di Valerio.

> **In pausa dal 27/12/2026.** Il primo scenario è The Narrows, non Stillmere, e si lavora solo su porto e Wren. Stato attuale in [ROADMAP.md](ROADMAP.md); questo piano resta come metodo di stima.

## 1. Dove siamo (dai documenti, 21/12/2026)

| Area | Stato | Fonte |
| --- | --- | --- |
| Fase 2, vertical slice | In corso: Wren 3D variante H con 46 animazioni, pipeline Higgsfield + Blender per le creature | `docs/ROADMAP.md` |
| Creature con modello 3D grezzo | Hodag, kappa, Tarantasio, Ḫumbaba, Khodumodumo, Orochi, più il Bonnacon (pipeline di prova) | `AI_ASSET_LOG.md` |
| Bestiario | 104 creature, schede complete | `design/bestiary/bestiario.md` |
| Stillmere | Level design, lore, missioni, bibbia visiva e arene scritti | `design/levels/stillmere/` |
| Trama | In sospeso: tre macrotrame A, B, C (P-07), ruolo della Cancelleria da ripensare | `docs/DECISIONS.md` |
| Audio, UI, marketing | Direzione audio e piano del teaser proposti; nessuna implementazione | `design/audio/`, `docs/marketing/` |
| Crediti Higgsfield | **279,5** (letti oggi) | strumento Higgsfield |
| Steam | Pausa. Prossima Next Fest: 14-21 giugno 2027, registrazione entro il 25 aprile 2027 (febbraio 2027 risulta cancellata) | `docs/ROADMAP.md` fase 6 |

## 2. Milestone

Le date sono relative al **giorno 0 = inizio della produzione dello slice come lavoro principale** e dipendono dal ritmo reale; la colonna "Se il giorno 0 è il 4 gennaio 2027" dà un'idea. Il piano è pensato per un solo sviluppatore con più sessioni AI in parallelo.

| N. | Milestone | Cosa contiene | Criterio di uscita | Durata (assunzione) | Se giorno 0 = 4/1/2027 |
| --- | --- | --- | --- | --- | --- |
| **M1** | **Vertical slice giocabile** | Stillmere ridotta: Archivio, villaggio, palude, bosco, lago; hodag, kappa, Tarantasio; missioni M-00 ridotta, M-01, M-02, M-04; Catalogue; banco con 3 pezzi; due Passage; 60-90 minuti | Le **quattro domande dello slice** (`vertical-slice.md`) ricevono sì da 5 giocatori esterni; 60 fps stabili a 2560 × 1440 sulla GTX 1660 Super (D-086) | 8-10 settimane | fine marzo 2027 |
| **M2** | **Stillmere completa** | Altre creature della terra (anguana, rusalka, cuero, kelpie), secondarie, Passage Marsh breath, economia, UI completa del libro, audio dello slice | Una terra giocabile dall'inizio alla fine da 3-4 ore, senza bug bloccanti | 6-8 settimane | fine maggio 2027 |
| **M3** | **Demo Steam** | M1 rifinito (non M2 intero): 30-45 minuti, trailer, screenshot, pagina "Coming Soon", questionario IA, build in review | Pagina pubblica da almeno 2 settimane; demo senza crash; wishlist tracciate | 4-6 settimane in parallelo a M2 | la Next Fest di giugno 2027 **non è raggiungibile** con questo ritmo se la pagina non apre entro aprile; la **Next Fest di ottobre 2027** sì |
| **M4** | **Cedar Deep** (seconda terra) | Verifica la ripetibilità: nuova terra con creatura grande e prove senza combattimento | Una terra in meno tempo della precedente (obiettivo -25%) | 8-10 settimane | agosto 2027 |
| **M5** | **Alpha** | Tutte le terre dell'atto II giocabili, Scrivenhold in versione base, storia chiusa | Giocabile da inizio a fine senza crash bloccanti (ROADMAP fase 4) | 6-9 mesi dopo M4 | primavera 2028 |
| **M6** | **Beta** | Bilanciamento, localizzazione EN e IT, accessibilità, playtest | 0 bug bloccanti, due PC diversi (ROADMAP fase 5) | 2-3 mesi | estate 2028 |

**Nota sull'ottimismo della ROADMAP:** la fase 4 della ROADMAP stima 3-4 mesi per tutta la produzione. Con le stime per terra qui sotto il lavoro sembra il doppio o il triplo; il confronto va fatto dopo M1, quando si conosce il tempo vero per una creatura e una terra.

## 3. Dipendenze tra le sessioni

| Sessione | Cosa produce per le altre | Cosa le serve | Blocca |
| --- | --- | --- | --- |
| **Coordinamento** | DECISIONS, ROADMAP, regole | Decisioni di Valerio | Tutte, se manca una decisione |
| **Trama** | Macrotrama scelta, capitoli, missioni, dialoghi | Scelta A/B/C (Valerio), ruolo della Cancelleria | Quest, boss finale, Scrivenhold, trailer di lancio |
| **Meccaniche** | GDD di sistema (combattimento, pagina, crafting, progressione) | Decisioni su P-01; proposta di progressione (PR 143) | Prototipo Godot, bilanciamento, UI |
| **Level design** | Layout e ritmo delle terre | Meccaniche e trama della terra | Prototipo, arte ambientale |
| **Bestiario** | Schede di creature complete | Mappa terre e trama | Concept e 3D delle creature |
| **Art direction** | Stile, tavole chiave, concept | Bestiario e level design | Pipeline 3D delle creature |
| **Creature (Higgsfield + Blender)** | Modelli rifiniti, rig, animazioni | Concept approvati, crediti | Prototipo (nemici), trailer |
| **Wren** | Modello, animazioni, personalizzazione | Concept H, meccaniche (azioni) | Prototipo, trailer |
| **Prototipo Godot** | Scene giocabili, catture | Tutto ciò che sopra | Playtest, trailer, demo |
| **Ispirazioni** | IDEAS, mercato, audio, pitch, glossario, piani | Documenti delle altre | Nessuna, ma alimenta tutte |
| **Audio (non esiste)** | Musiche, effetti, voce | Decisioni di Valerio su voce e compositore | UI sonora, trailer |

**Percorso critico verso M1:** scelta della trama (solo per lo slice: il finale dello slice dipende dalla scelta) → creature rifinite in Blender (hodag, kappa, Tarantasio) → prototipo con il giro di caccia completo → playtest. I mostri sono già a buon punto (modelli grezzi presenti): il collo di bottiglia sono rigging e animazioni in Blender e l'integrazione in Godot.

## 4. Stima del lavoro per terra (assunzioni)

Unità: giorni di lavoro effettivo di un solo sviluppatore **con** l'aiuto di sessioni AI (non giorni solari). Le cifre vanno ricalibrate dopo M1.

| Voce | Creatura minore | Warden (creatura grande) | Una terra intera |
| --- | --- | --- | --- |
| Concept e riferimento (Higgsfield) | 0,3 | 0,5 | 3 |
| Modello 3D rifinito (Blender: retopologia, texture, shader dello stile) | 1,0 | 2,5 | 9 |
| Rig e animazioni (movimenti, attacchi, segnali, morte/rientro) | 1,5 | 4,0 | 14 |
| IA e scontro (comportamento, vie) | 1,0 | 4,0 | 11 |
| Audio della creatura | 0,3 | 0,8 | 3 |
| **Totale creatura** | **circa 4** | **circa 12** | |
| Layout, ritmo e blockout della terra | | | 8 |
| Ambiente dipinto e set dressing | | | 10 |
| Missioni, dialoghi, registro dei fatti | | | 8 |
| UI, pagina del bestiario della terra | | | 3 |
| Test e correzioni | | | 6 |

Assumendo 1 Warden e circa 6 creature minori per terra: creature 12 + 6 x 4 = 36 giorni, più 38 di contorno = **circa 75 giorni di lavoro per terra**, cioè **15 settimane a un ritmo di 5 giorni**. Con sessioni AI che parallelizzano concept, 3D grezzo, dialoghi e documenti si può sperare in circa 8-10 settimane per terra, **dopo** che la prima terra ha fissato la pipeline.

| Terra | Creatura chiave | Creature di ruolo (da `regioni-e-creature.md`) | Lavoro stimato (settimane, con AI in parallelo) | Nota |
| --- | --- | --- | --- | --- |
| Stillmere | Tarantasio | circa 7 | 10-12 (include lo slice) | Pipeline da fissare |
| Cedar Deep | Ḫumbaba | circa 7 | 8-10 | Prova e patto: poco combattimento, più dialoghi e livelli |
| Hollow Plains | Khodumodumo | circa 8 | 8-10 | Orizzonte enorme: attenzione al costo di caricamento |
| Eight Vales | Orochi | circa 5-8 | 9-11 | Otto teste: rig più costoso |
| The Narrows | Bakunawa | circa 5-8 | 9-11 | Prova collettiva: tecnica nuova |
| The Floe | Akhlut | 4-6 | 5-7 | Facoltativa, breve |
| Scrivenhold | da definire con la trama | 6-10 | 10-12 | Dipende dalla scelta di trama |

## 5. Budget crediti Higgsfield per le creature

**Costi reali dal registro (`AI_ASSET_LOG.md`):** riferimento immagine con `seedream_5_5` circa **1,5 crediti** a immagine; modello 3D con `hunyuan3d_v3_image_to_3d` (200.000 facce, PBR) **19 crediti**. Quindi una creatura costa **circa 22-25 crediti** con 1-2 immagini e un solo 3D; con ripetizioni (una creatura su tre rifatta) **circa 25-30 crediti**, in linea con la stima del coordinamento (20-30). Per un Warden con più viste conviene mettere **30-35 crediti** (quattro viste e un secondo 3D). Le animazioni non costano crediti: si fanno in Blender.

| Scenario | Creature | Calcolo | Crediti | Con 20% di margine |
| --- | --- | --- | --- | --- |
| **A. Demo** (Stillmere intera e la prima parte di Cedar Deep) | circa 14, di cui 3 già con 3D grezzo, quindi 11 | 11 x 27 | circa 300 | circa 360 |
| **B. Solo creature di ruolo in 3D** (circa 50) e le altre 54 come pagine illustrate | 50 - 7 già fatte = 43 in 3D, 54 immagini | 43 x 27 + 54 x 1,5 | circa 1.240 | circa 1.490 |
| **C. Tutte le 104 in 3D** | 104 - 7 = 97 | 97 x 27 | circa 2.620 | circa 3.140 |

- **Saldo attuale 279,5**: copre circa 10 creature, cioè **meno della demo (scenario A)**.
- Il numero di creature "di ruolo" del scenario B è una **stima** da `regioni-e-creature.md` (circa 7 per terra x 7 terre = 49-50); va confermato dal Bestiario. Le altre 54 creature restano sul libro come pagine e come presenze di ambiente.
- Il modello 3D non è l'unico costo: il teaser (docs/marketing) costa circa 210 crediti a 720p con tre clip; da sommare nello scenario A.
- **Decisione che serve a Valerio**: scenario di scope (A, B o C) e budget (piano o acquisto di crediti). Il prezzo dei piani non l'ho letto: va controllato nell'app.
- Controllo dei costi: stimare sempre prima di generare (D-027), generare a gruppi di due creature (D-048), registrare il job nel registro.

## 6. Rischi principali

| N. | Rischio | Probabilità | Impatto | Misura |
| --- | --- | --- | --- | --- |
| 1 | **Crediti insufficienti** per le creature (saldo 279,5 contro 300-2.600 necessari) | Alta | Alto | Decidere lo scenario; produrre prima le creature dello slice e della demo; usare immagini illustrate per le creature minori |
| 2 | **Trama in sospeso** (P-07, A/B/C): blocca quest, Scrivenhold, finale e trailer di lancio | Alta | Alto | Far scegliere Valerio al mattino; nel frattempo produrre solo ciò che non dipende dalla trama (creature, livelli, meccaniche) |
| 3 | **Ritmo di un solo sviluppatore**: animazioni e rigging in Blender sono il collo di bottiglia | Alta | Alto | Ridurre il numero di animazioni per creatura (rig condiviso per famiglie di corpo), usare 4-6 azioni per le minori |
| 4 | **Scope del bestiario**: 104 creature, sette terre, armi modulari, pagine con più vie | Alta | Alto | Tagli in `design/narrative/vertical-slice.md` e `scope-check` a fine M1; scenario B |
| 5 | **Prestazioni** su GTX 1660 Super a 1080p con Forward+ senza SDFGI e volumetrica (D-009, D-026) | Media | Alto | Misurare in M1; tenere i budget di poligoni di `art-direction.md` |
| 6 | **Coerenza di stile** tra creature da pipeline AI e Blender | Media | Medio | Shader dello stile unico; revisione di art direction ogni due creature |
| 7 | **Licenze e dichiarazione IA** su Steam | Media | Medio | Registro completo; controllare le regole al momento della pagina |
| 8 | **Somiglianza** con titoli simili (Demi and the Fractured Dream, Okami) | Bassa | Medio | Segnalare in `docs/market-notes.md`; ascoltare i trailer |
| 9 | **Pagina Steam troppo tardi** per le wishlist | Media | Medio | Decidere quando aprire "Coming Soon" (ROADMAP) |
| 10 | **Sessioni che divergono sul canone** | Media | Medio | Regole di COORDINATION.md, controllo notturno |

## 7. Decisioni che servono a Valerio, in ordine di urgenza

1. **Scenario di scope e budget crediti** (A, B o C, e come aumentare i crediti). Senza, le creature oltre lo slice non partono.
2. **Scelta della macrotrama** (A, B o C, e il ruolo della Cancelleria, P-07). Blocca quest, finale, Scrivenhold e il trailer.
3. **Voce umana o sintetica, compositore o IA, budget per generare audio** (`design/audio/direzione-audio.md`). Blocca musiche e doppiaggio.
4. **Quando aprire la pagina Steam "Coming Soon"** (e quindi se puntare alla Next Fest di ottobre 2027 o rimandare). Condiziona M3 e il lavoro di marketing.
5. **Nome definitivo di Wren, dei termini e del titolo** (`docs/glossario.md`): serve prima di usare il titolo in pagina e teaser.
6. **Genere e pronomi di Wren** (o scelta del giocatore): da fissare per i dialoghi e i testi.
7. **Politica di dichiarazione IA** per Steam e per il marketing.
8. **Cancellazione dei branch `claude/*` già uniti** (P-05, approvata ma bloccata): va fatta da GitHub.

## 8. Prossimi passi proposti (settimana per settimana)

| Settimana | Cosa |
| --- | --- |
| 1-2 | Rifinire hodag, kappa, Tarantasio in Blender; scena di prova con Wren e la caccia dell'hodag |
| 3-4 | Catalogue (UI e gesto), banco con 3 pezzi, Passage Bellow |
| 5-6 | Incontro con Tarantasio, kappa con inchino, missioni M-01 e M-02, audio in prova |
| 7-8 | Rifinitura, 60 fps, playtest con 5 persone, domanda sulle quattro domande dello slice |
| 9-10 | Correzioni, catture per teaser e screenshot, decisione su M2 e sullo scope |

**Viste da recuperare per i 60 fps in QHD** (misure sul PC di riferimento di Valerio): Hollow Plains `vicino_corso`, circa 19,8 ms (PR 628: +1,1 ms accettati, prima la copriva una lastra senza texture).

## 9. Limiti

Le stime di lavoro sono assunzioni (nessuna misura reale oltre i tre mostri già creati in forma grezza); i numeri dei crediti vengono dal registro e dalle quote, ma i prezzi possono cambiare; il numero di creature di ruolo per terra viene da una lettura di `regioni-e-creature.md` e non da un conteggio completo; le date dipendono dal giorno 0 reale e dalle decisioni 1-3.
