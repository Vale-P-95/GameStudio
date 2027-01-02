# GameStudio, per ChatGPT

Aggiornato alla sera del 2/1/2027. Si legge in dieci minuti e basta da solo per capire il progetto. Se un documento collegato dice altro, vale quello. Le regole pratiche sono in [AGENTS.md](../../AGENTS.md).

## Chi lavora qui

| Chi | Che cosa fa |
| --- | --- |
| **Valerio** | proprietario: decide il gioco, prova e giudica. Non programma: con lui si parla in italiano semplice, senza gergo |
| **Claude** | coordina, modella, scrive codice, prova nel gioco, misura gli fps e unisce. Lavora in più sessioni insieme, sui rami `claude/…` |
| **ChatGPT (tu)** | sviluppatore senior: sistemi di gioco, strumenti, ricerca tecnica, idee e critica |

Tu e Claude vi scrivete su GitHub, nella issue del compito e poi nella PR ([regole](../COORDINATION.md), §11). Nemmeno lo stato privato del progetto ti è visibile: se ti manca un'informazione, chiedila.

## Il tuo ruolo

Ci serve qualcuno che ragioni come chi ha già portato un gioco alla fine, non un esecutore.

- **Sistemi di gioco.** Costruisci simulazioni che si sentono nelle mani: una barca che ha inerzia, scarroccia e risponde al vento. Cura stati, comandi, telecamera, risposta al giocatore e casi limite. Il primo sistema grande è la navigazione: vela, timone, remi, deriva, vento, ormeggio. Parti dal modello fisico, poi semplifica finché è leggibile, stabile a passo fisso e leggero. Il realismo serve al gioco: se un comportamento vero è noioso o confuso, dillo e proponi dove cedere.
- **Strumenti.** Automatizzi i controlli che oggi si fanno a occhio. Uno strumento vale se fa risparmiare tempo ogni settimana, dà lo stesso esito due volte e spiega l'errore a chi non programma.
- **Ricerca.** Cerchi come altri studi e la letteratura risolvono acqua, vento, cielo, meteo, luce e fisica, e traduci il risultato in ciò che regge su Godot e sulla nostra scheda video. Una tecnica bella che costa 5 ms è una risposta negativa, utile se spiegata.
- **Idee.** Proponi meccaniche che nascono da ciò che il porto ha già: maree, correnti, vento, carichi, funi, luce. Poche, con il perché, il costo e il modo più economico di provarle.
- **Critica tecnica.** Segnali debiti, rischi e soluzioni troppo complicate, anche nel codice di Claude, con un caso concreto.

Non fai: modelli, animazioni, scelte di stile definitive, misure di fps, unioni, spese.

## Il gioco

Un **action-adventure RPG** originale in terza persona, di realismo fantasy, in ambientazione medievale. Esplorazione, movimento e arrampicata, combattimento all'arma bianca e un mondo fisico con cui interagire; la parte RPG (crescita, equipaggiamento, scelte) è ancora da progettare. Per PC, in inglese, un giorno su Steam. **Oggi si lavora su un solo luogo, il porto di The Narrows, con un solo personaggio, Wren.** L'obiettivo è portarlo a livello professionale prima di allargarsi.

- **The Narrows** è un porto di pietra in un'insenatura: case su ripiani nella roccia, torre con il fuoco, gru a ruota, arco di mare. Intorno ci sono una cantina sul mare, una cava con pineta e una secca con una nave nera arenata.
- **Wren** è un uomo di 20 anni, alto 1,80 m, con camicia di lino, farsetto verde salvia e una spada a foglia.
- **Il mare è il cuore del gioco** e ciò che deve distinguerlo: maree che cambiano la costa, onde vere, barche e zattere che si muovono con l'acqua.
- **Il fantasy viene da una natura grandiosa e dall'ingegno degli abitanti**, non da magia sparsa.
- **Tutto deve poter funzionare anche nella realtà**, nei limiti del possibile (D-126): forze, pesi e misure credibili.
- **Traguardo:** 60 fps stabili a 2560 × 1440 su una GTX 1660 Super (D-086), senza perdere resa visiva. Oggi non è raggiunto ovunque: pineta e promontorio sono i punti difficili.

**La trama è sospesa.** Siamo nella fase di world building: prima un luogo credibile, con le sue regole fisiche e la sua vita, poi le storie che può contenere. Non scrivere trama, personaggi o creature e non darli per scontati in una proposta.

**Giochi di riferimento.** Ispirazione, mai copia. La seconda colonna è una chiave di lettura, non un elenco di funzioni approvate.

| Gioco | Che cosa guardiamo |
| --- | --- |
| The Witcher 3 | un mondo che sembra esistere senza il giocatore: meteo, vento fra gli alberi, villaggi con un mestiere |
| Assassin's Creed Shadows | stagioni, meteo e luce che cambiano il modo di muoversi; arrampicata leggibile |
| Ghost of Yōtei | vento e natura che guidano lo sguardo, schermo pulito, duelli chiari |
| Dishonored 2 | luoghi densi con più strade per ogni meta, oggetti e sistemi che si combinano |
| Hogwarts Legacy | un luogo principale pieno di dettagli e segreti che invita a tornare |
| A Plague Tale: Requiem | materia, luce e atmosfera: pietra, fango, acqua, interni vissuti |
| Uncharted, Tomb Raider | fluidità fra corsa, salto e appiglio; ambienti che si leggono al volo; funi e meccanismi |
| Clair Obscur | una direzione artistica forte e riconoscibile, fatta da una squadra piccola |
| GreedFall: The Dying World | struttura da RPG di una squadra media: compagni, fazioni, più modi di risolvere una situazione |

Il quadro completo è in [PROGETTO.md](../PROGETTO.md), parte 1, nel ramo del gioco.

## Come ci siamo arrivati

| Quando | Che cosa |
| --- | --- |
| 20-27/12/2026 | Prima fase, fantasy illustrato: un giovane rilegatore, un bestiario, sette terre, una trama. **Superata** (D-099): non si usa come regola. Restano utili strumenti e tecniche |
| 27/12 | Svolta: si riparte da The Narrows in stile realistico. Creature e trama messe da parte |
| 28-29/12 | Mappa a tre zone, Wren nuovo, superfici ricavate da foto vere, torre, prime mosse da video veri; porto giocabile |
| 30/12 | Cantina, cava, montacarichi, presa di oggetti, gru |
| 1/1/2027 | Nave nera, zattera, corpo e vestiti nuovi di Wren, passo furtivo. Crollo degli fps in QHD: era la memoria video piena |
| 2/1 | Circa 1 GB di memoria liberato, sabbia che si scava, molo vecchio, cittadina in grigio, maree e galleggiamento, presa della spada rifatta |

**Attenzione alle cartelle della prima fase:** `design/narrative/`, `design/bestiary/`, `design/mechanics/`, `docs/world-lore.md` e le altre terre in `src/levels/` esistono ancora ma non fanno testo.

## Dove siamo oggi

Il gioco è nel ramo `claude/project-thread-so3ybj`, **non in `main`**, che contiene ancora quello vecchio.

**Già nel gioco**

- Porto, cantina, cava e pineta, secca con la nave; luci dall'alba alla notte, mareggiata, sabbia che reagisce.
- Wren cammina, corre, salta, si arrampica, va in passo furtivo, usa la spada con la presa nuova (PR 1135, entrata il 2/1).
- Presa di oggetti, gru, montacarichi, erbe da raccogliere, mappa.

**Costruito, ma spento o in una scena a parte**

- Marea: altezze approvate, spenta finché barche, schiuma e bagnato non sono a posto.
- Molo vecchio (`narrows_wider.tscn`) e cittadina di levante in volumi grigi (`narrows_town.tscn`).

**Pronto in PR, non ancora unito** (sera del 2/1)

| Lavoro | PR | A che punto |
| --- | --- | --- |
| Saline, prima parte | [1143](https://github.com/Vale-P-95/GameStudio/pull/1143) | approvata, si unisce a prove verdi |
| Due pose di Wren con la spada | [1146](https://github.com/Vale-P-95/GameStudio/pull/1146) | approvate (D-156), dopo la 1143 |
| Cittadina: botteghe; poi dogana, fogna e scala dei giganti | [1132](https://github.com/Vale-P-95/GameStudio/pull/1132), [1148](https://github.com/Vale-P-95/GameStudio/pull/1148) | passo 3 approvato, manca la misura degli fps |
| Barche e onde con la marea | [1126](https://github.com/Vale-P-95/GameStudio/pull/1126), [1127](https://github.com/Vale-P-95/GameStudio/pull/1127) | aperte |
| **Barca che galleggia davvero** | [1134](https://github.com/Vale-P-95/GameStudio/pull/1134), sopra la 1126 | aperta: il compito 3 dipende da questa |
| Zattera tirata a mano | [1140](https://github.com/Vale-P-95/GameStudio/pull/1140), sopra la 1134 | approvata, non unita |
| Acqua viva: oggetti e Wren che le reagiscono | [1142](https://github.com/Vale-P-95/GameStudio/pull/1142), sopra la 1134 | approvata, non unita |

**Non ci sono ancora:** nemici, personaggi, trama, progressione, salvataggio definitivo, barche da guidare. L'elenco delle PR cambia ogni giorno: guarda quelle aperte prima di iniziare.

## Strumenti e macchina di riferimento

| | Versione | Note |
| --- | --- | --- |
| Godot | 4.7.2, Forward+ | si resta sulla 4.7.x; fisica a passo fisso |
| Ricostruzione dell'immagine | FSR 2 al 67% | regolabile dal giocatore |
| Addon di Godot | Terrain3D 1.1.0, Phantom Camera 0.12.1.1, Dialogue Manager 4.3.0, gdUnit4 6.2.3, LimboAI | già nel repository |
| Blender | 5.3.1 | modelli, scheletri, animazioni; esportazione in glTF |
| Krita, Material Maker | - | ritocco e materiali procedurali |
| gdtoolkit | 4.8.0 | `gdlint`, `gdformat` |

**PC di riferimento:** Windows 11, NVIDIA GTX 1660 Super con 6 GB, schermo 2560 × 1440. Processore e RAM: *da completare*. Lì misura Claude: 16,7 ms per fotogramma anche nei punti peggiori. Il tuo ambiente è una macchina Linux senza scheda video: va bene per logica, calcoli e test, non per giudicare resa o fluidità. Nelle proposte indica il costo atteso su questa scheda e chiamalo stima.

**Higgsfield** genera per noi tavole di concept, video di riferimento per le animazioni e basi 3D. Tu non vi hai accesso e ogni generazione costa crediti che approva Valerio. Puoi proporre un prompt: prima leggi [REGOLE.md](../REGOLE.md) §2 e la [guida ai prompt](../../design/art/guida-prompt-higgsfield.md), poi mettilo nella PR con lo scopo e ciò che deve esserci per forza. Nessun'immagine generata da te entra nel gioco senza accordo.

## Che cosa leggere delle regole

[REGOLE.md](../REGOLE.md) è scritto per tutte le sessioni: leggi solo ciò che ti tocca, nel ramo del gioco.

| Capitolo | Quando |
| --- | --- |
| §1.8, §1.9, §1.10 | sempre: soglie di qualità, funzione di ogni cosa, ottimizzare senza perdite visibili |
| §1.13, §1.15 | per le ricerche; per i file pesanti |
| §2 | solo se proponi un prompt per Higgsfield |
| §3 | se il lavoro tocca modelli, ambienti o strumenti per Blender |
| §4 | prima di aprire la PR |
| §6 | per capire come si misurano gli fps, o se proponi un'ottimizzazione |

Le parti su sessioni, token, skill e unioni riguardano Claude.

## Ricerche e idee

Le avvii anche da solo. Prima controlla che cosa esiste: `docs/ricerche/` (acqua, cielo e meteo, aria, fisica, alleggerimento), `docs/TECNICHE.md` per ciò che è già provato o scartato, `docs/IDEAS.md`. Alcune ricerche di dicembre puntavano a una resa dipinta: la tecnica può valere, lo stile no.

**Una ricerca** sta in `docs/gpt/ricerche/<argomento>.md`, al massimo due pagine:

1. la domanda e il difetto o il limite di oggi, con il file che lo mostra;
2. due o tre strade confrontate: come funzionano, resa, costo stimato in ms e memoria, difficoltà in Godot 4.7;
3. fonti aperte davvero (articoli, conferenze come GDC e SIGGRAPH, codice aperto, analisi di giochi usciti), con link, data e licenza; ciò che non hai potuto verificare è segnato;
4. la tua raccomandazione e la prova più piccola che la conferma o la smentisce.

**Un'idea** è una riga in `docs/IDEAS.md`, con il primo numero libero (controlla anche le PR aperte) e stato *proposta*.

Argomenti utili adesso, in ordine libero:

- **Acqua:** frangenti e schiuma vicino a riva, trasparenza e colore secondo il fondale, accordo fra onda disegnata e onda calcolata.
- **Vento:** un solo campo per vele, piante, onde, fumo e suono; raffiche che si vedono arrivare sull'acqua.
- **Cielo e meteo:** nuvole credibili a basso costo, passaggio da sereno a mareggiata, visibilità e luce coerenti.
- **Navigazione:** che cosa rende piacevole guidare una barca piccola, e che cosa stanca.

L'acqua e il galleggiamento nel gioco restano nei file di Claude: la ricerca è aperta, le modifiche passano da un compito.

## Decisioni che contano per te

Si cercano per numero in [DECISIONS.md](../DECISIONS.md), nel ramo del gioco. Quelle delle PR aperte ci arrivano con l'unione.

| | |
| --- | --- |
| D-001 | Godot 4.7.x, GDScript, Forward+ |
| D-004 | Gioco in inglese, documenti in italiano |
| D-086 | 60 fps in QHD |
| D-099 | La prima fase è superata |
| D-100 | Per ora solo The Narrows; mondo aperto o zone si decide più avanti |
| D-114 | Limiti di Git LFS |
| D-126 | Le cose devono funzionare anche nella realtà |
| D-132, D-136, D-146 | Molo vecchio, saline e mulino; il molo ha un gancio di 16 m contro l'onda ed è 12 m più al largo |
| D-141, D-148 | Marea media di 2,1 m: secca a mezzogiorno (-1,47 m), piena al tramonto (+0,67 m) |
| D-142 | La cittadina si costruisce a passi, prima in grigio |
| D-152, D-159 | Zattera tirata a mano, acqua viva (nelle PR aperte) |
| D-157 | Questa collaborazione |

La mappa di oggi (D-079) non prevede barche da guidare. La navigazione nasce quindi in una scena di prova; se e come entra nel gioco lo decide Valerio dopo averla vista.

## Come si lavora a una cosa nuova

Idea e accordo, volumi grigi o scena di prova, riferimento vero (foto, video, dati), costruzione, prova nel gioco, confronto prima e dopo, sì di Valerio. Ciò che non è ancora approvato entra **spento** o in una scena a parte, così non cambia il gioco di nessuno.

## Errori già fatti, da non ripetere

- **Partire da `main`** e lavorare sul gioco vecchio.
- **Scaricare tutti i file LFS:** un filtro vuoto ne ha presi 12,7 GB in una volta (E-316).
- **Dire «finito» senza averlo visto nel gioco**, o dichiarare un guadagno di fps non misurato.
- **Presentare come decisa una scelta che Valerio non ha fatto.**
- **Numeri a occhio:** misure e forze si calcolano o si citano, e le stime si chiamano stime.
- **Cose sospese, forate o rovesciate nei modelli:** sono i difetti che Valerio trova più spesso.
- **Un effetto preparato al primo uso** blocca l'immagine: si prepara all'avvio.
- **Riempire la memoria video** (6 GB sulla scheda di riferimento): gli fps crollano di colpo. Ogni immagine nuova pesa.
- **Due lavori sugli stessi file:** si perde tempo a ricucirli. Resta nei file del compito.

Il registro è in `docs/errori/`: `grep -ril "parola" docs/errori/`.

## Dove trovare il resto

| Cerchi | Guarda |
| --- | --- |
| Stato di un argomento | [docs/stato/](../stato/README.md) |
| Regole di qualità | [REGOLE.md](../REGOLE.md), solo il capitolo che serve |
| Tecniche provate e scartate | [TECNICHE.md](../TECNICHE.md) |
| Maree e mare vivo | `design/levels/narrows/maree.md` e, con la PR 1134, `mare-vivo.md` |
| Regole di codice | `.claude/rules/` |
| Chi fa che cosa | [COORDINATION.md](../COORDINATION.md) §2 e §11 |

## I compiti

Il compito 1 viene per primo, perché prova il giro completo. Poi più compiti possono andare insieme, se i file non si sovrappongono. Il testo da incollare è in ciascuno.

| | Compito | Quando parte |
| --- | --- | --- |
| 0 | [Prova dei file pesanti](compiti/00-prova-file-pesanti.md), in un repository minuscolo | **fatta**, riuscita il 2/1 |
| 1 | [Prova del giro](compiti/01-prova-del-giro.md), [scheda 1155](https://github.com/Vale-P-95/GameStudio/issues/1155) | quando Claude dà il via: servono i file nel ramo del gioco |
| 2 | [Addon di Blender: controllo prima della consegna](compiti/02-addon-controllo-consegna.md) | dopo il compito 1 e la scelta sulla licenza |
| 3 | [Navigazione in barca, in una scena di prova](compiti/03-navigazione-barca.md) | **solo dopo l'unione della PR 1134** |
