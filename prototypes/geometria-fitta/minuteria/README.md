# Minuteria: sassi, foglie, rametti e piantine di geometria vera vicino alla camera

PROTOTYPE - NOT FOR PRODUCTION. Godot 4.7.2, Forward+.

**Ipotesi.** Entro 25-30 m il terreno può essere coperto di cose minute con forma vera, decise ogni fotogramma dalla
scheda grafica, senza salvare posizioni e senza comparse visibili.
**Stato.** Funziona sulla scena di prova e sulle Hollow Plains vere (`gioco/`), su Vulkan software. **Nessun tempo misurato**: serve la 1660 Super.
Immagini in `confronto.jpg` (il manichino è un segnaposto; tronchi, muro e luce sono solo scenografia).

## Provare
Aprire la cartella con Godot e avviare. Tasti: M accende e spegne, V tutto a taglia piena, C ombra di contatto, 1-3 viste, frecce cammino.
Prove: `godot --path . --import`, poi `godot --path . --resolution 2560x1440 -- prove=<nome> cartella=<dir>`, con nome fra
`foto`, `conti spazio=8`, `cammino spazio=4`, `nati`, `mossa`, `scambi`, `stesso`, `mappe`, `catalogo`. Dopo aver toccato un `.glsl` rifare `--import`:
altrimenti gira quello vecchio, senza avvisi. **Se cambia solo un `.glslinc`, `--import` non basta**: cancellare prima
`.godot/imported/*.glsl-*` (per il gioco lo fa `porta.sh`). Altre prove: `palo`, `ricariche`, `finestra`. `spazio` moltiplica i posti nelle liste.

## Come funziona
1. **Deposito** (`deposito.glsl`, una volta per finestra di terreno): foglie e ghiaia scorrono fra texel vicini, massa conservata,
   e si fermano in conche, solchi, bordi e piedi dei muri.
2. **Riquadri** (`riquadri.glsl`): per ogni genere (10 qui, 13 nel gioco), i quadrati di 8x8 celle in vista (inquadratura e profondità del fotogramma prima).
3. **Semina** (`semina.glsl`): cella + genere danno un numero casuale fisso, da cui posto, taglia (legge di potenza), forma, giacitura.
   La ghiaia si raccoglie in lingue nei solchi e ai bordi; un sasso grande, mezzo interrato, spinge fuori ciò che ha sotto e lo
   addensa attorno a sé; corteccia e rami vicino ai tronchi; trifoglio e fili corti insieme.
4. **Nascita**: ogni cosa ha una distanza sua, nasce larga 1,5 px e cresce per il 45 % del cammino. Più in là il terreno
   dipinge macchie della stessa taglia e colore, e sotto i due pixel il colore medio.
5. **Forme** (`forme/`): 22 sassi, zolle e cortecce, 24 foglie, 8 rametti, 10 ciuffi, tutte da formule. Ogni maglia si piega nella successiva prima dello scambio.
6. **Ombra di contatto** (`ombra_contatto.glsl`): mappa di 12 m a 1,2 cm, le coperture si sommano come logaritmi.

## Collegarlo al gioco
Nodo `Minuteria` (`calcolo/minuteria.gd`). Nell'ispettore: `altezza` (RF, un texel per vertice), `maschera` (RGBA8: sentiero, erba,
chioma, distanza libera / 2 m), `angolo`, `passo`, `sole`, `ambiente`, `tavolozza` (`TavolozzaSuolo`, i colori in comune col terreno).
Oppure `prepara(...)` da codice; `aggiorna(altezza, maschera, angolo)` sposta la finestra e le cose restano dove sono.
`TerrenoMinuteria.cuoci(terreno, angolo, lato, passo)` fa le due mappe da un Terrain3D (quote ai vertici, come `src/levels/ground_height.gd`;
numeri delle texture per sentiero ed erba; alberi e ostacoli come dischi). Il materiale del terreno deve leggere `open_sky` (cielo aperto),
`litter_map` (deposito) e la globale `contact_window`: vedi `scena/terreno.gdshader`. Va dichiarata in `project.godot`.
Una lista per camera: con due viewport vince l'ultimo.

## Numeri della scena di prova (2560x1440, fov 65)
Prima tabella rifatta con i file attuali; anelli, cammino, memoria e scambi sono della versione precedente (conteggi entro il 2 %).
| Vista | Istanze | Triangoli | Ombra, per cascata | Senza profondità | Senza profondità né inquadratura | Tutto a taglia piena |
|---|---|---|---|---|---|---|
| terza persona | 76.420 | 550 mila | 134 mila | 653 mila | 2,29 M | 1,34 M |
| altezza occhi | 75.763 | 552 mila | 147 mila | 692 mila | 2,48 M | 1,35 M |
| a 50 cm | 42.057 | 466 mila | 184 mila | 828 mila | 2,81 M | 1,49 M |

| Istanze / triangoli per anello | 0-3 m | 3-6 m | 6-12 m | 12-20 m | oltre 20 m |
|---|---|---|---|---|---|
| terza persona | 271 / 1 mila | 19.497 / 182 mila | 24.662 / 231 mila | 19.774 / 83 mila | 11.681 / 48 mila |
| altezza occhi | 7.084 / 49 mila | 20.720 / 187 mila | 23.059 / 210 mila | 16.913 / 71 mila | 7.503 / 31 mila |
| a 50 cm | 12.839 / 205 mila | 15.447 / 155 mila | 7.321 / 72 mila | 3.826 / 17 mila | 1.683 / 7 mila |

- **Risparmi.** L'inquadratura toglie il 70-72 % dei triangoli; la profondità un altro 16 % (terza persona), 20 % (occhi), 45 % (a 50 cm).
- **Prepass.** I triangoli si contano una volta: il motore li ridisegna nel prepass di profondità, e per intero in ogni cascata d'ombra che tocca la scatola.
- **Lavoro.** 24 dispatch più la piramide di profondità; 14 disegni indiretti per passata, 4 per cascata.
- **Memoria.** 34 MB: liste 24,4, mappa di contatto 5,2, mappe del terreno 3,1, forme e riquadri 1,4. La piramide di profondità del prototipo
  ne aggiunge circa 44 a 1440p: il gioco ne ha già una (`src/rendering/far_depth.gd`) e va condivisa.
- **Cammino, dalle liste** (40 fotogrammi da 5 cm, 1440p): 700-860 nati per fotogramma, il più largo **1,53 px**; crescita massima **0,83 px per fotogramma**; spariti in vista: **0**.
- **Cammino, dalle immagini** (720p, contro tutto a taglia piena, 0-255): differenza media 0,80-0,90; fra un fotogramma e il successivo cambia al più di
  **0,022**, quindi nessuno scalino. Il blocco 8x8 peggiore differisce di 19-26 e varia di 10-18 a fotogramma: sono cose minute che si spostano, ma questa
  misura da sola non esclude un tremolio locale.
- **Profondità del fotogramma prima.** A camera ferma 0 differenze; primo fotogramma dopo uno scatto di 25 cm e 4 gradi: media 0,008, blocco peggiore 2,3.
- **Scambi di maglia** (blocco 8x8 peggiore, piegata contro successiva; fra parentesi senza piega): sassi 10 (57), foglie 25 (108), rametti 5 (57), ciuffi 18 (104).
- Il cammino a immagini precede di poco il passaggio alle maglie d'ombra più grosse: non rifatto.
- **Determinismo.** Tornando sul posto e dopo `aggiorna` con le stesse mappe l'immagine è identica (differenza 0).

## Ombre
Due liste: una per la camera, una sola per il sole, scelta con la sfera allungata lungo la luce fino a terra, così chi è fuori campo ma
getta ombra dentro resta. Proiettano solo le cose larghe almeno 13 px (piene a 26), con maglie più grosse; ghiaia e ghiaino mai: per loro c'è l'ombra di contatto.

## Limiti
- Nessun millisecondo misurato, nessuna prova con TAA o FSR, né con lampade e SDFGI. Senza antialiasing temporale i fili lontani sfarfallano.
- `TerrenoMinuteria.cuoci` (ostacoli come dischi) è provato solo con un sostituto di Terrain3D: sul gioco vero è superato da `gioco/terreno_vero.gd`.
- Le cose non si piegano al passaggio e non hanno collisioni.
- All'uscita il motore segnala 2 texture non liberate; causa non trovata.

## Correzioni provate
| Difetto | Prima | Ora |
|---|---|---|
| Paletto a 1,2 m, occhio di lato 10 cm a fotogramma: pixel sbagliati in 8 passi (720p) | 2.636 | **0** (anche a 1440p), e in moto si scartano ancora 5-10 mila cose |
| Finestra spostata di 2 m: cose entro 12 m mosse o sparite | 617 su 37.759 | **0** su 37.697 |
| 4 cicli carica e libera: effetti rimasti sul compositor | 5 | **1**, zero fuori dall'albero |
| Nodo tolto e rimesso | immagine diversa ed errori | identica (differenza 0) |

- **Profondità** (`vicino.glsl`, `hidden`): il margine cresce con lo spostamento dell'occhio e con 1/d dell'oggetto coprente più vicino, letto in riquadri 32x32.
- **Sfera**: limiti esatti in schermo anche fuori asse (tangenti, non raggio/distanza). Provati solo tramite il paletto.
- **Rumore del deposito** in coordinate mondo; texture RGBA8 con formati condivisibili; aloni a metà raggio e forza, spostati via dal sole.
- **Paglia e steli** oltre 5 m: meno, più grandi, meno saturi.

## Sul gioco vero: `gioco/` (Hollow Plains)
Coppie a pari camera e ritagli 1:1 in `gioco/prima-dopo.jpg`. Provare: `gioco/porta.sh <copia del gioco>`, `godot --path <copia> --import`, poi
`hook=res://minuteria/gioco/minuteria_piane.gd` nel fotografo di viste, oppure `MinuteriaPiane.stendi(world, posizione)` e `accendi(world, false)`.
- **Letti e cumuli** (`letti_piane.glsl`): distanza con segno dal bordo strada, mezza larghezza (striscia centrale), spazio libero e rumore di mondo danno
  un'altezza di cumulo fino a 22 cm. La crosta è una maglia sollevata su quella quota; sopra, sassi da 3 a 25 cm accavallati e mezzi interrati.
  Le piste battute restano pulite. Stessa idea per le foglie contro radici e muri. `HEAP` è scritto in **due** file (`regole_piane.glslinc`, `sassi_piane.gdshader`): uguali.
- **Ombra del sole dei sassi**: la mappa d'ombra del motore (texel di 2 cm, sfocata) la perde. Si calcola l'ellisse esatta a terra di ogni sasso
  e la si scrive nella mappa di contatto (1280², 1,5 cm); i sassi ricevono quella dei vicini, mai la propria.
- **Steli secchi e spighe** al bordo dell'erba; ghiaia, foglie, paglia e rametti come prima.
- **Dove si può posare** (`terreno_vero.gd`, `mappe.glsl`): viste ortografiche dall'alto su 80 m; facce davanti meno facce dietro dicono se un punto è dentro un solido.
- **Finestra** ogni 3 m, tutta su scheda grafica, senza riletture. Due finestre: una si vede, l'altra si riempie a pezzi, poi scambio.

| Vista | Istanze 1080p | Triangoli 1080p | Istanze 1440p | Triangoli 1440p | Ombra per cascata 1440p |
|---|---|---|---|---|---|
| strada | 20.074 | 146 mila | 22.123 | 200 mila | 21 mila |
| suolo | 26.656 | 223 mila | 29.402 | 307 mila | 26 mila |
| cerchio | 17.840 | 155 mila | 19.290 | 211 mila | 34 mila |
| tronco | 8.505 | 112 mila | 8.585 | 144 mila | 7 mila |
| piazza | 3.309 | 17 mila | 3.679 | 23 mila | 2 mila |

- **Memoria:** 98 MB: due finestre da 30,5, contatto 19,7, liste 16,1, forme e riquadri 1,6; più le texture provvisorie durante la cottura.
- **Cottura:** 91 fotogrammi. Il più caro: 1,7 ms di CPU qui (accensione delle viste dall'alto); per la scheda grafica 12 giri di deposito su 640²,
  oppure una fascia di distanza (circa 28 milioni di letture), oppure una vista del terreno 1024².
- **Cammino con scambio** (20 passi da 10 cm, 1080p, scambio al passo 13): 337-396 nati a passo, il più largo 1,6 px; allo scambio 389 e 1,53 px, come gli altri.
  Stessa camera, finestra vecchia contro nuova: 265 pixel su 2 milioni cambiano più di 8 su 255, nessuno più di 22.

**Prova sul PC.** `godot --path <copia> --resolution 2560x1440 res://minuteria/gioco/prova_pc.tscn -- C:/percorso/prova.json`: tre volte spento e acceso su strada,
tronco e suolo, poi 20 m di corsa con Wren. Scrive ms della scheda (mediana, p99, peggiore), picchi dei fotogrammi, scambi, memoria video.
Provata qui con `fretta` (pochi fotogrammi): gira fino al JSON, disegna a 2560x1440, 190 MB di memoria video in più. I tempi di qui non valgono nulla, e in `fretta`
la corsa si ferma a 10 m senza scambio: lo scambio è provato nel cammino sopra.

**Che cosa resta debole.**
- I cumuli non hanno collisione: chi ci cammina affonda fino allo stinco (si vede in `cerchio`). Va sommata la quota del cumulo a quella dei piedi, o tenuti bassi dove si passa.
- La piazza cambia appena, per scelta. I cumuli piccoli al centro strada restano un po' uguali fra loro.
- L'erba del gioco attraversa i cumuli.

**Non provato.** Millisecondi; `GroundRelief` acceso; TAA; acqua e ponti; altre terre; corsa a cavallo o veloce (una finestra vuole 91 fotogrammi).
Il suolo sotto tetti e tende segue la regola del solido chiuso: tende o maglie aperte tengono libero il suolo sotto di loro anche quando non serve.
