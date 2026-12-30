# Piano dei consumi: token di Claude e crediti Higgsfield

> **Aggiornamento 30/12/2026:** il tetto di 3 sessioni e le "ondate" di questo piano sono superati. Valgono le regole di [REGOLE.md](REGOLE.md) §1.14: nessun tetto, modello scelto per compito.

Scritto il 21/12/2026 alle 09:30 UTC (10:30 in Italia), su richiesta di Valerio (punto 3 del suo messaggio del mattino). **È una proposta:** le sessioni restano in pausa finché Valerio non la approva. Dopo l'approvazione va registrata in [DECISIONS.md](DECISIONS.md) e le regole operative entrano nel §9 di [COORDINATION.md](COORDINATION.md).

## 1. In breve

- **Token di Claude.** Dalle 15:00 UTC del 20/12 le sessioni del progetto hanno consumato circa **460 dollari di uso equivalente** (la stima che Claude Code registra per ogni sessione). Circa l'**88%** viene da sei sessioni che girano su **Opus 5.5 o Fable 5.2**, i modelli più cari. Le quattro sessioni su Sonnet 5.5 hanno speso il 12% e hanno unito 64 delle 169 PR attribuibili.
- **Cosa fa salire il conto**: modello caro su lavori di documentazione, contesti cresciuti fino a 300-360 mila token che vengono riletti a ogni passo, undici sessioni che girano insieme tutta la notte sullo **stesso limite di 5 ore**, giri programmati che fanno scadere la cache, avvisi mandati a dieci sessioni insieme, e lavoro rifatto dopo i cambi di canone (D-045 superata da D-046).
- **Crediti Higgsfield.** Dalle 18:13 UTC del 20/12 sono stati spesi **414,5 crediti** (saldo ora 213,5, dopo la ricarica da 500). Il **69%** (285 crediti) è andato in **15 basi 3D Hunyuan da 19 crediti l'una**. Sei di queste basi (114 crediti) aspettano ancora Blender, perché il PC era spento nella notte.
- **Trama sospesa** (Valerio, 21/12/2026): il focus è su world building, creature, ambientazioni e meccaniche.
- **Proposta**: lavorare a **ondate di massimo 3 sessioni**, in ordine di priorità (§5); Sonnet come modello normale, Opus solo dove serve; contesto sotto i 150 mila token; niente giri a vuoto; **nessuna nuova base 3D finché ce ne sono più di 2 in attesa di Blender**; avviso a Valerio quando i crediti stanno per finire, e lui ricarica (soglia di 60 tolta il 30/12/2026).

## 2. Token di Claude: chi consuma di più

I dati vengono dai metadati di ogni sessione (uso cumulato, modello, contesto attuale). Il costo è in dollari di uso equivalente: è una stima, ma conta in proporzione su quanto si consuma del limite. Le PR sono quelle unite, contate dal link al thread nel corpo della PR (28 PR non hanno il link e restano fuori).

| Sessione | Modello | Costo stimato | Token riletti dalla cache | PR unite | Costo per PR | Contesto attuale |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Bestiario | Opus 5.5 | 90,7 $ | 139,8 M | 20 | 4,5 $ | 214 k |
| Trama | Fable 5.2 | 86,6 $ | 97,1 M | 39 | 2,2 $ | 174 k |
| Prototipo Godot | Opus 5.5 | 70,7 $ | 201,5 M | 20 | 3,5 $ | 323 k |
| Meccaniche | Opus 5.5 | 45,9 $ | 105,2 M | 6 | 7,6 $ | 316 k |
| Wren (armi e vestiti) | Opus 5.5 | 45,1 $ | 127,3 M | 7 | 6,4 $ | 360 k |
| Coordinatore della notte (archiviato) | Opus 5.5 | 34,3 $ | 102,1 M | n.d. | n.d. | n.d. |
| Pipeline 3D | Opus 5.5 | 30,6 $ | 74,0 M | 13 | 2,4 $ | 351 k |
| Livelli | Sonnet 5.5 | 18,5 $ | 78,6 M | 8 | 2,3 $ | 318 k |
| Ispirazioni | Sonnet 5.5 | 14,4 $ | 49,0 M | 26 | 0,6 $ | 197 k |
| Art direction | Sonnet 5.5 | 12,3 $ | 48,2 M | 14 | 0,9 $ | 293 k |
| Coordinamento delle regole | Sonnet 5.5 | 8,3 $ | 33,1 M | 16 | 0,5 $ | 128 k |
| Coordinatore attuale | Opus 5.5 | 2,6 $ | 3,6 M | n.d. | n.d. | 144 k |
| **Totale** | | **circa 460 $** | | **169** | | |

La sessione "Verificare i software installati sul PC" non ha restituito i dati e non è nel totale. Le sessioni già chiuse il 20/12 (ricerca di skill e strumenti) sono brevi e non cambiano il quadro.

Media della notte: circa **25 dollari l'ora** per tutto il progetto, su 18 ore. Tutte le sessioni condividono la stessa finestra di 5 ore; quella in corso si azzera alle **14:00 UTC (15:00 in Italia)**.

### Perché

1. **Il modello.** Bestiario, meccaniche, Wren e prototipo girano su Opus, la trama su Fable. Per scrivere documenti, controllare la coerenza o aggiornare tabelle, Sonnet produce di più per ogni dollaro: le sessioni Sonnet costano tra 0,5 e 2,3 dollari per PR, quelle Opus o Fable tra 2,2 e 7,6.
2. **Il contesto lungo.** Ogni passo di una sessione rilegge tutto il contesto. Con la finestra da 1 milione di token, la compattazione automatica parte solo a 384 mila: sei sessioni sono tra 290 e 360 mila, quindi ogni comando costa la rilettura di circa 300 mila token. I token riletti dalla cache sono circa il 97% di tutti i token del progetto.
3. **Tutti insieme sullo stesso limite.** Il mandato della notte (D-048: "le sessioni non restano mai senza compiti") ha tenuto attive undici sessioni in parallelo. Il limite di 5 ore è uno solo per l'account, quindi si esaurisce prima della fine della finestra e tutte si fermano insieme.
4. **Cache che scade.** I giri programmati (ogni 120 minuti) e le attese lunghe fanno scadere la cache: la sessione riparte riscrivendo tutto il contesto. Il bestiario ha 6,5 milioni di token riscritti in cache e 3,2 milioni letti senza cache, il valore più alto del progetto.
5. **Avvisi a tutti.** Un avviso mandato a dieci sessioni (per esempio quello della PR 153) ne sveglia dieci, e ognuna rilegge il suo contesto da 200-300 mila token anche se il cambio non la riguarda.
6. **Lavoro rifatto.** I cambi di canone della notte (stati delle creature D-045, poi abbandonati con D-046; termini Passage e Warden) hanno richiesto giri di allineamento in quasi tutte le sessioni: molte delle 39 PR della trama sono correzioni di allineamento, non contenuti nuovi.

## 3. Crediti Higgsfield: dove sono andati

Dati dal registro delle transazioni del connettore e da [AI_ASSET_LOG.md](../assets/ai-generated/AI_ASSET_LOG.md).

| Voce | Quantità | Crediti | Quota |
| --- | ---: | ---: | ---: |
| Basi 3D Hunyuan 3D v3 (19 crediti l'una) | 15 | 285,0 | 69% |
| Immagini Seedream 5.5 (1 o 1,5 crediti) | 87 | 128,5 | 31% |
| Nano Banana 3 | 2 | 1,0 | 0% |
| **Totale dalle 18:13 UTC del 20/12** | | **414,5** | |

Per sessione, con i dati del coordinatore e del registro:

| Sessione | Crediti | Cosa |
| --- | ---: | --- |
| Pipeline 3D | circa 300 | Bonnacon, poi sei coppie di creature: due immagini di riferimento e una base 3D per creatura |
| Art direction | circa 52 | 20 immagini dell'esplorazione degli stili e 8 tavole chiave il 20/12; 10,5 crediti nella notte |
| Stati della pagina e creature d'inchiostro | circa 20 | Tavole dei tre gradi e delle idee di trama, poi superate da D-046 |
| Livelli | 1,5 | Una tavola |
| Base 3D di Wren (05:05 UTC) | 20,5 | Una immagine e una base 3D: il file c'è nella cartella del progetto, ma nessuna sessione l'ha ancora registrata. Da chiarire e aggiungere al registro |

### Perché

1. **Le basi 3D pesano più di tutto**: una creatura completa costa circa 22 crediti (due immagini da 1,5 e una base da 19), più i rifacimenti delle immagini.
2. **Basi generate prima di poterle lavorare**: le basi di leshy, curupira, squonk, basajaun, kelpie e anguana (114 crediti) sono pronte dalla notte, ma Blender non era raggiungibile. Se il canone o lo stile cambiassero prima del lavoro in Blender, quei crediti andrebbero persi.
3. **Concept superati**: le tavole degli stati della pagina e delle creature d'inchiostro (circa 20 crediti) sono state superate da D-046 nel giro di poche ore.
4. **Rifacimenti delle immagini di riferimento**: Tarantasio (3 versioni), Ḫumbaba, Orochi e leshy (2 versioni): circa 9 crediti. È una spesa normale, ma conviene fermarsi a 2 versioni.

Con 213,5 crediti si possono fare circa **9 creature complete** in più. Valerio ricarica quando il saldo sta per finire (regola 6 del §6), quindi il limite vero per le creature è il lavoro in Blender sul PC, non i crediti.

## 4. Skill usate e scaricate per questo piano

- **`stay-within-limits`** (scaricata da [BuilderIO/skills](https://github.com/BuilderIO/skills), licenza MIT, in `.claude/skills/stay-within-limits/`): lavorare a ondate di massimo 3 sessioni, controllare l'uso tra un'ondata e l'altra, fermarsi al 95% del limite di 5 ore o di quello settimanale e riprendere solo quando la finestra è libera. Nelle sessioni cloud il comando `ccusage` che la skill suggerisce non funziona, perché legge i log locali: si usa invece lo stato del limite di ogni sessione (`rate_limit_info`) e la pagina dell'uso di claude.ai (§6).
- **`estimate`** (CCGS): stime con intervallo ottimista, atteso e pessimista e un livello di fiducia, usate nel §5. Non esiste uno storico degli sprint (`production/sprints/`), quindi le stime non sono tarate sulla velocità del progetto e la fiducia è media.
- Già presenti e utili per chi esegue il piano: `scope-check` e `cut` (cosa togliere), `next-step` (il passo successivo), `sprint-plan` (quando si passa a sprint veri).

## 5. Piano a priorità

Le sessioni si accendono a **ondate di massimo 3**, nell'ordine qui sotto. Un'ondata parte solo quando la precedente ha finito e il controllo del §6 dà via libera. Le sessioni non elencate in un'ondata restano in pausa.

Le stime di costo sono in dollari di uso equivalente, sulla base del costo per PR della notte: ottimista, attesa, pessimista. Fiducia media.

### Ondata 0: sbloccare (subito dopo l'approvazione)

| # | Lavoro | Sessione | Modello | Token | Crediti |
| --- | --- | --- | --- | --- | ---: |
| 0.1 | Rimettere verdi i due test del bestiario su `main`, poi unire le PR aperte 211, 212 e 213 | Prototipo Godot | Sonnet | 2 / 4 / 8 $ | 0 |
La trama è **sospesa** per scelta di Valerio (messaggio del 21/12/2026, 09:14 UTC): la sessione trama resta ferma e la decisione 1 non blocca il piano. Il focus va su world building, creature, ambientazioni e meccaniche.

### Ondata 1: il PC e quello che si vede (finestra corrente o successiva)

| # | Lavoro | Sessione | Modello | Token | Crediti |
| --- | --- | --- | --- | --- | ---: |
| 1.1 | Blender sulle 6 basi già pagate (gruppi 4, 5 e 6), con primi piani di verifica su volto e occhi come chiesto da Valerio | Pipeline 3D (sul PC) | Opus | 15 / 25 / 40 $ | 0 |
| 1.2 | Wren: concept fantasy medievale per armi e look con Higgsfield, prompt dettagliati secondo la regola | Wren | Sonnet per i prompt, Opus solo per il 3D | 8 / 15 / 25 $ | 6 / 9 / 15 |
| 1.3 | Meccaniche: sistemi dello slice ancora aperti (creature delle terre, Bestiario come gioco) | Meccaniche | Sonnet | 8 / 15 / 25 $ | 0 |

### Ondata 2: integrare

| # | Lavoro | Sessione | Modello | Token | Crediti |
| --- | --- | --- | --- | --- | ---: |
| 2.1 | Le sei creature nuove nel prototipo e nel bestiario illustrato | Prototipo Godot e Bestiario | Opus per il codice, Sonnet per le schede | 15 / 25 / 45 $ | 0 |
| 2.2 | Wren: modelli 3D di armi e look dai concept approvati | Wren | Opus | 15 / 25 / 40 $ | 0 / 19 / 38 |
| 2.3 | Prossima coppia di creature, solo se le basi in attesa sono al massimo 2 (poi una coppia alla volta, al ritmo di Blender) | Pipeline 3D | Opus | 8 / 12 / 20 $ | 44 / 47 / 50 |

### Ondata 3: il resto, a turno

World building e ambientazioni (lore delle terre, bibbia visiva delle terre successive, blockout dei livelli), bestiario (testi), ispirazioni e audio, una o due sessioni alla volta, tutte su Sonnet. Il world building si appoggia a `docs/world-lore.md` senza toccare la trama sospesa: dove un punto dipende dalla Cancelleria (P-07), si annota e si va avanti.

**Grafica un po' più spinta sulla GTX 1660 Super.** Valerio approva di usare il margine emerso dal test, senza esagerare: un compito per art direction (che cosa alzare: ombre, vegetazione, luce volumetrica) e uno per il prototipo (applicarlo e rimisurare gli fps sul PC). Stima 8 / 15 / 25 $, 0 crediti; la misura si fa sul PC, quindi nella stessa ondata della pipeline 3D o subito dopo. Le sessioni di coordinamento si accendono per un controllo dopo un'ondata, non a orario fisso.

### Da tenere fermo finché Valerio non sceglie

- Tutta la sessione trama (sospesa da Valerio), comprese nuove macrotrame e tavole concept che dipendono dalla trama.

## 6. Regole per non esaurire il limite in anticipo

Proposte per il §9 di [COORDINATION.md](COORDINATION.md), da applicare dopo l'approvazione.

### Token

1. **Massimo 3 sessioni attive insieme**, scelte dal coordinatore secondo il §5 (skill `stay-within-limits`).
2. **Controllo tra un'ondata e l'altra.** Il coordinatore legge lo stato del limite delle sessioni (`rate_limit_info`: `allowed`, avviso, `rejected`) e il costo cumulato di ognuna. Valerio può vedere la percentuale esatta nella pagina dell'uso delle impostazioni di claude.ai. Se il limite è in avviso o vicino al 95%, nessuna nuova ondata fino all'azzeramento della finestra.
3. **Ritmo**: nelle prime 3 ore della finestra al massimo circa la metà del ritmo della notte (circa 12 dollari l'ora per tutto il progetto), per lasciare margine alle ultime 2 ore. Il valore si corregge dopo la prima finestra, annotando quando compare il primo avviso.
4. **Modello**: Sonnet 5.5 per documenti, coerenza, schede, livelli, prompt e revisioni. Opus 5.5 solo per codice Godot complesso e lavoro di Blender su volto e anatomia. Fable 5.2 solo per i testi finali della trama. Il cambio di modello lo fa il coordinatore o Valerio.
5. **Contesto sotto i 150 mila token.** Oltre, la sessione salva lo stato su GitHub e il compito successivo riparte in un thread nuovo, invece di continuare a 300 mila.
6. **Niente giri a vuoto.** Nessun controllo programmato ogni 120 minuti se non è cambiato nulla: le sessioni si svegliano con gli eventi delle PR o con un messaggio.
7. **Avvisi mirati.** Un cambio si comunica solo alle sessioni che possiedono i file toccati (§2 di COORDINATION), non a tutte.
8. **Lettura per sezioni** dei documenti grandi (`md-section.sh`, regola 6 di coordination-rules) e solo le skill obbligatorie della propria disciplina.
9. **Prima la decisione, poi l'allineamento.** Un cambio di canone non ancora deciso da Valerio resta una proposta e non si propaga nei documenti delle altre sessioni.

### Crediti Higgsfield

1. **Stima prima di generare** (strumenti `estimate_*`), come già scritto nel §9 di COORDINATION.
2. **Al massimo 2 basi 3D in attesa di Blender.** Con più basi in attesa, la pipeline lavora quelle prima di generarne altre.
3. **Le basi 3D si generano solo quando il PC è acceso** e la sessione Blender può lavorarle nella stessa finestra.
4. **Al massimo 2 versioni** di un'immagine di riferimento; alla terza si rivede il prompt con la sessione art direction.
5. **Niente concept su temi non decisi** (oggi: trama e Cancelleria, P-07).
6. **Avviso di ricarica**: i crediti non sono un vincolo (Valerio, 21/12/2026, 09:18 UTC: "quando si stanno per esaurire dimmelo che li ricarico"). Quando il saldo **sta per finire** (nessuna soglia fissa dal 30/12/2026), chi se ne accorge lo dice al coordinatore, che avvisa Valerio; nel frattempo si finiscono i lavori già pagati e non si avviano nuove basi 3D. Le regole 2-5 restano: servono a non sprecare crediti, non a risparmiarli.
7. **Ogni generazione nel registro**, compresa la base 3D di Wren delle 05:05 UTC che oggi manca.

## 7. PC spento nella notte

Il PC era offline per un riavvio programmato degli aggiornamenti di Windows (verifica di Valerio). Per evitare che ricapiti: in Windows Update, "Orario di attività" sulle ore notturne o una pausa degli aggiornamenti durante le notti di lavoro, e avvio automatico di Blender con il server MCP all'accesso. È la condizione della regola 3 sui crediti: senza PC acceso non si generano basi 3D.
