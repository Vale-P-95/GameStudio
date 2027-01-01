# Registro degli errori

Richiesto da Valerio il 21/12/2026: ogni errore commesso, una volta trovata la soluzione, diventa una **regola** in [REGOLE.md](REGOLE.md) e una voce del registro. Il registro serve a capire cosa è migliorato e a ottimizzare il flusso di lavoro per i progetti futuri.

## Come si usa

- **Le tecniche** trovate, provate, usate, inventate o scartate, con il perché, stanno in [TECNICHE.md](TECNICHE.md). Qui restano errori e correzioni. Se un errore nasce da una tecnica, la sua scheda cita il numero.
- **È il registro del know-how del progetto** (richiesta di Valerio, ribadita il 23/12/2026). Non raccoglie solo gli errori delle sessioni: ci va **ogni correzione che Valerio chiede** guardando il gioco, i video o le immagini. La voce si apre subito (`Aperto`), si completa con causa, soluzione e verifica, e si chiude quando il difetto non c'è più. Una strada provata e bocciata si scrive lo stesso, con il perché. Le lezioni riusabili vanno nelle sezioni in fondo.
- **Un file per errore**, nella cartella [errori/](errori/). Così due lavori che aggiungono un errore non si scontrano.
- **Per cercare:** `grep -ril "parola" docs/errori/`. Per un numero (E-22) si apre `docs/errori/E-22.md`. Per l'elenco completo: `python3 tools/errori/errori.py indice`, che scrive `docs/errori/INDICE.md` (non si versiona).
- **Per scriverne uno nuovo:** `python3 tools/errori/errori.py nuovo "titolo breve"`, poi si completano i campi. L'identificativo è la data più alcune parole del titolo (per esempio `E-270101-fune-montacarichi`): non si assegnano più numeri. Prima della PR: `python3 tools/errori/errori.py controlla`.
- **Numeri vecchi ripetuti:** il primo errore scritto tiene il numero, gli altri hanno una lettera (E-81, E-81b). Un rimando vecchio a un numero ripetuto può riferirsi a uno qualsiasi di loro: l'indice li elenca insieme.
- **Ogni sessione registra i propri errori**, appena la causa è chiara, con una PR (o li propone al coordinatore). Non si cancellano file: un errore risolto cambia stato.
- **Un errore senza regola non è chiuso.** Se la soluzione è una regola, va in REGOLE.md e nella voce si indica il punto; se è solo una correzione una tantum, si scrive "nessuna regola" e perché.
- **Campi di ogni voce:** data, sessione, cosa è successo, causa, impatto, soluzione, regola nata, stato (`Chiuso`, `Aperto`, `Da verificare`).
- Si scrive senza cercare colpe: conta la causa e il controllo che l'avrebbe fermato.
- Le date del 20/12/2026 e del 21/12/2026 sono quelle dei messaggi, della storia del repo o del registro del coordinatore. Dove una riga è ricostruita senza una fonte precisa lo dice (`ricostruito`).

## Lezioni per progetti futuri

1. **Controllare l'artefatto, non il messaggio.** Quasi tutti gli errori "tecnici" (puntatori LFS, test rossi, cache, terreno) sono nati dal dare per riuscita un'operazione senza guardare il risultato. Per ogni consegna esiste un controllo di un minuto (`file`, uno screenshot, un conteggio dei test falliti): va scritto prima del lavoro, non dopo l'errore.
2. **Una fonte di verità per ogni cosa** (scheda del bestiario, DECISIONS.md). I conflitti C-13, C-14, C-16 e gli ID doppi sono nati da copie parallele dello stesso dato.
3. **Prima la decisione, poi la propagazione.** Un cambio di canone non deciso resta una proposta: D-045 ha fatto spendere token e crediti in tutto il progetto prima di D-046.
4. **I file condivisi si riscrivono partendo da `main` aggiornato**, non da una copia vecchia; un controllo automatico sulle dimensioni dei file intercetta i troncamenti.
5. **Per il 3D, la qualità si decide a monte.** Volti coperti da ciocche, retro inventato e ombre cotte si evitano nella tavola di riferimento (multivista, volto libero), non in Blender. Costa meno correggere il prompt che rifare la base da 19 crediti.
6. **Controllo visivo prima del merge** (primi piani, confronto con il concept): le creature e i prop unite senza confronto sono tornate tutte indietro.
7. **Costi.** Cambi di canone, giri programmati a vuoto e avvisi a tutte le sessioni sono i tre moltiplicatori del consumo (vedi [PIANO-CONSUMI.md](PIANO-CONSUMI.md)).
8. **Registrare subito.** Un errore non scritto si ripete: lo dimostra E-08, accaduto due volte nello stesso giorno.
9. **Correggere la base, non il sintomo.** Se un movimento sembra sbagliato, si guardano prima modello, proporzioni e pesi (E-64, E-65, E-67).
10. **Mostrare ciò che il giocatore vedrà.** Video presi nel gioco, con clip e modello veri, prima a velocità normale e poi rallentati, con prima e dopo, dicendo cosa è ancora vecchio (E-68).
11. **Ciò che Valerio nota va in un controllo automatico**, così non torna: scivolamento del piede, ginocchio, polso, pop-in. Il controllo non sostituisce l'occhio.

## Strumenti provati e messi in cantina

Gli strumenti provati dal 25/12/2026 stanno in [TECNICHE.md](TECNICHE.md#scartate).

**Sculta (24/12/2026), modellazione 3D per AI senza Blender.** Esito: non lo adottiamo, ma Valerio vuole tenerlo da parte per qualcosa di specifico.

- **Bene:** su un oggetto meccanico (carro a vela) la qualità è pari a Blender, con uno script più corto (circa 4.500 caratteri contro 7.200) ed esecuzione in meno di un secondo.
- **Limiti:** la casa è venuta più piatta che in Blender; unire pezzi che si toccano perde le UV senza avvisare; non dipinge texture e non fa scheletri; non usa le nostre librerie di `village_kit`; è GPL, quindi non si copia il suo codice.
- **Quando riprovarlo:** bozze veloci di meccanismi o pezzi a geometria precisa (ingranaggi, ruote, incastri) senza librerie nostre già pronte, o se una versione nuova risolve le UV.
- **Scheda, misure, script e tavola:** [ricerche/sculta/README.md](ricerche/sculta/README.md).

## Know-how: animazioni del personaggio (stato al 23/12/2026)

**Ordine di lavoro:** proporzioni contro il concept, pesi, scheletro in pose estreme, clip, transizioni nel motore, vestiti in movimento.

**Fonti del movimento** (il confronto finale a parità di scena non è ancora chiuso):

| Fonte | Cosa ha funzionato | Limiti visti |
| --- | --- | --- |
| Cattura di persone vere (CMU) | Camminata, corsa e scatto: peso naturale, scelti da Valerio | Capriola, frenata e salto chiedono ritocchi |
| Video Higgsfield con SAM 3D | Busto e braccia dei colpi di lama; capriola | Profondità delle gambe sbagliata: spada e piedi a mano. Camminata e corsa scartate per passo troppo corto |
| Librerie di animazioni | Base rapida, adattata allo scheletro | Camminata troppo lenta per il gioco |
| Pose scritte a mano in Blender | Clip delle armi | Trasferimenti di peso meno naturali |

**Controlli:** banco comune `tools/godot/wren_bench.*` (stesso copione; lato, fronte, retro, braccio) e `tools/audit/wren_motion_check.py` (PR 577): allungamento, torsione, gomiti, ginocchia, dita, scatti, rigidità. Da guardare anche: ginocchio in linea con anca e piede, tallone che tocca per primo, pianta in appoggio, mano in linea con l'avambraccio, piede che non scivola.

**Transizioni nel motore** (PR 580, non ancora unita): inerzia al posto delle dissolvenze e piedi piantati. Scivolamento mediano del piede d'appoggio: camminata 0,23 → 0,00 m/s, corsa 0,83 → 0,00, scatto 0,68 → 0,00.

**Cambiare le proporzioni di uno scheletro già animato (23/12/2026):**

- Le rotazioni delle clip valgono anche su ossa più lunghe. Le tracce di posizione no: `char_wren_blade_combat.glb` ne ha su tutte le ossa e riporterebbe le lunghezze vecchie. Vanno riadattate insieme al modello.
- Il bacino si scala sulla lunghezza della gamba (x1,070 qui), non sulla scala del modello (x0,964): con il fattore sbagliato i piedi finiscono 8 cm sotto terra. Si controlla la quota di tallone e punta in appoggio.
- La mesh ha due gruppi di pesi (`JOINTS_0` e `JOINTS_1`): vanno deformati insieme.
- Prima di toccare le ossa si confronta il vestito con il concept: un cappotto troppo lungo e un bracciale troppo grosso falsano le proporzioni più delle ossa.
- Prima di filmare si legge in `player_animator.gd` quali clip usa il gioco.

**Movimento ricavato da video (GEM-X, `tools/mocap/`), correzioni del 23/12:**

- Attore in abiti aderenti su fondo liscio: il cappotto lungo nasconde le articolazioni.
- La posa del video si copia: se il video ha le braccia parallele, la clip le ha parallele. Si giudica il video prima della clip.
- Camminata e corsa "sul posto" danno un passo troppo corto per il gioco (0,8 e 1,6 m/s contro 1,6 e 3,9).
- Il salto generato dura più di quello del gioco: si prendono le pose (carico, spinta, raccolta, atterraggio), il tempo lo dà il gioco.
- Nelle andature il polso resta entro 6° dall'avambraccio (E-69, per queste clip). Tallone e pianta nella camminata non sono ancora corretti.
- Ritmo diverso per carico, azione e uscita con `KNOTS`, invece di comprimere tutto allo stesso modo.

