# Regole fissate da Valerio

Elenco unico delle regole che Valerio ha dato alle sessioni. **Ogni sessione lo legge e lo rispetta prima di ogni compito.** Le istruzioni del progetto contengono una sola riga che rimanda qui, così le nuove regole si aggiungono con una pull request senza toccare le istruzioni.

Il coordinatore aggiorna questo file ogni volta che Valerio dà una regola nuova. Il dettaglio sta nei documenti collegati: qui si trova la regola in breve e dove leggerla per intero. In caso di conflitto vale la gerarchia di [COORDINATION.md](COORDINATION.md) §3 e le decisioni di [DECISIONS.md](DECISIONS.md).

## 1. Come lavorano le sessioni

1. **Merge.** Valerio autorizza in modo permanente il merge delle pull request da parte di Claude: non gli si chiede di fare il merge, lo si fa direttamente.
2. **Skill.** Prima di ogni compito si consulta la mappa [SKILLS.md](SKILLS.md), si caricano ed eseguono davvero le skill pertinenti (procedimenti, modelli, script di verifica), non solo le si legge. Il riepilogo finale elenca le skill usate. Se manca una skill utile, la si segnala.
3. **Coerenza.** I documenti in `design/` e `docs/` sono la fonte di verità condivisa: si leggono prima di lavorare, si aggiornano con una PR e i conflitti con altre sessioni si segnalano invece di cambiare il lavoro altrui ([COORDINATION.md](COORDINATION.md) §1, §3, §4).
4. **Lingua.** Si comunica con Valerio in italiano.
5. **Risposte di Valerio.** Un 👍 (like) di Valerio su una domanda sì/no vale come "sì". Su una domanda con più opzioni non basta: si chiede quale.
6. **Mandato della notte (D-048).** Quando Valerio è assente e ha dato tutti i permessi, le sessioni non restano senza compiti e riprendono al ripristino dei limiti. La pausa chiesta da Valerio ha la precedenza: si ferma tutto dopo aver salvato il lavoro su GitHub.
7. **Animazioni (regola di Valerio, 22/12/2026).** Fluide, verosimili, non scattose e di alto impatto visivo, in combattimento e fuori, senza risparmiare sul lavoro. Criteri e controlli: [guida-animazioni.md](../design/art/guida-animazioni.md).

## 2. Higgsfield e immagini

1. **Prompt super dettagliati** ([CLAUDE.md](../CLAUDE.md), sezione Higgsfield): ogni prompt per immagini, video, render o modelli 3D descrive soggetto, taglia e proporzioni, anatomia, materiali, colori, ambientazione, luce, inquadratura, stile, scopo e vincoli (niente testo, loghi o design esistenti). Si basa sulle informazioni delle altre sessioni: bestiario (`design/bestiary/`), trama e lore (`design/narrative/`, `docs/world-lore.md`), art direction (`design/art/`), meccaniche (`design/mechanics/`), livelli (`design/levels/`).
2. **Stima prima di generare** e registro di ogni asset con il prompt completo in `assets/ai-generated/AI_ASSET_LOG.md` ([COORDINATION.md](COORDINATION.md) §9).
3. **Niente immagini superflue.** Più viste e più dettagli in una sola tavola. `muse_image_2_0` (0,25 crediti) per esplorazioni, ambienti e prop; `seedream_5_5` (1,5 crediti) solo per la tavola finale di una creatura. Confronto e verdetto in `assets/ai-generated/prompts/confronto-muse-seedream-2026-12-21.md`. Struttura del brief e modelli per tipo: [design/art/guida-prompt-higgsfield.md](../design/art/guida-prompt-higgsfield.md).
4. **Niente doppioni:** prima di generare si controlla in `assets/art/concept/` e nel registro.
5. **Crediti e token** ([PIANO-CONSUMI.md](PIANO-CONSUMI.md)): ondate di massimo 3 sessioni in ordine di priorità, Sonnet come modello normale e Opus solo dove serve, contesto sotto i 150 mila token, nessun giro a vuoto, avvisi solo alle sessioni interessate, nessuna nuova base 3D finché ce ne sono più di 2 in attesa di Blender, avviso a Valerio quando i crediti scendono sotto 60 (lui ricarica). Il piano è **approvato da Valerio** (21/12/2026, messaggio "si").
6. **Su GitHub solo i file finali** (richiesta di Valerio, 21/12/2026: i file pesanti stanno sul disco del PC). Vanno su GitHub i GLB con le texture incorporate (LOD1 e LOD2 con texture a 2K e 1K), i README, gli script, i `.toml` e le evidenze JPEG. I `.blend`, i PNG separati delle texture e gli intermedi restano sul disco del PC. Oltre circa 150 MB per creatura c'è dentro qualcosa che non va. Vedi anche §4.11 e la skill `fedelta-riferimento` (PR 293). **Vale per ogni file pesante e per ogni sessione, anche nei rami di lavoro (22/12/2026):** ogni caricamento in Git LFS occupa spazio per sempre, anche se poi il file si cancella o il ramo si elimina, e la quota gratuita è di 10 GB. Si fa commit di un file pesante solo quando è la versione finale; le prove intermedie restano in `/mnt/project-files`, sul disco del PC o su OneDrive. **Prima di scaricare da GitHub** (il traffico gratuito è di 10 GB al mese) si usa la copia condivisa `/mnt/project-files/lfs-cache/` (istruzioni nel suo `README.md`). In `/mnt/project-files` le immagini salvate sciolte possono essere modificate dal servizio: gli originali vanno dentro un archivio tar.
7. **Suoni (regola di Valerio, 21/12/2026).** Ogni suono si genera con un prompt da sound designer esperto **e** con l'immagine di riferimento della creatura o dell'ambiente allegata, quando il modello la accetta. Il ruggito dell'hodag fatto così è risultato nettamente superiore agli altri. Struttura, modelli e costi: [design/audio/guida-prompt-suoni.md](../design/audio/guida-prompt-suoni.md).

## 3. Creature, 3D e aspetto

1. **Qualità delle creature 3D (D-049).** Dettaglio massimo, chiaro e pulito su tutta la creatura (volto, occhi, capelli o pelo, corpo, mani, vestiti), prompt specifici per ogni creatura dalla scheda del bestiario, contorno seppia sottile come su leshy e curupira. Il volto e gli occhi vanno curati con particolare attenzione. Standard completo: [standard-qualita-creature-3d.md](../design/art/standard-qualita-creature-3d.md).
2. **Creature a gruppi di 2** (D-048): finito un gruppo si passa al successivo, al ritmo di Blender.
3. **Bestiario illustrato.** Ogni creatura completata con Higgsfield e Blender ha le sue immagini (concept e render 3D) nella propria scheda, sia nel documento del bestiario (`design/bestiary/bestiario.md`) sia nelle schede in `design/bestiary/`. Il testo segue la scheda, che vince sull'aspetto e sul comportamento ([COORDINATION.md](COORDINATION.md) §3).
4. **Ambienti, luoghi e prop (regola di Valerio, 21/12/2026).** Devono essere fedeli ai concept Higgsfield e dettagliati al massimo, come li crea Higgsfield. Case, castelli, mobili e oggetti semplici si costruiscono in Blender, anche via script, senza crediti; la base image-to-3D di Hunyuan resta per creature, personaggi, volti e forme organiche uniche (**D-055**, 22/12/2026). In entrambi i casi: texture 4K, contorno seppia sottile, **confronto con il concept prima di unire** la PR. Il concept è il riferimento visivo (`assets/art/concept/`), ma non batte il bestiario né le decisioni di Valerio. Standard: [standard-qualita-creature-3d.md](../design/art/standard-qualita-creature-3d.md).
5. **Fedeltà al riferimento (D-051, 21/12/2026, "ok procedi").** Ogni base 3D parte da una tavola multivista Seedream (fronte, fianchi, retro), si genera con Hunyuan 3.1 Pro dalle viste (Rodin HighPack solo per i boss), riceve in Blender il concept proiettato sulla texture, ha barbe, capelli e pelo in geometria e si consegna con il confronto numerico dei colori. Procedura: skill `fedelta-riferimento`; standard §2b.
6. **Filtro carta rimosso (D-050).** Valerio ha abbandonato il filtro carta in post-produzione: il look del gioco non passa più da `paper_post`. Non lo si reintroduce senza una sua nuova decisione.
7. **Wren.** Aspetto di default come D-047 (variante H); personalizzazione con armi, vestiti e oggetti in stile fantasy medievale con creature mitologiche.
8. **Tre filoni in parallelo** (proposta di Valerio, 21/12/2026): design del protagonista con armi e oggetti, creature, ambienti. Si accendono nei limiti del piano consumi (§2.5).

9. **Volto libero (regola di Valerio, 21/12/2026).** Nelle tavole multivista fronte, occhi, naso e guance restano liberi in ogni vista, capelli e sopracciglia sono in masse compatte, e prima di generare la base 3D si controllano i primi piani della testa (skill `fedelta-riferimento`, passi 1 e 3b; guida prompt, clausola FACE CLEAR, PR 266). Scopo: evitare ciocche davanti alla pelle non colorate come la pelle, che creano problemi in Blender; si risolve a monte, nella generazione del 3D.
10. **Volto dalla base (regola di Valerio, 21/12/2026).** Sulla testa di creature e personaggi non si proietta il concept e non si ridipinge nulla: il volto resta la texture della base Higgsfield. Se il primo piano mostra aloni, ciocche sul viso o occhi sbagliati, si corregge la tavola e si rigenera. Blender serve solo per ritocchi senza bordi. Primi piani della base, di Blender e di Godot prima del merge (E-22, PR 281). Valerio non vuole più vedere questo tipo di errori su nessuna creatura o personaggio.

## 4. Errori e controlli prima di consegnare (regola di Valerio, 21/12/2026)

1. **Ogni errore diventa una regola.** Quando una sessione commette un errore e si trova la soluzione, la scrive qui come regola (con il coordinatore, via PR) e la registra in [ERRORI.md](ERRORI.md).
2. **Ogni sessione registra i propri errori** in [ERRORI.md](ERRORI.md): ID, data, sessione, cosa è successo, causa, impatto, soluzione, regola nata, stato. Il registro copre l'intero progetto; le lezioni per i progetti futuri stanno in fondo al file.
3. **Immagini.** Prima di consegnare o unire un file immagine si controlla con `file` che sia davvero un PNG o un JPEG e non un puntatore Git LFS o un riferimento a GitHub (E-08).
4. **Controlli rossi.** Non si unisce una PR con un controllo rosso, e un controllo deve contare anche i test falliti, non solo quelli in corso (E-09).
5. **CI.** Dopo una modifica alla CI si verifica un giro completo su `main` (E-10).
6. **Creature e prop.** Prima di unire si guardano i primi piani (volto, occhi, mani) e si confronta con il concept e con la scheda (E-12, E-13).
7. **Prima di ogni commit** si controlla con `git diff --cached` che non ci siano file `.import` né texture estratte da Godot (E-18..E-21, PR 279).
8. **Dopo ogni export** si verifica l'orario dei file GLB, per essere sicuri che siano quelli appena esportati (E-18..E-21, PR 279).
9. **Spazio su disco.** Prima di commit, rebase ed export si controlla lo spazio libero e ci si ferma sotto i 3 GB (E-18..E-21, PR 279).
10. **Pulizia a fine lotto.** A fine lotto, dopo il merge e dopo aver verificato che i file finali siano su `main`, la sessione sul PC rimuove i propri worktree e svuota la propria cartella `_work` (E-21).
11. **Non saturare mai lo spazio GitHub (regola di Valerio, 21/12/2026).** I file grezzi pesanti (basi Hunyuan da 40 MB e altri intermedi) vanno in `/mnt/project-files/` e non in Git LFS. Su `main` restano solo i file finali. A ogni PR pesante si controlla l'uso di LFS (`git lfs ls-files -s`) e ci si ferma oltre l'80% di 10 GiB, cioè 8 GiB: oltre quella soglia si avvisa il coordinatore prima di aggiungere altri file. Al 21/12/2026 i file in LFS sono circa 5,5 GB (1.144 file, quasi tutto in `assets/art`). **Tetto fino alla pulizia (22/12/2026):** finché il repository non viene alleggerito si caricano solo versioni finali, una volta sola, con un tetto complessivo per tutte le sessioni di circa 1 GiB al giorno. Le versioni intermedie restano fuori da GitHub, in una sola copia, senza riempire il disco del PC. Ciò che supera il tetto si mette in fila, con precedenza ai vestiti di Wren. Il lavoro non si ferma e la qualità non si abbassa. Il conto giornaliero lo tiene la sessione «Rendere privato il gioco senza costi».

## 5. Sospensioni attuali

- **Trama sospesa** (21/12/2026): il focus è su world building, creature, ambientazioni e meccaniche. Dove un punto dipende dal ruolo della Cancelleria (P-07) si annota e si va avanti.
- **Steam** rimandato finché Valerio non lo chiede.

## Come si aggiunge una regola

Quando Valerio dà una regola nuova, il coordinatore la scrive qui con una PR, la mette nella sezione giusta con la data e il riferimento (messaggio o decisione), e se è una decisione la registra anche in [DECISIONS.md](DECISIONS.md). Le sessioni non modificano questo file: propongono la modifica al coordinatore.
