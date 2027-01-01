# Guida alle animazioni

Aggiornata al 30/12/2026. Vale per ogni mossa di Wren e, quando arriveranno, di personaggi e creature.

Le qualità richieste (peso, lettura, continuità, contatto, dettagli) sono in [REGOLE](../../docs/REGOLE.md) §1.7, le soglie generali in §1.8, i cinque passi in §3.15. Qui c'è **come si fa e come si misura**. Come è costruita ogni mossa esistente è nelle [schede delle tecniche](../../docs/tecniche/animazioni.md).

> **Dove si lavora.** Wren realistico, i suoi script (`tools/blender/wren/anima/`) e le schede delle mosse nuove sono nel ramo del gioco, `claude/project-thread-so3ybj`, non ancora in `main`. Il corpo precedente è archiviato: pose, prove e tavole si fanno solo con quello nuovo.

## 1. Quale metodo per quale mossa

Ogni mossa parte da un video vero dello stesso movimento (D-094). Il metodo di costruzione dipende da che cosa tocca il corpo e da quali catture esistono.

| La mossa | Metodo | Perché | Esempio riuscito |
| --- | --- | --- | --- |
| Si ripete e tocca solo il terreno | Movimento catturato, chiuso in ciclo, piedi ricostruiti sulla suola | La cattura porta ritmo e peso che a mano si perdono | Camminata, corsa |
| È un gesto singolo, e la cattura mostra **la stessa azione** | Movimento catturato, con tempi e contatti corretti | Il corpo è già coordinato | Salto |
| Tocca un oggetto o una parete in punti precisi | Pose chiave ricavate dal video, contatti fissi, curve fra le pose | La cattura non conosce il nostro muretto o la nostra presa | Scavalco, arrampicata, appiglio, spada nel fodero |
| La cattura disponibile mostra un'azione solo simile | Pose chiave da zero | Adattare un gesto diverso toglie coordinazione | Colpo pesante: la battuta di baseball adattata è stata scartata |
| Parte da una mossa e finisce in un'altra | Prime e ultime pose copiate dalle mosse vicine | Senza, il passo salta | Salto lungo, scavalco in corsa |

**Il video generato con l'IA non è un riferimento:** può inventare pesi e appoggi impossibili. Lo stesso vale per una posa immaginata senza ripresa.

## 2. Prima di animare: la scheda della mossa

Si compila prima di aprire Blender. Se una riga resta vuota, la mossa non parte.

| Voce | Che cosa si scrive | Esempio: scavalco |
| --- | --- | --- |
| Funzione | Che cosa permette al giocatore e che cosa deve capire chi guarda | Superare un muretto senza perdere la corsa |
| Ingresso e uscita | Da quali stati parte, in quali finisce, con quale piede | Dalla corsa alla corsa; stacca e atterra di sinistro |
| Misure del mondo | Altezze, distanze, velocità | Muretti da 0,35, 0,9 e 1,2 m, profondi fino a 0,6 m |
| Contatti | Quale parte tocca, dove, da quando a quando | Mano sinistra e piede destro sulla pietra |
| Tempi | Durata, istante dell'effetto, da quando si può interrompere | 0,67 s dallo stacco all'arrivo |
| Riferimento | Link al video, minuto, licenza, che cosa si è misurato | 24 scavalchi veri, [ricerca](../../docs/ricerche/) |
| Che cosa resta fuori | Limiti accettati | Muretti più profondi di 0,6 m |

**Il video è adatto se** mostra la figura intera e i contatti, ha la camera ferma, un'azione completa e un attrezzo di peso simile. Meglio due viste, di lato e di fronte. Con licenza libera si scarica senza chiedere il permesso (D-106, [classi di licenza](guida-riferimenti-reali.md)); negli altri casi si studia dal link. Fonti, licenze e misure si salvano in `docs/ricerche/<tema>/README.md`.

**Licenza.** Un video si può studiare anche se non si può distribuire: in quel caso i fotogrammi non entrano nel repository pubblico. Un movimento catturato entra nel gioco solo con una licenza che lo permette, scritta in `docs/third-party/`. Se la licenza non è dichiarata, vale come vietata.

## 3. Dalle pose alla clip

Ogni passaggio ha un'uscita da controllare. Non si va avanti con un difetto aperto: un ginocchio sbagliato nella posa resta sbagliato in ogni fotogramma.

1. **Scheletro.** Si provano gli estremi richiesti dalla mossa (ginocchio, anca, spalla, polso) prima delle pose. *Passa se* pelle e vestiti non collassano. Se cedono si corregge il modello, non la posa.
2. **Pose chiave.** Da 4 a 7: partenza, preparazione, contatto, seguito, recupero, più quelle che spiegano un cambio d'appoggio. Si decide prima dove sta il peso (bacino e piede che regge), poi busto, mani e testa. *Passa se* la tavola con il fotogramma vero accanto regge il confronto e gli angoli stanno nei limiti del §4, con ogni giuntura piegata guardata da vicino, in grigio e vestita. **Valerio approva le pose ferme** (D-091).
3. **Movimento grezzo.** Le parti non partono insieme: nel colpo pesante si muove il bacino, poi petto, mani e lama. I contatti restano agganciati al loro punto finché reggono peso. *Passa se* i tempi seguono il riferimento e il baricentro non salta.
4. **Rifinitura.** In ordine: contatti, archi di mani e bacino, vestiti e capelli in ritardo, dita, occhi. Le dita hanno pieghe diverse in ogni nocca: tutte uguali danno l'effetto "paletta". *Passa se* supera i controlli del §4.
5. **Nel gioco.** Transizioni, percorso, suono, effetto. *Passa se* supera il §5.

**Il gioco deve seguire la clip.** Per le mosse che spostano Wren lo script salva anche i metri percorsi a ogni fotogramma (`*_moto.json`). Se il gioco usa una velocità propria, i piedi scivolano anche con una clip perfetta.

**Quando i tempi di gioco e quelli veri non coincidono** si accorcia prima la preparazione, poi il recupero; il tratto fra contatto e massimo sforzo si tocca per ultimo, perché è lì che si legge il peso. Il taglio si dichiara nella scheda.

## 4. Controlli sulla clip

"Fotogramma" qui è 1/60 di secondo. Le righe con **(p)** sono soglie proposte, ricavate dai valori ottenuti sulle mosse già approvate: si confermano o si correggono con le prossime.

| Controllo | Come si misura | Passa se | Valori già ottenuti |
| --- | --- | --- | --- |
| Pose fedeli al video | Angoli di ginocchia, anche, busto e gomiti negli stessi istanti | Entro 10° (§1.8), solo dove l'arto è parallelo all'immagine | |
| Tempi fedeli | Istanti di stacco, contatto e arrivo | Entro 2 fotogrammi **del video** (§1.8), cioè 0,07 s a 30 fps | |
| Nessuno scatto | Rotazione massima di un osso fra due fotogrammi, dita escluse | Fino a 15° **(p)**; oltre, si guarda rallentato e si motiva | Arrampicata 13°, appiglio 10°, colpo pesante 5,5° |
| Piede che regge | Spostamento dell'avampiede mentre porta peso | Meno di 2 cm in tutto l'appoggio (§1.8) | 1-2 mm nei salti |
| Suola e terreno | Punto più basso della suola | Non entra oltre 1 cm **(p)**, non resta sospesa | 1 mm in camminata, 9 mm in discesa dalle scale |
| Mano sulla presa | Distanza fra palmo o dita e superficie | Fino a 2 cm mentre regge **(p)** | 0 mm in arrampicata, fino a 16 nello scavalco |
| Corpo e vestiti | Mani, avambracci e lama dentro corpo o abiti | Fino a 5 mm **(p)** | 2-5 mm |
| Limiti delle giunture | `angoli_gambe.py` per le gambe, lo script della mossa per i polsi | Ginocchio fino a 144°, polso fino a 75° **(p)** | Ginocchio 129-141°, polso 57-75° |
| Ciclo | Ultimo fotogramma contro il primo | Posa e velocità continue, giunta invisibile in dieci ripetizioni | |

**Attenzione a tre errori di misura**

- **Una sola camera non misura la profondità.** Nelle nostre prove la stima degli arti sbaglia da 8° a 26°. Un arto che punta verso la camera si giudica a occhio, non con la soglia dei 10°.
- **Il ritmo si rovina nella conversione.** Un video a 24 fps portato a 30 ripete fotogrammi e il movimento pulsa: si usano solo i fotogrammi veri.
- **Un controllo automatico può sbagliare.** `keyframe-coach` segnala piedi e giunte, ma dà falsi allarmi noti. Un valore fuori soglia si guarda, non si corregge alla cieca; un valore non misurabile si scrive "non misurato", non "superato".

## 5. Controlli nel gioco

Si fanno con Wren realistico, camera e luce del gioco, comandi in mano.

| Controllo | Come | Passa se |
| --- | --- | --- |
| Risposta | Si preme il comando da fermo, in corsa e durante un'altra mossa | Il corpo comincia a muoversi subito; un ritardo voluto, come estrarre la spada prima di colpire, è dichiarato |
| Transizioni | Ogni ingresso e uscita previsti dalla scheda | Dissolvenza fra 0,1 s (colpi) e 0,25 s (arrampicata), nessun salto di posa |
| Interruzione | Si interrompe a metà, si viene colpiti, si cade | Nessuna posa bloccata, oggetto o arma al loro posto |
| Attacco leggibile | Video alla distanza di gioco, anche di spalle, senza effetti | Chi non conosce la mossa indica preparazione, colpo e recupero |
| Contatto | Istante in cui lama, mano o piede toccano, contro l'istante dell'effetto | Danno, suono e reazione entro 1 fotogramma dal contatto **(p)** |
| Terreno vero | Piano, scale, rampa, bordo | Piedi appoggiati, nessun passaggio nella geometria |
| Aiuti visivi | Scia, scossa e pausa d'impatto accesi e poi spenti | Il colpo funziona anche senza; con gli effetti non si copre la posa |

La **scia della lama** è un aiuto realistico: segue il filo, dura poco e si vede solo nel tratto veloce, senza bordo disegnato (D-078).

**Test automatici.** `test_real_wren.gd`, `test_animation_smoothness.gd` e `test_foot_planter.gd`, in `tests/`. Il secondo accetta fino a 100° fra due fotogrammi: ferma solo i guasti gravi e non dimostra che una mossa è fluida. Alcune prove misurano ancora il vecchio corpo e sono rosse nel ramo del gioco: si adattano, non si disattivano.

## 6. Consegna

1. **Tavola:** fotogrammi veri accanto alle pose di Wren. Resta privata se la licenza del video non permette di pubblicarla.
2. **Video in Godot:** da vicino, alla distanza di gioco e rallentato, con prima e dopo se la mossa esisteva. Si scrive in che programma è fatto e a quale risoluzione.
3. **Numeri:** la tabella del §4 compilata, comprese le voci non misurate.
4. **Documenti:** scheda della tecnica, [pagina di Wren](../../docs/stato/wren.md) ed eventuali errori.

Il parere di Valerio vale per ciò che ha visto: un'approvazione su una posa o in Blender non copre la mossa nel gioco.

## 7. Che cosa abbiamo imparato

| Difetto visto | Causa | Che cosa fare |
| --- | --- | --- |
| Scavalco respinto due volte | Pose immaginate, senza riprese | Partire dalle riprese: la prima versione fatta così è stata approvata |
| Gambe deformi nello scavalco | Il lato del ginocchio si ribaltava oltre un certo angolo | Misurare ogni giuntura e confrontarla con i limiti umani prima di mostrare la posa |
| Colpo senza peso | Mani e lama guidate sopra un corpo che faceva altro | Costruire dal bacino verso la lama |
| Salto lungo irreale | La spinta del gioco teneva in aria 0,91 s | Correggere prima la fisica, poi la posa: 0,58 s di volo sono credibili |
| Capriola che sembra una caduta | Gambe distese e bacino a terra, poi in piedi in meno di 5 fotogrammi | Talloni raccolti e risalita che continua il rotolamento |
| Mani "a paletta" | La cattura non contiene le dita | Dita e palmi sempre rifiniti a parte |
| Wren fermo sembra un manichino | Posa immobile | Respiro e cambi di peso, un gesto ogni tanto, interrotto da qualsiasi comando |
