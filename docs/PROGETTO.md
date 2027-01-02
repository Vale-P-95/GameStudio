# Documento di progetto

Aggiornato al 2/1/2027. Questo è il documento completo: dice che gioco stiamo facendo, a che punto è e come ci siamo arrivati. La [Parte 1](#parte-1-il-gioco-attuale) è il gioco attuale e fa testo. La [Parte 2](#parte-2-fase-iniziale-superata-20-27122026) è la fase iniziale, **superata**: si conserva, non si usa come regola.

**Quale documento vince**, se due dicono cose diverse: la decisione più recente di Valerio ([DECISIONS.md](DECISIONS.md)), poi [REGOLE.md](REGOLE.md), poi questo documento, poi i documenti di dettaglio. Si aggiorna quando cambiano visione, perimetro, fase o una scelta di fondo. Il lavoro di ogni giorno sta nelle [pagine di stato](stato/README.md).

---

# Parte 1. Il gioco attuale

## 1. Visione

**Un RPG d'azione originale in terza persona, di realismo fantasy, in ambientazione medievale.** Il mondo deve sembrare vero e abitato: il fantasy viene da una natura grandiosa e dall'ingegno degli abitanti, non da effetti magici sparsi. Di giorno la luce è viva; il buio resta alla notte e alla mareggiata, sempre leggibili.

- **Piattaforma:** PC. Pubblicazione prevista su Steam a gioco completato; la preparazione parte solo su richiesta di Valerio.
- **Lingua:** gioco in inglese; documenti di progetto in italiano.
- **Riferimenti**, da cui prendere ispirazione senza copiare: Dishonored 2, Hogwarts Legacy, The Witcher 3, Clair Obscur, A Plague Tale: Requiem, Ghost of Yōtei, GreedFall: The Dying World, Uncharted, Tomb Raider, Assassin's Creed Shadows.
- **Resa:** realistica, senza contorno disegnato. Superfici, piante, rocce, acqua e cielo ricavati da foto, video e scansioni vere con licenza adatta.

### Qualità attesa

| Pilastro | Che cosa significa | Si controlla con |
| --- | --- | --- |
| Materico | legno, pietra, pelle, metallo e acqua si riconoscono e reagiscono alla luce | confronto con la foto o la tavola di riferimento |
| Vissuto | ogni cosa mostra uso, età, meteo e la mano di chi la abita | primo piano in gioco |
| Coerente | proporzioni, luce e stile di un unico mondo | misure su Wren (1,80 m) |
| Atmosferico | cielo, tempo, luce e suono danno identità al luogo | le sei luci |
| Leggibile | in azione si capiscono subito appigli, percorsi, minacce | prova con i comandi in mano |
| Fisico | personaggio e armi hanno peso, contatto, inerzia | video a velocità normale e rallentata |
| Reattivo | i comandi rispondono subito e il mondo risponde | prova con i comandi in mano |

Ogni versione deve migliorare la precedente senza peggiorare il resto. Il metodo di prova (riferimento, prima, dopo, stessa inquadratura e luce) è in [REGOLE.md](REGOLE.md); il giudizio finale è di Valerio.

## 2. Perimetro di adesso

**Un solo scenario, il porto di The Narrows, con Wren e le sue animazioni, portato a livello professionale.**

| Dentro | Fuori, per ora |
| --- | --- |
| Porto e le sue tre zone | Altre terre |
| Wren, un vestito, una spada | Altri vestiti e armi, arco, fionda, parata, abilità, scivolata |
| Movimento, arrampicata, spada, presa di oggetti, gru | Creature e personaggi non giocanti |
| Luce, acqua, meteo, suoni, menu provvisorio (da rifare, D-102), mappa | Trama, dialoghi, economia, progressione |

Trama, creature e personaggi arriveranno dopo, **nuovi e realistici**: nulla si eredita dalla fase iniziale.

## 3. The Narrows

**Il luogo.** Un porto di pietra in un'insenatura con la bassa marea, case su ripiani nella roccia, tetti in ardesia, rosa sbiadito e verde mare, torre con il fuoco e vedetta, gru a ruota, arco di mare.

**Mappa** (D-079): 146 × 86 m, circa 5.000 m² percorribili, tre giri chiusi. Marea ferma; si attraversa in zattera, senza barche da guidare.

| Zona | Accesso | Note |
| --- | --- | --- |
| Porto | partenza | locanda, casa dei pescatori, rimessa, loggia, torre, vedetta, orti, corderia |
| A, Cantina del mare | sotto la locanda | con montacarichi |
| B, Cava e pineta | scivolo alla rimessa | |
| C, Secca del relitto | dal promontorio, ritorno in zattera | nave di circa 29 m |

**Ampliamento**, a passi e senza diventare enorme: molo vecchio, saline, ciglio e mulino. Progetto e tavole sono approvati (D-132, [zone mancanti](../design/levels/narrows/zone-mancanti.md)) e i volumi grigi si percorrono in una scena a parte (`narrows_wider.tscn`). I modelli vengono dopo, ognuno con una misura di fluidità.

**La nave della secca** è una nave dei pirati nera (D-118); fra spiaggia e secca si passa su una zattera di sei botti tirata su una fune (D-125); il montacarichi è rinforzato con ferro e catene (D-116). Ciò che si modella deve poter funzionare anche nella realtà, nei limiti del possibile (D-126).

**Sei luci:** alba, mezzogiorno, pomeriggio, tramonto, notte, mareggiata. Il ciclo giorno e notte serve in sviluppo, per controllare la resa con esposizioni diverse; se resterà nel gioco si deciderà più avanti (D-103).

**Regole di costruzione**

- Ogni edificio, oggetto e percorso è funzionale oppure scenografico con un senso; nulla è messo a caso e nulla intralcia il passo (D-075).
- Passaggi liberi di 2 m (principali) e 1,2 m (secondari): valori proposti, da confermare con i comandi in mano.
- Gli interni seguono la grandezza che si vede da fuori; ogni ambiente è diverso dagli altri.
- Sui tetti non si cammina.
- Un appiglio si riconosce dalla pietra che sporge e dalla calce sul bordo (D-105, D-107), che si può spegnere nelle opzioni. Nel gioco è ancora da provare.
- Danni (spigoli rotti, crepe, pietre mancanti): pochi per zona e solo dove c'è un motivo.

## 4. Wren

Si usa solo il Wren nuovo, in gioco, prove, tavole e animazioni; quello precedente è archiviato (D-104).

| Aspetto | Scelta |
| --- | --- |
| Chi è | uomo di 20 anni, 1,80 m senza i capelli (D-071, D-080) |
| Vestito | in rifacimento su un corpo nuovo, modellato senza vestiti (D-113): camicia di lino attillata con le maniche arrotolate, farsetto verde salvia, calzoni, cintura, stivali e bracciale a sinistra (D-123, D-127, D-129, D-131), senza giacca (D-138). Non è ancora nel gioco |
| Arma | spada a foglia, 100,6 cm |
| Telecamera | terza persona dietro la spalla: 3,2 m al passo, fino a 4,4 m in corsa, massimo 3 m fra i muri (D-077, da confermare) |
| Movimento | mani libere di norma, l'arma si impugna quando lo decide il giocatore; corsa 6 m/s |

**Animazioni.** Ogni animazione parte da video veri dello stesso movimento, poi controllo dello scheletro, pose chiave da approvare, movimento rifinito in Blender e giudizio in Godot con materiali e luce definitivi (D-081, D-094).

| Stato | Mosse |
| --- | --- |
| Approvate | camminata, corsa, salto, salto lungo, capriola, colpo pesante (come base), discesa dall'alto, Wren fermo; colpo leggero tenuto per ora. Capriola e salto lungo hanno poi mostrato difetti in gioco |
| Nel gioco dall'1/1 | passo furtivo di tre quarti (Ctrl sinistro; D-117, D-119), ricavato da un video generato come prova (D-108); manca il gamepad |
| Montate, da rivedere | capriola (sembra una caduta), salto lungo (fermo in aria), appiglio (più faticoso), spada nel terreno da accovacciati |
| Da fare | salti nuovi con atterraggi secondo l'altezza, corsa laterale, partenze, frenate e cambi di direzione, guardia e parata, scala a pioli, ferita, morte, mosse laterali in appiglio |

## 5. Meccaniche di oggi

Valgono quelle costruite da quando è iniziato il gioco realistico.

- **Muoversi:** passo furtivo, camminata, corsa, salto, salto lungo, capriola, scavalco, appiglio, arrampicata, discesa.
- **Spada:** estrazione, colpo leggero, colpo pesante. Non ci sono ancora nemici.
- **Interagire:** presa di oggetti, gru a manovella azionata da fuori, montacarichi, corno della vedetta, piante da raccogliere.
- **Orientarsi:** mappa (tasto M), mappa piccola e barra della salute che si possono nascondere.

### Ancora da progettare

Sono i vuoti che separano un luogo ben fatto da un gioco. Nessuno si decide senza Valerio.

| Area | Domanda aperta |
| --- | --- |
| Ciclo di gioco | Che cosa fa il giocatore nei primi dieci minuti e perché torna? |
| Combattimento | Chi sono gli avversari, come si difende Wren, che cosa succede se perde? |
| Crescita | Esiste una progressione, e di che tipo? |
| Raccolta | A che cosa servono le piante e gli oggetti presi? |
| Mondo | Mondo aperto o zone collegate? Si decide più avanti: ora solo The Narrows, per fissare stile e meccaniche (D-100) |
| Racconto | Trama e personaggi. Il titolo provvisorio va cambiato (D-101) |
| Salvataggio | Come e quando si salva? |

## 6. Tecnica

| Voce | Scelta |
| --- | --- |
| Motore | Godot 4.7.2, Forward+, GDScript (D-001) |
| Modellazione | Blender; volti e forme organiche da basi generate, edifici e oggetti semplici costruiti a mano (D-083, D-084) |
| Traguardo | 60 fps stabili a 2560 × 1440 su GTX 1660 Super, anche nei punti peggiori (D-086) |
| Ricostruzione | FSR 2 al 67% di partenza, regolabile |
| Memoria video | il budget definitivo si fissa a ottimizzazione fatta; intanto un controllo automatico ferma le PR se immagini e modelli del porto superano 3300 MB ([memoria](tech/memoria-texture.md)) |

Le ottimizzazioni non devono togliere dettaglio né resa. Tecniche usate e scartate: [TECNICHE.md](TECNICHE.md). Misure: [tech/misure-prestazioni.md](tech/misure-prestazioni.md).

## 7. Produzione

**Fasi:** 0 stile e concept, 1 angolo campione, 2 volumi in grigio e modello di Wren, 3 produzione, 4 rifinitura. A ogni cambio di fase serve il sì di Valerio. Il lavoro è formalmente in fase 0, con parti delle fasi 1, 2 e 3 già avviate: la chiusura formale della fase 0 è l'approvazione del piano, ancora da dare.

**Metodo per ogni elemento:** idea e accordo → modello grigio → video o scatti → tavola approvata → modello sulle stesse misure → prova in gioco → confronto con il riferimento.

**A che punto è** (2/1/2027). Il porto si gioca nel ramo `claude/project-thread-so3ybj`, con Wren, la spada, il passo furtivo, la presa, la gru, la mappa, la cantina, la cava, la spiaggia e la secca con la nave. **Non è ancora in `main`**, che contiene il gioco della fase iniziale. Gli elementi che erano in grigio (relitto e secca, pontile, esterni di locanda e veleria, zattera) sono modellati; restano in grigio le tre zone nuove, in una scena a parte. I lavori in corso e le misure stanno nelle pagine di stato dei [Narrows](stato/narrows.md), di [Wren](stato/wren.md) e di [grafica e prestazioni](stato/grafica-prestazioni.md).

### Rischi

| Rischio | Effetto | Contromisura |
| --- | --- | --- |
| Il gioco attuale vive fuori da `main`, con centinaia di commit di distanza | unione sempre più difficile; chi parte da `main` lavora sul gioco sbagliato | decidere quando e come unire, a passi |
| Le prove delle mosse in pausa girano ancora sul corpo vecchio di Wren | il verde non dice che quelle mosse ci siano nel gioco | riportare ogni prova sul Wren nuovo quando la mossa torna ([elenco](stato/wren.md)) |
| Fluidità sotto il traguardo in QHD, soprattutto al tramonto e sul promontorio | il traguardo D-086 non è raggiunto | piante basse, occlusione ambientale, ombre; ogni alleggerimento si misura sul PC |
| Memoria video stretta sulla scheda di riferimento (6 GB) | il crollo in QHD dell'1/1 è stato causato dalla memoria piena e può tornare con l'ampliamento | tetto automatico, misura a ogni zona aggiunta |
| Vuoti di progettazione (§5) | un bel luogo senza gioco | scegliere il ciclo di gioco prima di ampliare la mappa |

## 8. Il percorso del gioco attuale

| Data | Passo |
| --- | --- |
| 27/12 | Svolta: si riparte da The Narrows in stile realistico. Riferimenti, Wren uomo di 20 anni, vestito e spada, nuovo porto medievale, sei luci, telecamera, niente contorno. Creature e trama messe da parte |
| 28/12 | Mappa definitiva a tre zone approvata sulla carta, Wren a 1,80 m, volto e corpo definitivi, superfici da foto vere, traguardo 60 fps in QHD |
| 29/12 | Ampliamento a passi, torre e vedetta, animazioni da video veri, prime mosse del nuovo Wren, porto giocabile |
| 30/12 | Cantina, cava, casotto, montacarichi, presa e gru, menu del porto, alleggerimento; fase iniziale dichiarata superata; regole e documenti riordinati |
| 1/1 | Nave nera, secca e zattera, pontile, locanda da fuori, montacarichi; corpo nuovo di Wren e i suoi capi; passo furtivo; crollo degli fps in QHD, con la memoria video piena come causa |
| 2/1 | Circa 1 GB di memoria liberato, muri che nascondono, promontorio, pineta e ombre al tramonto alleggeriti; fiori della scogliera; tavole e volumi grigi di molo, saline e mulino |

---

# Parte 2. Fase iniziale superata (20-27/12/2026)

> **Superata.** Scenari fantasy non realistici, vecchio Wren, regole di allora, trama, bestiario e meccaniche di questa fase non si usano più come regola. Si conservano nel repository e nella sua storia: nulla è cancellato.

## Che cosa era

Un action RPG open world in 3D, prima stilizzato ("libro illustrato vivo") poi dipinto, intitolato provvisoriamente *The Last Word of the Bestiary*: un giovane rilegatore riporta in un libro le creature fuggite, ispirate alle mitologie. Sette terre, con Stillmere come primo scenario.

## Che cosa ha prodotto

- **Base dello studio:** repository, Godot e addon, skill, agenti, automazioni, regole fra sessioni.
- **Racconto:** macrotrame, copioni, missioni, personaggi.
- **Creature:** bestiario di oltre cento schede, pipeline 3D, modelli e animazioni.
- **Mondo:** sette terre percorribili, cielo, acqua, vegetazione, interni, menu, viaggi, inventario, combattimento.

## Che cosa resta utile

Si riusa lo **strumento**, non il contenuto: pipeline e controlli in `tools/` e `tests/`, schede delle [tecniche](TECNICHE.md), [errori](ERRORI.md), [ricerche](ricerche/), oggetti e materiali della libreria quando reggono il confronto con la resa realistica.

## Dove sta

| Argomento | Documenti archiviati |
| --- | --- |
| Trama e mondo | `design/narrative/`, [world-lore.md](world-lore.md), `design/registry/`, [quest-registry.md](quest-registry.md) |
| Creature | `design/bestiary/` |
| Meccaniche | `design/mechanics/` (le schede della fase iniziale) |
| Terre | `design/levels/` (tranne ciò che riguarda il nuovo porto) |
| Piani e presentazione | [ROADMAP.md](ROADMAP.md) (parti sulle fasi), [roadmap-produzione.md](roadmap-produzione.md), [pitch.md](pitch.md), [ADR 0002](decisions/0002-direzione-gioco.md) |
| Stato delle altre terre | `docs/stato/` (Stillmere, Cedar Deep, Hollow Plains, Eight Vales, Floe, Scrivenhold) |

Le decisioni numerate di quella fase sono in [DECISIONS-ARCHIVIO.md](DECISIONS-ARCHIVIO.md). Le scelte di processo (motore, lingue, merge, uso delle skill, coerenza dei documenti) valgono ancora.
