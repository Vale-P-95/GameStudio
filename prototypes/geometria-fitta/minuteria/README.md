# Minuteria: sassi, foglie, rametti e piantine di geometria vera vicino alla camera

PROTOTYPE - NOT FOR PRODUCTION. Godot 4.7.2, Forward+.

**Ipotesi.** Entro 25-30 m il terreno può essere coperto di cose minute con forma vera, decise ogni fotogramma dalla
scheda grafica, senza salvare posizioni e senza comparse visibili.
**Stato.** Funziona sulla scena di prova, su Vulkan software. **Nessun tempo misurato**: serve la 1660 Super.
Immagini in `confronto.jpg` (il manichino è un segnaposto; tronchi, muro e luce sono solo scenografia).

## Provare
Aprire la cartella con Godot e avviare. Tasti: M accende e spegne, V tutto a taglia piena, C ombra di contatto, 1-3 viste, frecce cammino.
Prove: `godot --path . --import`, poi `godot --path . --resolution 2560x1440 -- prove=<nome> cartella=<dir>`, con nome fra
`foto`, `conti spazio=8`, `cammino spazio=4`, `nati`, `mossa`, `scambi`, `stesso`, `mappe`, `catalogo`. Dopo aver toccato un `.glsl` rifare `--import`:
altrimenti gira quello vecchio, senza avvisi. `spazio` moltiplica i posti nelle liste.

## Come funziona
1. **Deposito** (`deposito.glsl`, una volta per finestra di terreno): foglie e ghiaia scorrono fra texel vicini, massa conservata,
   e si fermano in conche, solchi, bordi e piedi dei muri.
2. **Riquadri** (`riquadri.glsl`): per ognuno dei 10 generi, i quadrati di 8x8 celle in vista (inquadratura e profondità del fotogramma prima).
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

## Numeri (2560x1440, fov 65)
| Vista | Istanze | Triangoli | Ombra, per cascata | Senza profondità | Senza profondità né inquadratura | Tutto a taglia piena |
|---|---|---|---|---|---|---|
| terza persona | 75.885 | 546 mila | 134 mila | 651 mila | 2,30 M | 1,34 M |
| altezza occhi | 75.279 | 548 mila | 148 mila | 689 mila | 2,44 M | 1,35 M |
| a 50 cm | 41.100 | 457 mila | 185 mila | 825 mila | 2,74 M | 1,49 M |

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
- **Terrain3D non provato**: nel contenitore il plugin è un puntatore LFS. `cuoci` è provato con un sostituto che risponde alle stesse funzioni (vertici ogni 0,25 m,
  scarto massimo 5,6 cm dal terreno vero, 0,7 s di CPU per 512x512: da spezzare in più fotogrammi).
- Le terre del gioco hanno vertici ogni metro: lì i solchi non esistono, e la ghiaia seguirà solo bordi, macchie e sassi grandi finché i solchi non entrano nella quota o nella maschera.
- `aggiorna` provata solo con le stesse mappe e con quelle del sostituto, non spostando l'angolo: vicino al bordo il deposito può cambiare.
- Le cose non si piegano al passaggio e non hanno collisioni.
- All'uscita il motore segnala 2 texture non liberate; causa non trovata.
