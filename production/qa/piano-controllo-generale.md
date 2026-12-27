# Piano del controllo generale del gioco

Richiesto da Valerio il 24/12/2026: finire i lavori in corso, controllare tutto il gioco e ripartire dal risultato.

**Risultato:** un solo elenco di difetti in ordine di gravità (critico, grave, medio, lieve), ognuno con posizione, causa quando è nota e foto quando il difetto ha un posto. Lo strumento è il collaudatore automatico (`tools/godot/playtester/README.md`).

**Quando parte:** quando il coordinatore dice che le unioni sono finite. Si prova una sola versione di `main`, scritta in testa all'elenco: se `main` cambia durante il giro, i cambi aspettano il giro dopo.

## Cosa si controlla

| Parte | Come | Dove gira |
| --- | --- | --- |
| Sette terre: sentieri nei due sensi, fuori strada, collisioni degli oggetti, materiali, errori | giro completo del collaudatore | cloud |
| Interni: 88 stanze, porte, scale, uscite, spazio per muoversi | `check=rooms` | cloud |
| Dungeon: La Sentina, unico costruito | `sentina` | cloud |
| Wren: 7 vestiti, accessori, usura, armi, pezzi, munizioni, attrezzi, consumabili | `gear` | cloud |
| Creature: su un piano di prova e nel loro posto | `creatures`, `check=creatures` | cloud |
| Oggetti usabili all'aperto: raccolta, ritrovamenti, banchi, riposo, dialoghi, scale, scene | `check=uses` | cloud |
| Ogni zona accanto alla sua tavola: 188 coppie | `plates` | PC per luce e colori |
| Fluidità, scatti, pop-in, lampi | giro con la scheda grafica | PC |

## Controlli mirati

1. **Narrows, 11 percorsi su scale, ponte e pontile.** Due sessioni hanno esiti opposti sulla stessa versione. Si percorrono sul PC di Valerio e vale quell'esito.
2. **Wren nuovo (PR 629):** mano sulla lancia impugnata e riposta, falda del cappotto con la coscia piegata, balestra. Primi piani con `capture_grip.tscn` e `capture_cloth_motion.tscn`, giudicati a occhio.
3. **Armi della PR 674:** una per ogni famiglia, in mano, riposta e durante un colpo (`capture_weapon_clips.tscn`). `gear` prova tutte le altre senza foto.
4. **Hodag, Kappa e Tarantasio dopo la PR 656:** foto in gioco accanto alla tavola (`creature_ingame_shots.tscn`), poi un combattimento ciascuno (`creature_level_check.tscn`, parola `fight`).
5. **Difetti già noti** (`collaudo/difetti-verificati.md` nella cartella del progetto): si riprova ognuno e si segna corretto o ancora presente.

## Ordine del lavoro

1. **Preparazione:** versione di `main` scelta, import, autoverifica (`selfcheck`) e test unitari. Se l'autoverifica fallisce il giro non parte.
2. **Cloud, senza scheda grafica:** `gear`, `creatures`, `sentina`, poi le sette terre. Al massimo tre processi insieme, per la memoria (16 GB).
3. **Verifica:** critici, gravi e medi si controllano sul codice o con una prova, divisi tra 6 sotto-agenti, uno per gruppo di terre o argomento. I falsi allarmi correggono lo strumento.
4. **PC di Valerio:** Narrows, tavole, fluidità e lampi. Il consenso attuale vale per una sola notte di prova: per questo giro serve un suo nuovo sì. Le misure le lancia solo la sessione che gestisce il PC.
5. **Confronto con le tavole:** per ogni coppia si guardano forme, materiali, colori, luce e dettagli mancanti. Una differenza entra nell'elenco solo se si può indicare; il gusto resta a Valerio.
6. **Elenco unico:** si riuniscono i resoconti, si tolgono i doppioni e si consegna a Valerio con i primi lavori consigliati.

## Gravità

| Gravità | Significato |
| --- | --- |
| Critico | blocca il gioco o fa perdere Wren |
| Grave | chi gioca vede chiaramente che è rotto |
| Medio | si nota o dà fastidio |
| Lieve | piccolo, si corregge quando si passa di lì |

## Cosa resta fuori

Il combattimento contro un giocatore vero, l'equilibrio, il ritmo della storia, la scelta delle musiche e la bellezza delle inquadrature: servono occhi e mani di una persona. I dialoghi vengono aperti ma non letti fino in fondo. Settanta tavole non hanno un posto nel gioco: sono elencate con il motivo in `plates.json`, voce `missing`.

## Fatto quando

- ogni riga della prima tabella ha un resoconto della stessa versione di `main`;
- ogni critico e grave è stato verificato da qualcuno che non è lo strumento;
- l'elenco dice anche che cosa non è stato controllato;
- Valerio ha l'elenco e decide da dove ripartire.
