# Registro delle decisioni

Che cosa ha già deciso Valerio **sul gioco attuale**. Le decisioni della fase iniziale superata stanno in [DECISIONS-ARCHIVIO.md](DECISIONS-ARCHIVIO.md): non fanno testo e non serve leggerle.

**Come si legge.** Cerca per parola o per numero (`grep -n "acqua" docs/DECISIONS.md`), non leggere il file intero.
**Come si scrive.** Chi applica una decisione di Valerio aggiunge la riga nella stessa PR, sotto il suo gruppo. Una decisione non si cancella: se cambia idea si aggiunge una riga e la vecchia diventa *Sostituita*. Prima di prendere un numero controlla `main` e le PR aperte. Stato: *Approvata*, *Provvisoria*, *Sostituita*.

**Prossimo numero libero: D-100.**

## Progetto e processo

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-001 | 20/12/2026 | Engine: Godot 4.7.2, GDScript, Forward+. Restare sulla 4.7.x (LimboAI non funziona con la 4.8) | [ADR 0001](decisions/0001-engine.md), [SETUP_PC](SETUP_PC.md) | Approvata |
| D-003 | 20/12/2026 | La pubblicazione su Steam è rimandata: prima si crea il gioco. Le skill di release, lancio e live ops non si usano finché Valerio non lo chiede | ADR 0002, [ROADMAP](ROADMAP.md), `CLAUDE.md` | Approvata |
| D-004 | 20/12/2026 | Il gioco sarà in inglese. Nomi di persone e luoghi in inglese o inventati. Valerio parla con le sessioni in italiano e i documenti di design sono in italiano | [trama.md](../design/narrative/trama.md) (decisioni di Valerio), `CLAUDE.md` | Approvata |
| D-005 | 20/12/2026 | Claude fa il merge delle pull request da solo, senza chiedere | Istruzioni del progetto | Approvata |
| D-006 | 20/12/2026 | Regola Higgsfield: ogni prompt è dettagliatissimo e costruito sui documenti delle altre sessioni; ogni asset va nel registro con il prompt completo; i crediti si stimano prima di generare | `CLAUDE.md`, istruzioni del progetto | Approvata |
| D-007 | 20/12/2026 | Regola skill: prima di ogni compito si consulta `docs/SKILLS.md`, si caricano ed eseguono davvero le skill della disciplina, e il riepilogo le elenca | `CLAUDE.md`, [SKILLS.md](SKILLS.md) | Approvata |
| D-008 | 20/12/2026 | Regola coerenza: `design/` e `docs/` sono la fonte di verità condivisa; si leggono prima di lavorare, si aggiornano con PR, i conflitti con altre sessioni si segnalano invece di cambiarli | Istruzioni del progetto | Approvata |
| D-033 | 20/12/2026 | Il merge autonomo non vale per le PR che fissano scelte di canone senza una decisione di Valerio. Nota all'ADR 0002 sul crafting. Prima di lavorare ogni sessione controlla le PR aperte | Domande 5-8, COORDINATION.md §4 e §8 | Approvata |
| D-034 | 20/12/2026 | `.github/CODEOWNERS` assegna a `@Vale-P-95`; resta solo il modello di PR italiano; si cancellano i branch `claude/*` già uniti | Domande 6-8 | Approvata, applicata |
| D-093 | 29/12/2026 | Sessioni corte: una sessione fa un compito e si chiude. A lavoro finito, o oltre 150.000 token, aggiorna i documenti e salva una nota di ripresa; il lavoro dopo parte in una sessione nuova, che legge solo i documenti e le istruzioni del compito | Valerio, chat del progetto, 29/12/2026 | Approvata |
| D-098 | 30/12/2026 | Lavoro continuo anche quando Valerio non c'è: da sole le sessioni fanno ricerche, prove, confronti, revisioni, bug e piccoli miglioramenti grafici reversibili; il lavoro pesante che richiede il suo giudizio si programma prima. Aggiorna D-048 | Valerio, chat del progetto del 30/12/2026; [REGOLE](REGOLE.md) §1.6 | Approvata |
| D-099 | 30/12/2026 | La fase iniziale fantasy (scenari non realistici, vecchio Wren, regole di allora, trama, bestiario, meccaniche) è superata: si archivia senza cancellarla. La trama si svilupperà più avanti; personaggi e creature saranno nuovi e realistici; valgono le meccaniche nate con il progetto realistico. Sostituisce D-002 per direzione del gioco | Valerio, chat del progetto del 30/12/2026; [PROGETTO](PROGETTO.md) | Approvata |

## Stile, mondo e costruzione

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-054 | 21/12/2026 | Jolt Physics, Terrain3D ed Effekseer si usano solo se non vanno in conflitto con quello che c'è già. Applicata così: fisica Jolt integrata in Godot (non l'estensione), Terrain3D resta alla 1.1.0 già installata, Effekseer non installato per ora | messaggio di Valerio, [ADR 0004](decisions/0004-fisica-jolt-effetti.md) | Approvata |
| D-061 | 22/12/2026 | Fisicità di personaggi e creature coerenti tra loro, con altezza e peso nel bestiario. Come è applicata: [proporzioni.md](../design/art/proporzioni.md) | messaggio di Valerio | Approvata |
| D-068 | 25/12/2026 | L'acqua del gioco è verosimile e realistica e prosegue quella già in uso. Scartata l'acqua a strati dipinti alla Wind Waker. Precisa D-053, che resta valida | Valerio, chat del progetto: «voglio che sia verosimile e realistica, proseguendo ciò che stavamo già facendo»; [bibbia visiva](../design/art/stillmere-bibbia-visiva.md) §7 | Approvata |
| D-071 | 27/12/2026 | Wren è un uomo, giovane adulto di 20 anni. Sostituisce l'adolescente androgino dei testi precedenti; i testi neutri si aggiornano quando si torna sulla trama | Valerio, chat del progetto: «Uomo, giovane adulto, 20 anni»; [prompt](../assets/ai-generated/prompts/test-modelli-narrows-2-2026-12-27.md) | Approvata |
| D-072 | 27/12/2026 | Lo stile del protagonista è quello di Wren A del secondo test (`gpt_image_2_6`). Il porto di The Narrows si ripensa senza allegare la vecchia tavola: resta la descrizione dell'ambiente, gli edifici cambiano forma e funzione in chiave realistica | Valerio, chat del progetto: «Mi piace Wren nella versione A»; [porto ripensato](../assets/ai-generated/prompts/porto-narrows-ripensato-2026-12-27.md) | Approvata, edifici compresi ("Ok procedi", 18:00 UTC) |
| D-073 | 27/12/2026 | Il nuovo porto di The Narrows parte dalla versione H, con la luce della I. La resa è realistica, ma il luogo deve sempre leggersi come fantasy in ambientazione medievale | Valerio, chat del progetto: «ricorda che dovrà essere sempre un gioco fantasy in ambientazione medievale»; [versione medievale](../assets/ai-generated/prompts/porto-narrows-medievale-2026-12-27.md) | Approvata; secondo giro preso come base |
| D-074 | 27/12/2026 | Il gioco non deve essere cupo: di giorno luce viva, ombre aperte e colori pieni; il buio resta a notte e mareggiata, sempre leggibili. Per The Narrows valgono sei luci: alba, mezzogiorno, pomeriggio, tramonto, notte, mareggiata | Valerio, chat del progetto: «una luce un po' più viva e vivace per non rendere il gioco troppo cupo e scuro...le altre sono perfette»; [studio della luce](../assets/ai-generated/prompts/luce-narrows-2026-12-27.md) | Approvata |
| D-075 | 27/12/2026 | Edifici, percorsi e oggetti di scena sono funzionali oppure scenografici, mai disposti a caso, e non intralciano il percorso. Si controlla già nel modello grigio, prima di decorare | Valerio, chat del progetto: «oggetti edifici, percorsi e oggetti di scena devono essere funzionali oppure scenotgrafici ma non disposti a caso ed non devono essere di intralcio al percorso»; [tavole del porto](../assets/ai-generated/prompts/tavole-porto-narrows-2026-12-27.md) | Approvata; le misure libere (2 m e 1,2 m) sono una proposta |
| D-076 | 27/12/2026 | Wren ha un solo vestito e una sola spada: il vestito B (giacca ocra aperta su farsetto trapuntato verde salvia, bracciale a sinistra) e la spada a foglia, senza fessura | Valerio, chat del progetto: «per Wren va bene l'outfit B. Per la spada quella a foglia»; [bozze](../assets/ai-generated/prompts/wren-vestito-spada-2026-12-27.md) | Approvata |
| D-077 | 27/12/2026 | Telecamera in terza persona dietro la spalla, versione «Proposta»: 3,2 m camminando, fino a 4,4 m in corsa, massimo 3 m fra i muri, Wren al 40% della larghezza dello schermo | Valerio, chat del progetto: «La visuale "Proposta" va bene»; [filmati](https://claude.ai/artifact/UMM1y9DJW9cMjE4Y89w7Vn), [valori](../tools/blender/narrows_porto/telecamera.py) | Approvata, da confermare con i comandi in mano |
| D-078 | 27/12/2026 | Stile realistico senza contorno disegnato, né seppia né nero. Sostituisce il contorno seppia delle regole precedenti; dalle cose vecchie si toglie quando ci si rimette mano. Istruzioni del progetto allineate il 28/12/2026 | Valerio, chat del progetto, 27/12/2026 ore 23:41 UTC: «Per il primo punto ok» alla proposta di Claude | Approvata |
| D-079 | 28/12/2026 | Mappa definitiva: il porto di The Narrows più tre zone, **A Cantina del mare** (sotto la locanda, con montacarichi), **B Cava e pineta** (con scivolo alla rimessa), **C Secca del relitto** (dal promontorio, ritorno in zattera). 146 × 86 m, circa 5.000 m² calpestabili (oggi 81 × 84 m, 2.900 m²), tre giri chiusi. Per il momento non si fa più grande. Marea ferma, zattera e non barca da guidare, vecchia terra di The Narrows solo magazzino di pezzi, PR 884 non si unisce. Ordine: grigio delle tre zone, porto finito con i tre attacchi (gradini in fondo alla banchina, pozzo nel cortile, cancello accanto alla rimessa), poi A, B, C | Valerio, chat del progetto, 28/12/2026: ordine di grandezza alle 13:36 UTC, pianta e schede alle 13:44 UTC; [pianta e schede](https://claude.ai/artifact/XGMBQDUETf1Dp17XVbhGwb), [stato](stato/narrows.md) | Approvata sulla carta; grigio in corso, niente è ancora costruito |
| D-080 | 28/12/2026 | Wren è alto 1,80 m, senza contare i capelli (era 1,70), con le stesse proporzioni. Interni e porte si misurano su questa altezza; casa, rimessa, loggia e locanda diventano un po' più grandi | Valerio, chat del progetto; [stato](stato/wren.md) | Approvata |
| D-082 | 28/12/2026 | Superfici, piante, rocce, acqua e cielo si ricavano da foto, video e scansioni vere con licenza adatta, verso il fotorealismo dove possibile. Ogni riferimento si conserva con fonte, licenza e confronto con il nostro risultato | Valerio, chat del progetto; [stato](stato/narrows.md) | Approvata |
| D-087 | 29/12/2026 | La mappa di The Narrows cresce a passi, senza diventare enorme per questo primo scenario. Dopo la revisione del porto si aggiungono, una alla volta e con una misura sul PC in mezzo, **molo vecchio**, **saline**, **ciglio e mulino**. In questo scenario non si cammina sui tetti. Supera il limite di grandezza di D-079, che resta valida per il resto | Valerio, chat del progetto, 29/12/2026; [revisione](https://claude.ai/artifact/RUrSFEv6ThrDKew5XgJ5YD) | Approvata sulla carta; ogni zona vuole prima il sì al suo grigio |
| D-089 | 29/12/2026 | Torre del porto: calce consumata su pietra scura di scogliera, scala di pietra esterna a giro con corda come corrimano e un tratto rovinato, altezza 22,7 m dal mare. La vedetta tiene il tetto piano e si sale con gradini di pietra, non con una scala a pioli | Valerio, chat del progetto, 29/12/2026 | Approvata; vedetta da rifare in grigio |
| D-090 | 29/12/2026 | Danni agli edifici: spigoli rotti, crepe e pietre mancanti, pochi per zona e solo dove c'è un motivo. Riferimento: lo spigolo della rimessa verso il mare. Metodo nostro in Blender, nessun componente a pagamento | Valerio, chat del progetto, 29/12/2026 | Approvata |
| D-092 | 29/12/2026 | Ombre del sole meno morbide solo di giorno; al tramonto restano come sono | Valerio, chat del progetto, 29/12/2026 | Approvata |

## Animazioni

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-081 | 28/12/2026 | Animazioni di Wren: camminata, corsa, salto, capriola, colpo leggero e colpo pesante con lo stesso metodo, cioè movimento catturato con licenza adatta, rifinito a mano in Blender e curato in Godot. Si giudicano in Godot, con materiali e luce definitivi, senza peggioramenti visibili rispetto a Blender. I filmati sul PC si fanno solo con la versione definitiva di viso e corpo. Il video di riferimento a pagamento per il colpo pesante è sospeso | Valerio, chat del progetto; [stato](stato/wren.md) | Approvata |
| D-091 | 29/12/2026 | Animazioni nuove di Wren: riferimenti veri, controllo dello scheletro, pose chiave da approvare, poi l'animazione. Ordine: scavalco, appiglio e arrampicata insieme, scala a pioli. Wren fermo ha una posa viva e ogni tanto un gesto, che qualsiasi tasto interrompe; mai in combattimento. Il colpo pesante rifatto è la base e sostituisce la versione A scelta il 28/12 | Valerio, chat del progetto, 29/12/2026 | Approvata |
| D-094 | 29/12/2026 | Ogni animazione parte da video veri di riferimento dello stesso movimento, messi accanto alle pose. Completa D-081 e D-091 | Valerio, chat del progetto, 29/12/2026 | Approvata |

## Modelli, immagini e prestazioni

| ID | Data | Decisione | Fonte | Stato |
| --- | --- | --- | --- | --- |
| D-051 | 21/12/2026 | Metodo di fedeltà al riferimento per le basi 3D: tavola multivista Seedream, Hunyuan 3.1 Pro da più viste (22 crediti con 4 viste; Rodin HighPack 38 solo per i boss), concept proiettato sulla texture in Blender, Meshy Retexture 4K solo se i colori non tornano, barbe e pelo in geometria, resa colore neutra e confronto numerico dei colori | [strumenti-fedelta-3d.md](tools/strumenti-fedelta-3d.md), skill `fedelta-riferimento`, messaggio di Valerio "ok procedi" | Approvata |
| D-083 | 27/12/2026 | Basi 3D di volti e forme organiche: Meshy per la forma, Tripo per la pelle, nelle versioni più recenti e alla qualità massima, unite in Blender. Per il corpo di Wren vale solo Tripo, più fedele alla tavola. Per i volti prevale su D-051 e su Hunyuan di D-084 | Valerio, chat del progetto; [stato](stato/wren.md) | Approvata; provata su un solo volto e un solo corpo |
| D-084 | 22/12/2026 | Case, castelli, mobili e oggetti semplici si costruiscono in Blender, anche via script, senza crediti; base image-to-3D solo per creature, personaggi, volti e forme organiche uniche. Restano concept Higgsfield, texture 4K, nessun contorno disegnato (D-078) e confronto con il concept prima di unire | scelta di Valerio sulla scheda "Sì, Hunyuan solo per creature"; [3d-blender-senza-crediti.md](tools/3d-blender-senza-crediti.md) §4 | Approvata. **Era il secondo D-055**, rinumerata il 28/12/2026: nei file di Blender e nei documenti più vecchi D-055 riferito a edifici e basi 3D è questa. Per volti e forme organiche vale D-083, Meshy per la forma e Tripo per la pelle |
| D-085 | 28/12/2026 | Modelli Higgsfield: **GPT Image 2.6** per le tavole del porto e di Wren, **Muse Image 2.0** per le prove economiche; per altre creature e altre terre si concorda quando si riprendono. Crediti: prima alle tavole, video solo se li chiede Valerio. Ogni spesa si concorda come sempre. Sostituisce la regola del 21/12/2026 (Muse per ambienti e prop, Seedream per le creature) | Valerio, scheda di decisione del 28/12/2026: «Sì, entrambe» | Approvata. La riserva di crediti è tolta da D-095 |
| D-095 | 30/12/2026 | Crediti Higgsfield: nessuna riserva. Prima di generare un video si chiede a Valerio. Sostituisce la riserva di 60 crediti citata in D-085 | Valerio, commento al testo delle istruzioni del 30/12/2026 | Approvata (in `main` era D-087) |
| D-086 | 28/12/2026 | Traguardo di prestazioni del progetto: **60 fotogrammi al secondo stabili a 2560 × 1440** (16,7 ms anche nei punti peggiori) sulla GTX 1660 Super, con la grafica voluta. Supera la risoluzione di D-009 | [misure-prestazioni.md](tech/misure-prestazioni.md) | Approvata |
| D-088 | 29/12/2026 | Ogni prova di fluidità sul PC di Valerio si registra, indica gli elementi che pesano di più e si confronta con le prove precedenti, sempre in Full HD e in QHD. Nessuna nuova ottimizzazione finché non sono finite letture, ricerche e video; poi si propone un nuovo piano | Valerio, chat del progetto, 29/12/2026 | Approvata |
| D-096 | 29/12/2026 | FSR 2 al 67% di partenza, regolabile da un menu Prestazioni. Si tengono gli alleggerimenti più efficaci; le ombre non devono risultare seghettate né tremolanti | Valerio, chat del progetto, 29/12/2026 | Approvata. Ramo della PR 889 |
| D-097 | 30/12/2026 | Memoria video: nessun limite fisso per ora. Si misura e si confronta; il budget si fisserà a ottimizzazione fatta. Supera i limiti di 4, 4,5 e 5 GB | Valerio, commento alla revisione di REGOLE del 30/12/2026; [REGOLE](REGOLE.md) §3.12 | Approvata. Il limite di 4,5 GB citato altrove non vale più |

## Da confermare

Scelte della fase iniziale che potrebbero valere ancora. Finché Valerio non risponde non si applicano.

| Domanda | Riga in archivio |
| --- | --- |
| Il ciclo giorno e notte di 24 minuti resta, oltre alle sei luci? | D-056 |
| Lo stile dei menu "tavola illustrata" resta per il menu definitivo? | D-067 |

## Proposte aperte

Nessuna sul gioco attuale. Le domande di progettazione sono in [PROGETTO.md](PROGETTO.md) §5.

## Conflitti noti

| ID | Conflitto | Chi decide | Stato |
| --- | --- | --- | --- |
| C-17 | Numeri di decisione doppi fra `main` e le PR 887, 889 e 979 (D-087, D-096, D-097) | Coordinamento | Risolto il 30/12/2026: D-087…D-096 come nei rami del porto; la memoria video è D-097, il lavoro continuo D-098. Chi unisce le PR 887, 889 e 979 tiene queste righe |
