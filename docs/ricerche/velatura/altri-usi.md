# Dove altro può servire una rete nostra, e come migliorarla

Ricerca del 27/12/2026, chiesta da Valerio: "cerca in cosa altro può essere utile e vantaggiosa e come puoi migliorare la rete in modi
che non hai ancora provato, che non richiedano di affittare gpu".

**Punto di partenza, già scartato:** una rete più grande (33 mila numeri invece di 16 mila) non migliora. Quindi si cambia compito, dati o
frequenza, non la grandezza.

**Regola di misura:** nel cloud si misura quanto l'immagine è vicina a quella giusta. I millisecondi scritti qui sono stime
finché non arrivano dalla GTX 1660 Super.

## Classifica

| | Idea | Guadagno atteso | Costo | Prova più piccola |
|---|---|---|---|---|
| 1 | **Ricomporre l'immagine da un quarto dei colori.** I bordi restano interi, la rete decide zona per zona quanto fidarsi dei fotogrammi prima | Il più grande: in QHD circa l'80% del tempo cresce con i punti. Metà dei punti per lato ha tolto 4,7 ms su 17,0 nella gola di Eight Vales a 1080p | Stima 0,5-1 ms in QHD per la rete; zero per i soli numeri della formula | Passeggiate registrate nel cloud, confronto con l'immagine piena (fatta, sotto) |
| 2 | **Materiali più economici trovati da un programma.** Per ogni shader pesante si cerca fuori dal gioco quale lettura di texture si può togliere da lontano senza che si veda | Medio, da misurare per materiale. In gioco costa zero | Alcune ore di processore a materiale | Terreno delle Pianure: togliere una lettura alla volta da lontano e misurare quanto cambia l'immagine (fatta, sotto) |
| 3 | **Luce calcolata prima compressa.** Serve solo se la luce calcolata prima piace e va portata alle altre terre: oggi pesa 3,2 MB per ettaro | Memoria: obiettivo sotto 1 MB per ettaro. Nessun fps | Quasi zero in gioco se si comprime a numeri corti; una rete da leggere punto per punto costerebbe di più | Le due zone già calcolate, a 8 bit e con meno strati |
| 4 | **Velatura a fotogrammi alterni.** La rete lavora un fotogramma su due e l'altro riusa la risposta spostata | Dimezza il costo della sola rete | Un'immagine in più, meno di 1 MB | Solo se sul PC la rete supera 0,2 ms e l'effetto piace |
| 5 | **Modelli lontani ricavati dall'aspetto.** Un programma aggiusta forma e texture del modello leggero finché da lontano sembra quello ricco | Pochi triangoli in meno, meno salti quando cambia modello. Oggi i modelli lontani si ricavano già da quello ricco | Calcolo fuori dal gioco, lento senza scheda grafica | Una chioma grande, che è il punto ancora aperto |
| 6 | **Fotogrammi inventati** fra uno vero e l'altro | Sullo schermo più fluido, ma i comandi non rispondono prima | Alto: Godot non lo prevede. Intorno ai personaggi lascia aloni | Nessuna per ora: chi lo produce lo consiglia da 60 fps veri in su, cioè dove non ci serve |
| 7 | **Texture compresse da una rete** | Fino all'85% di memoria in meno | 0,5-2 ms su schede con unità dedicate, che la nostra non ha. Decomprimendo al caricamento la memoria video non cala | Nessuna: scartata per la nostra scheda |
| 8 | **Animazioni scelte da una rete** | Memoria, non fps: da 590 a 8,5 MB in un gioco con mezzo giga di movimenti | Serve un archivio grande di movimenti, che non abbiamo | Nessuna: le nostre animazioni sono poche e fatte a mano |

## Come migliorare la rete senza noleggiare nulla

| Strada | Provata? | Che cosa ne aspettiamo |
|---|---|---|
| Farle scegliere i numeri di una formula invece dei colori | Provata, sotto | Non può inventare macchie: al peggio sbaglia una dose. È la scelta anche di Arm, che ha scartato la rete che dipinge l'immagine |
| Darle memoria dei fotogrammi prima | Provata, sotto | È da lì che arriva il dettaglio che manca |
| Allenarla su sequenze intere e non su immagini singole | Provata, sotto | Impara a non tremolare |
| Numeri a 16 bit invece di 32 | No | La GTX 1660 Super ne fa il doppio nello stesso tempo. Si prova solo se il PC dice che la rete costa troppo |
| Farla lavorare solo dove serve (bordi, corpi in moto) | No | Il resto dello schermo usa la formula a numeri fissi |
| Imparare da una rete più grande | No | Utile solo se quella grande è molto più brava: qui non lo era |

## Prova della prima idea: imparare a ricomporre l'immagine

`SplitShading` (PR 661) c'era già: bordi a piena risoluzione, colori su un quarto dei punti, il resto dai fotogrammi prima. Era troppo
morbida. Abbiamo registrato 14 passeggiate di 18 fotogrammi nelle Pianure Vuote, con Wren che corre, una creatura che cammina, vento e
ore diverse, insieme all'immagine piena corrispondente. Undici servono a imparare, tre (borgo, prato, cerchio) solo a giudicare.

Errore medio su 255 nelle tre passeggiate mai usate per imparare (meno è meglio) e, fra parentesi, quanta nitidezza resta:

| Che cosa impara | Borgo | Prato fitto | Cerchio | Costo in gioco |
|---|---|---|---|---|
| Niente, i numeri scelti a mano | 3,93 (53%) | 4,34 (59%) | 2,36 (64%) | |
| **I sei numeri della formula** | 3,62 (60%) | 3,96 (66%) | 2,19 (69%) | **zero** |
| Rete minuscola, circa 70 moltiplicazioni a pixel | 3,51 (63%) | 3,80 (68%) | 2,09 (73%) | da misurare, stima 0,3-0,5 ms in QHD |
| Rete media, circa 450 moltiplicazioni a pixel | 3,39 (68%) | 3,79 (70%) | 2,00 (79%) | troppo per la nostra scheda, stima 1,5-2 ms |

- **Il guadagno grosso è gratis.** Due numeri mancavano del tutto alla formula: quanto vale un colore lontano da dove è stato calcolato (`centre`) e quanto è nitida la lettura del fotogramma prima (`crisp`: ogni rilettura sfocava un poco).
- **La rete aggiunge poco** sopra i numeri imparati: 3-5%. Anche la più grande non va oltre: manca il colore, non il ragionamento.
- **Seguire i corpi che si muovono non serve:** errore uguale con e senza (3,62 e 3,61 nel borgo). Si risparmia il calcolo dei movimenti, che FSR 2 invece deve pagare.

### Con più colori, contro FSR 2

Dentro Godot, stesso istante, camminando con Wren e una creatura. Errore medio su 255 sull'immagine finita, 960x540, contro l'immagine
disegnata a quattro volte i punti. "67%" vuol dire 67 punti ogni 100 per lato, cioè il 45% dei colori.

| | Colori calcolati | Borgo | Prato fitto | Cerchio di pietre |
|---|---|---|---|---|
| Oggi, bordi 4x | 100% | 4,2 (93%) | 5,4 (118%) | 3,0 (101%) |
| FSR 2 al 67% | 45% | 6,6 (80%) | 10,2 (82%) | 5,7 (99%) |
| Nostra al 50%, numeri di prima | 25% | 6,7 (49%) | 8,4 (51%) | 4,4 (60%) |
| **Nostra al 50%, numeri imparati** | 25% | 6,0 (62%) | 7,3 (69%) | 4,0 (71%) |
| **Nostra al 67%, numeri imparati** | 45% | **5,5** (64%) | **6,4** (74%) | **3,7** (74%) |

- **Più vicina al vero di FSR 2 in tutti e tre i luoghi**, a pari colori: 16% di errore in meno nel borgo, 37% nel prato, 35% alle pietre. Anche con la metà dei colori resta davanti.
- **FSR 2 sgrana** l'erba fitta e il bordo di Wren che corre. La nostra tiene i fili e i contorni, perché i bordi li disegna davvero.
- **La nostra è più morbida:** su pietre e terra FSR 2 è più nitido, e si vede. È il difetto da correggere.

[Ritagli a confronto](../../../production/qa/evidence/velatura/ricomporre.jpg).

**Che cosa non sappiamo ancora.** Se l'immagine tremola da un fotogramma all'altro: abbiamo giudicato tre scatti per luogo, non un filmato. E i millisecondi: i bordi 4x della nostra tecnica costano, e solo il PC dice se resta un guadagno. I numeri
al 67% sono quelli imparati al 50%: impararli apposta può dare qualcosa in più. Provata in una terra sola.

**Misura sul PC**, in QHD, quando Valerio non gioca:
`python tools/audit/gpu_cost_map.py --godot <godot> --land hollow_plains --views borgo_alto,arrivo,prato --size 2560x1440 --rounds 3 --only rebuild --out <cartella>`.
Dà millisecondi e memoria video di FSR 1, FSR 2 e tecnica nostra al 67% e al 50%, contro il disegno di oggi.

Prima misura sul PC (PR 888, 27/12, GTX 1660 Super, QHD, Cedar Deep), tecnica nostra al 50% con i numeri di prima: villaggio 25,53 → 19,23 ms,
torrente 18,51 → 12,90. Mancano la versione con i numeri imparati, il 67% e il confronto con FSR 2.

## Prova della seconda idea: togliere letture al terreno

**Che cosa legge oggi.** Colorando ogni punto secondo le letture di texture, il terreno delle Pianure ne fa in media da 7 a 11, anche
all'orizzonte: per ogni metro di suolo mescola i quattro angoli, due strati per angolo, due texture per strato.

**Come si prova.** `simplify.tscn` tiene aperta una terra, scrive il codice dei suoi shader e per ogni variante rifà le stesse immagini a tempo
fermo. Differenze su 255, a 960x540; le viste sono arrivo, borgo_alto, salita, strada.

| Variante | Differenza media | Punti che cambiano di più di 8 | Esito |
|---|---|---|---|
| Un solo angolo oltre 20 m | 0,02-0,13 | 0-0,33% | buona |
| Un solo angolo, da 10 a 30 m un po' alla volta | tabella sotto | tabella sotto | **scelta** |
| Un solo angolo dappertutto | 0,07-2,56 | fino al 7,5% | si vede: scartata |
| Un solo strato per angolo da 20 a 40 m | 0,02-2,55 | fino al 7,5% | cambia la tinta del borgo: scartata |
| Margine fra i due strati dimezzato da 20 a 40 m | 0-0,16 | 0-0,03% | **scelta** |
| Niente rilievo oltre 60 m | 0,02-0,57 | 0-0,01% | tinta un po' diversa dall'alto: tenuta da parte |
| Niente rilievo oltre 25 m | 0,02-0,85 | 0-0,03% | come sopra |
| Texture di dettaglio letta solo dove si vede, sotto 22 m | 0-0,04 | 0% | identica: **messa** |
| Case e tronchi senza filtro anisotropo | 0-0,17 | 0% | **non giudicabile nel cloud**: il disegno software applica male quel filtro |

**Nel gioco** (`TerrainQuality.only_seen_layers`): fino a 10 m il terreno è quello di prima; da 10 a 30 m il margine entro cui un angolo o uno
strato si legge scende da 0,70 a 0,01 per gli angoli e a 0,35 per gli strati. La texture di dettaglio non si legge più dove è già svanita.

**Controllo a QHD.** La finestra mostra il centro di un'immagine 2560x1440, con gli stessi punti.

| Vista | Letture per punto, prima e dopo | Differenza media | Punti che cambiano di più di 8 |
|---|---|---|---|
| Cedar Deep, villaggio_strada | 6,0 e 5,3 | 0,33 | 0,02% |
| Cedar Deep, villaggio_ritorno | 7,6 e 5,7 | 0,08 | 0,10% |
| Cedar Deep, sentiero | 9,8 e 4,9 | 0,16 | 0,63% |
| Cedar Deep, oggetti_santuario | 7,8 e 5,6 | 0,09 | 0,25% |
| Pianure, borgo_alto | almeno 13,7 e 4,4 | 0,61 | 1,39%, in parte ombre che si stavano ancora muovendo |
| Pianure, salita | 9,6 e 6,6 | 0,03 | 0,07% |
| Pianure, strada | 5,3 e 4,7 | 0,01 | 0,01% |
| Pianure, arrivo | 6,6 e 5,8 | 0,03 | 0% |

![Borgo prima e dopo, con le letture per punto](../../../production/qa/evidence/velatura/terreno.jpg)

A occhio, anche ingrandendo i riquadri peggiori, le due immagini sono uguali. Camminando non è stato misurato.

**Che cosa aspettarsi:** a dicembre togliere un terzo delle letture ha dato circa 1,2 ms alle Pianure sul PC. Il guadagno di adesso va misurato:
`python tools/audit/gpu_cost_map.py --godot <godot> --land hollow_plains --views borgo_alto,salita,arrivo --size 2560x1440 --rounds 3 --only ground --out <cartella>`.

## Prova della terza idea: luce calcolata prima a numeri corti

Con numeri a 8 bit invece di 16 la griglia passa da 3,3 a 1,6 MB per ettaro e la quota di cielo cambia in media di 0,001, contro un errore
totale di 0,07-0,09: non si vede. Comprimere a blocchi, come le texture, non conviene (errore 0,007). Per scendere sotto 1 MB
servono strati che seguono il suolo.

## Fonti

| Fonte | Che cosa ne abbiamo preso |
|---|---|
| [Arm, come funziona Neural Super Sampling](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/how-arm-neural-super-sampling-works) e [articolo tecnico](https://semiengineering.com/how-neural-super-sampling-works-architecture-training-and-inference/) | Rete che sceglie i numeri della ricostruzione e non i colori; allenamento su sequenze. 10 miliardi di operazioni a fotogramma: pensata per chip dedicati |
| [LCS](https://arxiv.org/html/2507.22873v1) | Ricostruzione con rete, 175 miliardi di moltiplicazioni: fuori portata |
| [WDSS](https://arxiv.org/pdf/2508.16024v2) | Ricostruire la luce senza le texture: idea buona, 141 ms su RTX 3050 portatile |
| [FSR 2, presentazione GDC 2022](https://gpuopen.com/gdc-presentations/2022/GDC_FidelityFX_Super_Resolution_2_0.pdf) | Fili sottili e limiti del metodo |
| [FSR 2 e fogliame](https://gpuopen.com/learn/fsr-2-1-unreal-engine-plugin-part1/) | Senza movimenti l'erba lascia scie. In Godot i movimenti ci sono |
| [Prova delle texture neurali NVIDIA](https://www.tomshardware.com/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent) | Memoria e millisecondi su RTX 40 e 50 |
| [GFFE](https://arxiv.org/abs/2406.18551) (Intel) e [FSR 3 su GTX 1060](https://pcgamer.com/nvidia-might-have-forgotten-the-venerable-gtx-1060-but-amds-new-frame-generation-tech-proves-theres-life-in-the-old-gpu-yet) | Fotogrammi inventati: consigliati da 60 fps in su, aloni intorno ai personaggi |
| [Learned Motion Matching](https://www.ubisoft.com/en-us/studio/laforge/news/6xXL85Q3bF2vEj76xmnmIu/introducing-learned-motion-matching) (Ubisoft) | Archivio di movimenti da 590 a 8,5 MB |
| [Neural Light Grid](https://advances.realtimerendering.com/s2024/content/Iwanicki/Advances_SIGGRAPH_2024_Neural_LightGrid.pdf) (Activision) | La rete lavora fuori dal gioco, in gioco si legge una texture |
| [Semplificazione automatica degli shader](https://research.nvidia.com/publication/2015-11_system-rapid-automatic-shader-level-detail) e [modelli semplificati dall'aspetto](https://research.nvidia.com/labs/rtr/publication/hasselgren2021diffmodeling/) (NVIDIA) | Cercare fuori dal gioco la versione più economica che appare uguale |

Sono pagine di chi produce le tecniche, articoli scientifici e due prove di giornalisti. Di GFFE e dei modelli semplificati abbiamo letto solo il riassunto.
