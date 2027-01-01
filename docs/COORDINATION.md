# Coordinamento tra le sessioni

Regole che **ogni sessione** (trama, bestiario, meccaniche, art direction, level design, prototipo Godot, pipeline 3D, coordinamento) legge prima di lavorare. Lo scopo è uno solo: due sessioni non devono mai arrivare a due risposte diverse sulla stessa cosa.

Le decisioni già prese da Valerio e i conflitti aperti sono in [DECISIONS.md](DECISIONS.md). Le skill per disciplina sono in [SKILLS.md](SKILLS.md). Questo file non ripete né l'uno né l'altro.

Le regole marcate **[V]** vengono da Valerio o da documenti già approvati. Quelle marcate **[P]** sono proposte di questa sessione di coordinamento: valgono come prassi finché Valerio non le corregge.

## 1. Le dieci regole

1. **Leggi prima di scrivere.** Fai la checklist di inizio (§8). **[V]**
2. **Resta nel tuo territorio.** Scrivi solo nei file che la tua sessione possiede (§2). Per il resto, proponi (§4). **[P]**
3. **Vince il livello più alto del canone** (§3). Tra due documenti che si contraddicono, non scegliere in silenzio: segui quello di livello più alto e scrivi il conflitto in DECISIONS.md. **[V]**
4. **Una decisione si scrive una volta, nel suo documento, e gli altri la richiamano.** Non copiare tabelle, nomi o numeri in un secondo file: metti un link. **[P]**
5. **Non decidere al posto di Valerio.** Una scelta di gioco senza una sua decisione è una proposta, e si presenta come tale. **[V]**
6. **Usa davvero le skill** della tua disciplina e dichiara nel riepilogo quali (§7). **[V]**
7. **Una PR, un argomento, pochi file.** Modifica per sezioni, non riformattare file interi, non spostare né rinominare file esistenti senza chiedere. **[P]**
8. **Prima della PR: aggiorna `main` nel tuo branch** e rileggi i file condivisi che hai toccato. **[P]**
9. **Chiudi i conflitti che trovi**: correggi se è un fatto sbagliato nel tuo territorio, segnala se è nel territorio di un altro. **[V]**
10. **Il riepilogo finale è breve e dice cosa è cambiato per le altre sessioni** (§8). **[P]**

## 2. Chi possiede cosa

Ogni cartella ha **una** sessione proprietaria. Le altre leggono, e se serve propongono. Il proprietario è la sessione che ha creato il documento o che ne risponde per disciplina; se una sessione non esiste più, la riprende il coordinamento.

| Territorio | Proprietaria | Le altre possono |
| --- | --- | --- |
| `design/narrative/**` (trama, bibbia, personaggi, scaletta, missioni, dialoghi, sceneggiature, `nomi.md`), `docs/world-lore.md`, `docs/quest-registry.md`, `docs/narrative/` | **Trama** | leggere; correggere errori di fatto (classe B, §4) |
| `design/bestiary/**` | **Bestiario** | leggere; correggere errori di fatto |
| `design/mechanics/**`, `design/gdd/**` | **Meccaniche** | leggere; proporre |
| `design/art/**`, `assets/art/concept/**` | **Art direction** | leggere; proporre |
| `design/levels/**` | **Level design** | leggere; proporre |
| `design/ui-ux/**` | **Interfaccia** (menu, scritte a schermo, dialoghi) | leggere; proporre |
| `src/**`, `tests/**`, `project.godot`, `addons/**`, `docs/architecture/**`, ADR tecnici in `docs/decisions/` (dal 0003) | **Prototipo Godot** | leggere; segnalare bug come proposta |
| `assets/art/3d/**`, `assets/art/creatures/**`, `production/qa/evidence/`, `docs/tools/blender-mcp.md`, `tools/pipelines/**` | **Pipeline 3D** (sul PC, `C:\Dev\GameStudio`) | leggere; proporre |
| `docs/IDEAS.md` | **Ispirazioni** (sessione di studio dei giochi simili) | leggere; cambiare *stato* e *priorità* della riga che le riguarda con una PR, e aggiungere righe nuove |
| `design/audio/**`, `audio/**`, `src/core/audio/`, `src/levels/audio/`, `src/ui/audio/`, `src/gameplay/creatures/creature_voice.gd`, `default_bus_layout.tres` | **Audio** | leggere; proporre |
| `assets/ai-generated/AI_ASSET_LOG.md` | **Condiviso, solo aggiunte**: chi genera un asset aggiunge la sua riga | non modificare le righe altrui |
| `design/registry/entities.yaml` | **Condiviso**: lo aggiorna chi introduce un fatto che compare in più documenti, senza cancellare (si segna `deprecated`) | leggere |
| `CLAUDE.md`, `docs/COORDINATION.md`, `docs/DECISIONS.md`, `docs/SKILLS.md`, `CONTRIBUTING.md`, `.github/**`, `.claude/**`, `docs/ROADMAP.md`, `docs/TOOLS.md`, `docs/SETUP_PC.md`, `docs/third-party/**`, `docs/decisions/0001`-`0002` | **Coordinamento** | proporre; la mappa delle skill la aggiorna chi aggiunge o toglie una skill (regola 5 di `CLAUDE.md`) |
| `docs/decisions/README.md` (formato degli ADR) | **Coordinamento** | leggere |

Se un compito non rientra in nessuna riga, chiedi a Valerio o al coordinatore chi lo possiede **prima** di scrivere.

Per ogni nuovo territorio (per esempio una sessione audio o una sessione UI) la prima PR aggiunge una riga a questa tabella.

## 3. Gerarchia del canone

Quando due documenti si contraddicono vince il livello più alto. Dentro lo stesso livello vince il documento **più specifico per la disciplina** (tabella sotto).

| Livello | Cosa | Esempio |
| --- | --- | --- |
| 1 | Messaggio recente di Valerio, o la riga di [DECISIONS.md](DECISIONS.md) che lo riporta | "Finale unico: il libro aperto" |
| 2 | ADR accettato in `docs/decisions/` | Engine, direzione del gioco |
| 3 | Documento **sorgente** del dominio (tabella sotto) | `trama.md` per la storia |
| 4 | Documenti **derivati** del dominio (riassunti, traduzioni, registri generati) | `story-bible.md`, `world-lore.md`, `quest-registry.md` |
| 5 | Prototipo, asset e codice | `src/`, modelli, concept |

Un documento di livello 4 o 5 che contraddice uno di livello 3 ha torto, anche se è più recente. Un documento di livello 3 che contraddice il livello 1 o 2 va corretto dalla sua sessione.

### Chi vince, per argomento

Questi sono i casi in cui le sessioni si sono già sovrapposte. Questa tabella **corregge** l'idea che la story bible batta il bestiario: la story bible è una copia in inglese della trama, quindi è di livello 4, e lo dicono già il suo incipit e `world-lore.md`.

| Argomento | Sorgente (vince) | Derivati (si allineano) |
| --- | --- | --- |
| Trama, atti, finale, personaggi, tema | `design/narrative/trama.md`, poi `bibbia-narrativa.md`, `personaggi.md`, `scaletta.md` | `story-bible.md`, `docs/world-lore.md`, `missioni.md`, `docs/quest-registry.md`, sceneggiature |
| Fatti del mondo: fazioni, luoghi, regole | `docs/world-lore.md` per sintesi, ma in caso di divergenza `trama.md` | `entities.yaml`, schede di livello |
| Nomi (IT e EN) | `design/narrative/nomi.md` | tutti: nessun nome si inventa altrove |
| Aspetto, comportamento, habitat, mito di una creatura | `design/bestiary/bestiario.md` (la scheda) | art, meccaniche, codice, trama (se contraddice il mito: regola "nessuna creatura contro il suo mito") |
| Ruolo di una creatura nella storia | `trama.md` / `regioni-e-creature.md` | bestiario (campo "storia nel gioco" se esiste) |
| Fonti e miti d'origine | `design/bestiary/bestiario-note-interne.md` | — (solo interno, non va nel gioco) |
| Regole di gioco, numeri, formule | `design/mechanics/` e, quando esistono, i GDD in `design/gdd/` | codice e dati in `src/` |
| Mondo da giocare: mappe, ritmo, gating | `design/levels/` | scene Godot |
| Stile, palette, budget visivi | `design/art/art-direction.md` (dopo l'approvazione) | concept, modelli, shader |
| Concept art approvati | `assets/art/concept/` | modelli 3D che li prendono come riferimento |
| Architettura del codice, dati, salvataggi | ADR tecnici e `docs/architecture/` | `src/` |
| Se il codice mostra che una regola di gioco non regge | **vince ancora il documento di design**. Il prototipo apre una proposta (classe C): la meccanica cambia solo se Valerio la accetta | — |
| Un asset generato contraddice il bestiario | **vince il bestiario**: l'asset si rifà o si ritocca | — |

### Livelli di canone dentro un documento

Ogni voce di lore o di design porta uno stato (da `.claude/rules/narrative.md`): **Established** (approvata), **Provisional** (bozza, può cambiare), **Under Review** (in discussione). Un fatto *Provisional* non può mai contraddire uno *Established*.

## 4. Come si cambia un documento

Ogni modifica rientra in una di tre classi.

| Classe | Cos'è | Cosa fai |
| --- | --- | --- |
| **A. Tuo territorio** | Modifichi un file che la tua sessione possiede, senza toccare un livello più alto | PR diretta. Se segue una decisione di Valerio, aggiungi la riga a DECISIONS.md |
| **B. Errore di fatto in un file altrui** | Un nome, un numero, un rimando rotto, un fatto che contraddice un documento di livello più alto | PR piccola con solo la correzione. Nel corpo scrivi "Correzione in territorio altrui: sessione X" e cosa contraddiceva, con i due percorsi. Non toccare altro |
| **C. Cambia il canone o una decisione** | Nuova regola, nuovo personaggio, nuovo numero di bilanciamento che altri usano, qualunque cosa che un'altra sessione dovrebbe rifare, o che tocca un livello 1-2 | **Non modificare il documento altrui.** Aggiungi una riga alle *Proposte aperte* di DECISIONS.md (ID `P-nn`, chi la propone, dove) e, se ti serve per lavorare, descrivi nella tua PR l'ipotesi con cui procedi. Decide Valerio |

Regole per tutte le classi:

1. **Una sola cosa per PR.** Non mescolare una correzione di classe B con altro lavoro.
2. **Cambi che si propagano.** Se la tua modifica rende falso qualcosa in un altro documento, la tua PR **elenca** quei documenti (riga "Da allineare"). Se sono tuoi, li allinei nella stessa PR. Se sono altrui, è classe B, o C se il cambiamento è più di un fatto.
3. **Due PR sullo stesso file.** Chi unisce per secondo aggiorna il proprio branch su `main`, rilegge il file e risolve a mano i conflitti, **senza** sovrascrivere le righe dell'altro. Prima di toccare un file condiviso, guarda le PR aperte con `gh api repos/Vale-P-95/GameStudio/pulls`.
4. **Non si riscrive la storia di una decisione.** Si aggiunge una riga che sostituisce la precedente. Gli ADR accettati non si modificano (`docs/decisions/README.md`): se serve, un nuovo ADR o una nota in fondo.
5. **Il merge autonomo non copre il canone.** Claude fa il merge delle proprie PR da solo (D-005), ma **non** unisce una PR che introduce come "approvata" una scelta di classe C senza una decisione di Valerio a monte. Se manca, la PR dice "proposta" e lo stato in DECISIONS.md resta *Proposta*. **[P]**

### Registro dei cambi

- **Decisioni di Valerio:** `docs/DECISIONS.md`.
- **Cambi tecnici con alternative:** ADR in `docs/decisions/`, numerati. Lo standard del framework parla di `docs/architecture/`: nel repository si usa `docs/decisions/` per gli ADR (esistono 0001 e 0002) e `docs/architecture/` solo per i documenti di architettura che li accompagnano.
- **Cronologia dei file:** la storia di Git è il changelog. Ogni PR scrive nel corpo "Da allineare" e "Impatto sulle altre sessioni"; non si tiene un changelog a parte finché il repository non ha una versione da pubblicare (`write-changelog` è rimandata).

## 5. Convenzioni

### Lingua

| Cosa | Lingua |
| --- | --- |
| Conversazione con Valerio, riepiloghi, PR | Italiano |
| Documenti di design (`design/`, `docs/`) | Italiano. Fanno eccezione i documenti pensati per chi costruisce (`story-bible.md`) e le sceneggiature in inglese |
| Testo mostrato nel gioco, dialoghi, nomi, titoli, interfaccia | **Inglese** (D-004) |
| Nomi delle creature | Quelli del mito (D-010) |
| Identificatori, nomi di file, chiavi dei dati, commenti nel codice | Inglese **[P]** |

### Termini: un solo nome per cosa

I termini del mondo sono nel glossario di `design/narrative/bibbia-narrativa.md` (italiano) e in `nomi.md` (inglese). **Non si crea un terzo glossario.** Per evitare i malintesi già visti:

| Italiano | Inglese | Nota |
| --- | --- | --- |
| il Bestiario (il libro nel gioco) | the Bestiary | Non è `design/bestiary/bestiario.md`, che è il catalogo di lavoro della squadra. Nei documenti scrivi "il Bestiario" per il libro e "il bestiario del progetto" o il percorso per il file |
| Passo | Passage | Il potere che una creatura lascia |
| Custode | Warden | Creatura legata a una terra |
| Cancelleria | the Chancery | |
| Correttore | the Redactor | |
| Compilatrice | the Chronicler | |
| Voce | the Voice | Chi legge il libro; nel gioco "voce" non vuol dire "pagina" |
| inchiostro vivo | living ink | |

I nomi di luoghi e personaggi sono quelli di `nomi.md`. Se ne serve uno nuovo, **proponilo lì** (classe B/C) e usalo solo dopo.

### File, branch, commit, PR

| Cosa | Regola |
| --- | --- |
| Nomi dei file di design | minuscolo, trattini, italiano o inglese coerente con la cartella; non rinominare file esistenti senza chiedere |
| Nomi dei file di asset | `prefisso_nome_variante_NN.ext` in `snake_case`, come in `CONTRIBUTING.md` |
| Branch delle sessioni | Quello assegnato dal sistema (`claude/project-thread-…`). `CONTRIBUTING.md` (`feat/12-…`) vale per il lavoro a mano di Valerio |
| Commit | Conventional Commits (`feat`, `fix`, `docs`, `asset`, `test`, `chore`…), descrizione in italiano all'imperativo; se il lavoro viene da una storia o da un'issue, scrivi l'ID nel corpo |
| PR | Titolo `tipo: descrizione` in italiano. Corpo con: cosa cambia, **skill usate**, **Da allineare**, **Impatto sulle altre sessioni**. Una PR di documenti non ha test: "Solo documentazione" |
| Merge | Squash, senza chiedere a Valerio (D-005), dopo che i controlli passano e la regola 5 del §4 è rispettata |
| Cosa non committare | Segreti, modelli molto grandi: i binari vanno con Git LFS (`.gitattributes`); i file di prova pesanti restano nella cartella del progetto, non nel repository |

## 6. Dove stanno le cose

Una sola fonte per fatto. Prima di aggiungere un file, controlla se esiste già dove dovrebbe stare.

| Cosa | Dove |
| --- | --- |
| Decisioni di Valerio, proposte, conflitti | `docs/DECISIONS.md` |
| ADR (scelte con alternative) | `docs/decisions/` |
| Mappa delle skill | `docs/SKILLS.md` |
| Fatti che compaiono in più documenti (nomi, numeri, luoghi) | `design/registry/entities.yaml` (non si cancella: `deprecated`) |
| Registro di decisioni tecniche del codice | `docs/registry/architecture.yaml` |
| Missioni | `design/narrative/missioni.md` (sorgente) → `docs/quest-registry.md` (derivato) |
| Asset generati con AI e relativi prompt | `assets/ai-generated/AI_ASSET_LOG.md` |
| Prove visive di una modifica che si vede | `production/qa/evidence/` |
| Punto di ripresa di una sessione | `production/session-state/active.md` (locale, non nel repository) |

## 7. Skill e agenti

1. **Prima del compito** apri [SKILLS.md](SKILLS.md), trova la tua disciplina, carica le skill obbligatorie con lo strumento Skill (o `/nome`).
2. **Eseguile**, non citarle: segui i passi, riempi i modelli, lancia gli script di verifica (per esempio `dialogue_audit.py` per i dialoghi, `validate_quest_graph.py` per le missioni, `consistency-check` per i fatti del mondo). Una skill che ha uno script lo usi.
3. **Dichiara** nel riepilogo finale: skill usate, agenti usati, skill che mancavano.
4. **Se una skill contraddice un documento approvato** vince il documento (livello 3 contro metodo). Segnala il conflitto.
5. **Lavori grandi che toccano più ruoli:** una skill `team-*` coordina gli agenti giusti. Non lanciare agenti in parallelo su file che non sono tuoi.

Le skill di pubblicazione, live ops e dei generi diversi dal nostro non si usano (D-003).

## 8. Checklist

### Inizio compito

1. Leggi `CLAUDE.md` e questo file (solo le parti che non conosci).
2. Leggi [DECISIONS.md](DECISIONS.md): decisioni, proposte aperte e conflitti che toccano il tuo compito.
3. Prima di iniziare e prima di unire controlla che nessuno stia toccando gli stessi file: `python3 tools/radar/radar.py conflitti FILE…` (a lavoro avviato `conflitti --mio`). Modelli e `narrows_zone.tscn` si chiedono al coordinatore, che tiene l'elenco.
4. Aggiorna il tuo branch su `main`.
5. Leggi i documenti di dominio della tua disciplina (tabella di [SKILLS.md](SKILLS.md)): per sezione, non per intero (`.claude/docs/coordination-rules.md` regola 6).
6. Carica le skill della tua disciplina (§7).
7. Se il lavoro tocca file altrui, decidi la classe (§4) **prima** di scrivere.

### Fine compito

1. Rileggi le tue modifiche contro i documenti di livello più alto: contraddici qualcosa?
2. Se hai preso o applicato una decisione di Valerio: riga in DECISIONS.md. Se il lavoro risponde a una sua richiesta, aggiorna la riga in `docs/richieste/registro.yaml` con PR e prova, poi `python3 tools/registro/registro.py genera`.
3. Se hai introdotto un fatto che compare in più documenti: `entities.yaml`.
4. Se hai generato un asset: riga in `AI_ASSET_LOG.md` con prompt completo, modello, crediti spesi.
5. Se hai aggiunto o tolto una skill: aggiorna `SKILLS.md`.
6. PR secondo §5, con "Da allineare" e "Impatto sulle altre sessioni".
7. **Riepilogo a Valerio**, breve: cosa è cambiato, cosa serve da lui, skill e agenti usati, conflitti trovati.
8. Se un'altra sessione dipende da quello che hai fatto, dillo al coordinatore: nessuna sessione legge i messaggi di un'altra da sola.

## 9. Higgsfield, crediti e PC di Valerio

### Higgsfield

La regola dei prompt è in `CLAUDE.md` (non si ripete qui). In più:

1. **Crediti:** stima **prima** di generare (strumenti `estimate_*` del connettore). Il tetto è quello approvato in DECISIONS.md (oggi D-027: 12 crediti per 8 tavole chiave); oltre, chiedi a Valerio. **[V]** per la stima, **[P]** per il tetto per sessione.
2. **Niente doppioni:** prima di generare controlla in `assets/art/concept/` e nel registro che l'immagine non esista già. Genera in lotti, non una alla volta, quando i soggetti sono indipendenti. **[P]**
3. **Registro:** ogni risultato tenuto o scartato per motivi utili entra in `AI_ASSET_LOG.md` (file, modello, prompt completo, job, crediti, data, ritocchi). **[V]**
4. **Il concept approvato è un documento di livello 5**: serve da riferimento ma non batte il bestiario (§3).
5. **Risparmio (regola di Valerio, 21/12/2026):** niente immagini superflue; metti più viste e più dettagli in una sola tavola (viste, riquadri di dettaglio); modelli: `gpt_image_2_6` per le tavole del porto e di Wren, `muse_image_2_0` (0,25 crediti) per le prove economiche; altre creature e terre si concordano quando si riprendono (D-085). Crediti sopra i 60 di riserva prima alle tavole, video solo se li chiede Valerio. Confronto del 21/12: `assets/ai-generated/prompts/confronto-muse-seedream-2026-12-21.md`. **[P]**
6. Sessioni cloud e sessioni sul PC possono avere il connettore: chi genera lo dice nella PR, così non si genera due volte la stessa immagine. **[P]**

### PC di Valerio (`C:\Dev\GameStudio`)

1. **Una sola sessione scrive alla volta nella cartella del PC.** Prima di iniziare: `git status` pulito e `git pull` su `main`. **[P]**
2. Le sessioni sul PC fanno quello che solo il PC sa fare: Blender (con il MCP), Godot in editor, prove di prestazioni sulla GTX 1660 Super. Il resto si può fare in cloud. **[P]**
3. Blender e Godot cambiano file binari grandi: usare Git LFS e non committare file di prova pesanti (per esempio i GLB grezzi da 40 MB). **[P]**
4. Le versioni degli strumenti sono quelle di `docs/SETUP_PC.md` (Godot 4.7.x, Blender 5.3.1). Chi le cambia aggiorna quel file e apre una riga in DECISIONS.md. **[P]**
5. Prove visive (screenshot di quello che si vede) in `production/qa/evidence/`: lo chiede lo standard del framework per ogni modifica visibile. **[V]**

## 10. Miglioramenti proposti alle regole esistenti

Raccolti leggendo `CLAUDE.md`, le istruzioni del progetto e i documenti. Il 20/12/2026 Valerio ha approvato tutte le proposte (D-033, D-034 in DECISIONS.md): sono ora applicate, tranne dove la colonna "Stato" dice altro.

| # | Spunto | Dove | Stato |
| --- | --- | --- | --- |
| 1 | `CLAUDE.md` conteneva cinque regole copiate dalle istruzioni del progetto: ora c'è un solo rimando a questo file | `CLAUDE.md` | Fatto |
| 2 | Le regole non dicevano **chi può scrivere dove**: tabella al §2 | questo file | Fatto |
| 3 | Non c'era un ordine tra documenti che si contraddicono: §3, con la correzione sulla story bible | questo file | Fatto |
| 4 | Le decisioni di Valerio erano sparse in sei documenti: ricostruite in DECISIONS.md | DECISIONS.md | Fatto |
| 5 | `docs/SKILLS.md` rimandava a un file inesistente; `design/README.md` era incompleto | entrambi | Fatto |
| 6 | `.github/CODEOWNERS` assegna tutto a un autore del framework di partenza | `.github/` | Fatto (D-034) |
| 7 | Due modelli di PR in due lingue | `.github/` | Fatto (D-034) |
| 8 | "Usa le skill" era controllabile solo a parole: la PR deve avere la riga "Skill usate" e per le skill con script va indicato lo script eseguito | §5, §7 | Prassi **[P]** |
| 9 | Il merge autonomo non distingue una correzione da una nuova decisione di canone: regola 5 del §4 | §4 | Prassi **[P]** |
| 10 | Nessuno guarda le PR aperte di altre sessioni prima di lavorare: passo 3 della checklist | §8 | Prassi **[P]** |
| 11 | Branch già uniti ancora presenti (circa 15) | repository | Approvata (D-034), non ancora fatta: vedi P-05 |
| 12 | `piano-bestiario.md` indica ancora una regione iniziale e uno slice superati | `design/bestiary/` | Conflitto C-05, tocca alla sessione bestiario |
| 13 | Controllo automatico: uno script di CI potrebbe verificare i rimandi tra file, e che ogni PR di documenti abbia "Skill usate" e "Da allineare". Il repository ha già `.claude/scripts/` e `godot-ci`; è un lavoro da fare solo se i conflitti si ripresentano | `.github/workflows/` | Idea, non fatta |
