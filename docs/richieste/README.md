# Registro delle richieste

<!-- Pagina generata: modifica registro.yaml, poi `python3 tools/registro/registro.py genera`. -->

Cosa ha chiesto Valerio, a che punto è e con quale prova. **Fatto** lo dichiara chi ha lavorato, con una prova. **Verificato** lo dà solo Valerio. Le righe non si cancellano mai.

Per cercare e filtrare c'è la [pagina del registro](https://claude.ai/artifact/G9RAg2FoVa8LJRdseCoo9P): chi aggiorna il registro ripubblica lì il file scritto da `genera --html`.

Per orientarsi fra fasi, cancelli e obiettivi c'è la [mappa cliccabile del piano](https://claude.ai/artifact/UVRgPtNcTmV3uTomhgJ76S): si ripubblica allo stesso modo con `genera --mappa`; fasi e corsie stanno in `piano.yaml`.

Le PR elencate sono il lavoro collegato, non la prova che la richiesta sia chiusa.

## In corso (2)

| Codice | Cosa | Fatto quando | Collegamenti |
| --- | --- | --- | --- |
| R-016 | [Tracciare richieste, lavoro fatto e lavoro in corso](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Ogni richiesta ha una riga con condizione, stato e prova<br>Uno script rifiuta le righe incomplete<br>Valerio lo trova comodo da usare |  |
| R-017 | [Piano per il primo scenario](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj)<br>Scritto, rivisto il 27/12/2026 dopo i commenti di Valerio. Manca la sua approvazione finale. | Piano scritto con fasi, agenti, modelli e crediti<br>Valerio lo approva | [prova 1](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9) |

## Fatto, da verificare (2)

| Codice | Cosa | Fatto quando | Collegamenti |
| --- | --- | --- | --- |
| R-018 | [Fermare o no i test sul PC](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj)<br>Risposta: no, i test continuano. Servono come base di confronto. | Risposta motivata | [prova 1](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) |
| R-025 | [Mappa cliccabile del piano](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi) | Fasi, cancelli, corsie e obiettivi si aprono con un tocco<br>La mappa si genera dal registro, quindi mostra lo stato vero | [PR 887](https://github.com/Vale-P-95/GameStudio/pull/887), [prova 1](https://claude.ai/artifact/UVRgPtNcTmV3uTomhgJ76S) |

## Chiesto, da approvare (22)

| Codice | Cosa | Fatto quando | Collegamenti |
| --- | --- | --- | --- |
| R-001 | [Ambiente fluido, dettagliato e realistico](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Dalle 12 viste fisse si riconosce subito dove guardare<br>Nel confronto alla cieca le viste sono giudicate dello stesso mondo delle tavole |  |
| R-002 | [Cielo, luce e acqua](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Nessun bordo netto fra acqua e terra nelle viste fisse<br>Nessun riflesso a blocchi<br>Luce convincente all'alba, a mezzogiorno, al tramonto e di notte | [PR 865](https://github.com/Vale-P-95/GameStudio/pull/865), [PR 864](https://github.com/Vale-P-95/GameStudio/pull/864) |
| R-003 | [Flora varia](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Nessuna sagoma ripetuta due volte vicina nella stessa vista<br>Nessuna specie supera il 35% degli alberi | [PR 871](https://github.com/Vale-P-95/GameStudio/pull/871), [PR 788](https://github.com/Vale-P-95/GameStudio/pull/788) |
| R-004 | [Ogni oggetto ha un motivo](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Zero oggetti senza motivo nell'elenco degli oggetti posati |  |
| R-005 | [Ingressi liberi](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Wren entra ed esce da ogni porta e scala con 1,2 m liberi in larghezza e 2 m davanti<br>Il controllo gira a ogni modifica |  |
| R-006 | [Suono legato al luogo](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Il 100% delle superfici calpestabili ha il suono giusto<br>Valerio ha approvato a orecchio passi e ambiente |  |
| R-007 | [Interni più grandi e ordinati](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj)<br>Deciso da Valerio il 27/12/2026: +70% di superficie, da 47 a 80 m² in media. La PR 876 ha ridotto gli oggetti sparsi. | Superficie delle stanze +70%, esterni cresciuti con loro<br>Almeno il 55% del pavimento libero e passaggi larghi almeno 1,5 m<br>La telecamera non tocca muri o soffitto nel giro di prova | [PR 876](https://github.com/Vale-P-95/GameStudio/pull/876) |
| R-008 | [Superfici con volume](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Censimento con voto da 1 a 5 di ogni superficie<br>Nessuna superficie sotto il 4 lungo i percorsi | [PR 866](https://github.com/Vale-P-95/GameStudio/pull/866), [PR 863](https://github.com/Vale-P-95/GameStudio/pull/863) |
| R-009 | [Erba che non spunta](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj)<br>La PR 881 toglie gli scatti ma non questo effetto. | Su tre percorsi, camminando e correndo, il controllo automatico non trova comparse entro 35 m<br>Valerio non le nota giocando | [PR 788](https://github.com/Vale-P-95/GameStudio/pull/788) |
| R-010 | [Porte e finestre varie](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Due case vicine non hanno la stessa coppia porta-finestra<br>Nessun vetro a tinta unita, di giorno e di notte | [PR 867](https://github.com/Vale-P-95/GameStudio/pull/867) |
| R-011 | [Rilievo plausibile](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Ogni 60-80 m di percorso un cambio di almeno 3 m o una vista nuova<br>L'acqua scorre sempre verso il basso<br>Le creature aggirano gli ostacoli |  |
| R-012 | [Verifica ricorrente dei difetti](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Nessun difetto grave aperto a un cancello<br>Nessun difetto già corretto che ritorna |  |
| R-013 | [Tester automatici veloci](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Giro lampo sotto i 2 minuti, giro di The Narrows sotto i 10<br>Ritrovano i difetti inseriti apposta |  |
| R-014 | [Wren: stile, tavole e modello 3D](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj)<br>Valerio, 27/12/2026: il risultato finale deve essere fedele alle tavole. | Stile, vestito e spada scelti da Valerio<br>Otto tavole definitive approvate<br>Modello in Godot sovrapponibile alle tavole, vista per vista, con le soglie scritte prima |  |
| R-015 | [Wren: scheletro e animazioni](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Il piede a terra scivola meno di 2 cm<br>Braccia e gambe tengono almeno il 90% del volume nelle pose estreme<br>La ripresa in Godot coincide con quella di Blender<br>Valerio approva il video rallentato da quattro lati |  |
| R-019 | [Partire da The Narrows, il porto, con viaggio in barca o via terra](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9#comment-115bb21f-9539)<br>Angolo campione portato da 60 × 60 a 100 × 100 metri su sua richiesta (commento e9d5a21a-87d0). | The Narrows supera i cinque cancelli del piano<br>Si parte e si torna in barca e via terra senza perdere salvataggio, oggetti o posizione |  |
| R-020 | [Una spada originale come arma di base](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9#comment-738d7e66-794d)<br>Sostituisce la pertica da barcaiolo proposta da Claude. | Valerio sceglie la sagoma fra quattro bozze<br>Valerio approva la tavola definitiva<br>La spada è in mano a Wren nel gioco, con colpo leggero e pesante |  |
| R-021 | [Miglior metodo possibile per le animazioni](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9#comment-a40d9291-9110)<br>Metodo scritto nella scheda Wren del piano: movimento umano vero come base, rifinitura a mano, prova in gioco. Completa la R-015. | Metodo scritto e approvato da Valerio<br>La camminata di Wren passa tutti gli otto passi |  |
| R-022 | [Ottimizzare come uno studio e inventare tecniche nuove per Godot](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9#comment-ebbb4262-0c68)<br>Elenco e ordine delle tecniche nel piano, voce O-01. | The Narrows sotto i 16,7 ms in QHD sul PC di Valerio, con Wren in scena<br>Ogni tecnica nuova ha una misura e una scheda in docs/TECNICHE.md |  |
| R-023 | [Creature da parte, solo ambiente e protagonista](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9#comment-395c3540-c40b)<br>I colpi di Wren si provano su un manichino. | Nessun lavoro sulle creature finché Valerio non le riprende |  |
| R-024 | [Decidere prima lo stile grafico e i concept, senza trama](https://claude.ai/artifact/Nagx3b5YaxvkGYvA4bfzT9#comment-90816e05-370e)<br>È il cancello 0 del piano. Il 27/12/2026 Valerio chiede di scegliere insieme gli stili da provare, descritti con esempi da altri giochi (commento 8b43599c-5144). Il 27/12/2026 sceglie una via di mezzo tra Dishonored 2 e Hogwarts Legacy e chiede altri riferimenti: proposti The Witcher 3, Clair Obscur, A Plague Tale: Requiem, Ghost of Yōtei e GreedFall: The Dying World. | Valerio sceglie quali stili provare, prima di generare immagini<br>Valerio sceglie lo stile grafico fra le prove<br>Valerio approva i concept di molo, case, stanza e scogliera<br>Valerio approva i concept di Wren, vestito e spada |  |
| R-026 | [Terza persona come Hogwarts Legacy](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi)<br>Il gioco è già in terza persona, con telecamera centrata a 5 m. Cambiano distanza, posizione di Wren nel quadro e peso del movimento. Dettagli nella scheda Wren del piano. | Valerio prova tre distanze di telecamera nello stesso percorso e ne sceglie una<br>La telecamera ha un comportamento proprio all'aperto, in corsa, in combattimento, nelle stanze e sulle scale<br>Nessun muro o mobile copre Wren per più di mezzo secondo nel percorso di prova<br>Partenze, arresti, giri e passi di lato hanno un'animazione propria |  |

## Proposto da Claude (11)

| Codice | Cosa | Fatto quando | Collegamenti |
| --- | --- | --- | --- |
| O-01 | [Budget di millisecondi e memoria per corsia](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Ogni PR dichiara costo prima e dopo<br>Nessuna unione oltre il tetto della corsia |  |
| O-02 | [Angolo campione di 100 x 100 m](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Valerio lo indica come livello da estendere |  |
| O-03 | [Punti di riferimento e orientamento senza segnalini](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Da ogni incrocio si vede almeno un punto di riferimento |  |
| O-04 | [Dieci minuti piacevoli da esplorare](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Arrivo, salita, vista e scoperta percorribili senza interruzioni |  |
| O-05 | [Sensazione dei comandi e telecamera](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Valerio approva risposta, peso e impatto nella prova guidata |  |
| O-06 | [Vita del villaggio](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Ogni abitante ha un mestiere, un orario e una reazione a Wren |  |
| O-07 | [Foto prima e dopo da 12 punti fissi](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Le 12 foto si rifanno con un comando, a ogni cancello |  |
| O-08 | [Nitidezza uniforme e kit di pezzi modulari](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Densità delle texture uniforme lungo i percorsi |  |
| O-09 | [Opzioni di comandi, testi, contrasto e grafica](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Ogni opzione funziona e resta salvata |  |
| O-10 | [Salvataggio provato in ogni punto della terra](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Salvataggio e ripresa riusciti in tutti i luoghi della terra |  |
| O-11 | [Prova guidata di 10 minuti a ogni cancello](https://claude.ai/code/project/chan_0198PpwULuu1nc9PSBFN4Wxi?thread=cmsg_0198PpwULuu1nc9PSBFN4WxiTAnbveEkkFxuqJ4FhPU6Bj) | Stesse domande a ogni cancello, risposte conservate |  |
