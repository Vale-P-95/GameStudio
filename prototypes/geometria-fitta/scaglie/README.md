# Elementi cresciuti sulla superficie (scaglie, tavole)

Prototipo Godot 4.7.2 Forward+. Fa crescere geometria vera dalla pelle di un modello qualsiasi, anche animato.
`confronto.jpg`: a sinistra l'originale, a destra con la tecnica, stessa camera.

## Come funziona

1. **Semina, una volta sola.** Ogni elemento è un punto su un triangolo dell'ospite (16 byte).
2. **Ogni frame, sulla GPU.** Un compute deforma i vertici con le ossa, un altro sceglie gli elementi visibili (campo visivo, verso, Hi-Z del frame prima)
   e scrive tre liste di MultiMesh indirette: 128, 32 e 8 triangoli, con passaggio continuo da una forma all'altra.
3. **Crescita senza scatti.** `grown = smoothstep(7 px, 20 px, dimensione a schermo)`: sotto 7 px l'elemento non c'è, poi si alza dalla pelle.

Due famiglie:

- **Elemento modellato** (coda e tetto di prova): una scaglia o una scandola uguale per tutte, con campo di direzione e mappa di taglia.
- **Cella dipinta** (Tarantasio, casa dell'erborista): ogni elemento ha il contorno della cella *già dipinta* nella texture
  (16 raggi e 16 quote del bordo) e indossa la stessa vernice. Piatto coincide con la pelle, quindi non è una seconda pelle.
  Modello e materiale del gioco non cambiano.

Da dove vengono le celle:

- **Tarantasio** (`semina/creatura.py`): i semi esatti di `squame.py`, ricavati con lo stesso seme casuale. Direzione = gradiente della distanza geodetica dal muso.
  Maschera: testa esclusa (primo 24,5% della lunghezza); spine, artigli e pinna esclusi perché lì la vernice non ha bordi; pancia a 0,4 dell'altezza.
  Restano 5.138 celle su 10.959. Ogni cella ha una pezza 32×32 di colore e normale, perché quattro su cinque toccano una cucitura delle uv.
- **Tetto** (`semina/tetto.py`): 87 tavole riconosciute nell'immagine che si ripete, piantate dove le uv la ripetono: 555 in tutto.

## Numeri

Riferimento: tutti gli elementi interi, sempre, disegnati al doppio della risoluzione. Differenze su 0..255. Carrellata di 40 frame a 640×360.
"Di colpo" = gli stessi elementi accesi senza crescita. Lo scatto è il cambio della differenza fra due frame.

| Ospite | Differenza media: tecnica / sola pelle | Scatto massimo: tecnica / di colpo | Blocco 24 px peggiore: tecnica / di colpo |
|---|---|---|---|
| Tarantasio | 6,20 / 8,26 | 1,11 / 2,65 | 29,3 / 29,5 |
| Casa dell'erborista | 3,36 / 4,20 | **0,39 / 0,27** | 14,9 / 15,3 |
| Coda di prova | 2,92 / 3,30 | 0,43 / 1,88 | 24,3 / 33,7 |
| Tetto di prova | 2,66 / 7,87 | 0,25 / 0,36 | 7,6 / 37,8 |

- **Luce lontano/vicino**, zona coperta dagli elementi, pelle contro elementi interi: luminosità entro il 4% su tutti; canale peggiore 2,7 (Tarantasio), 4,3 (casa), 6,1 (coda), 5,5 (tetto di prova).
- **Animazione**: scarto massimo dalla formula 0,36 mm su 9.475 vertici (Tarantasio, colpo di coda).

Triangoli aggiunti, con le dimensioni in pixel di 1440p:

| Distanza | 1 m | 3 m | 5 m | 8 m | 12 m | 16 m | 24 m | 32 m |
|---|---|---|---|---|---|---|---|---|
| Tarantasio (tutto: 657.664) | 11.424 | 82.920 | 53.768 | 47.376 | 18.024 | 15.784 | 6.376 | 2.760 |
| Casa (tutto: 71.040) | 30.208 | 42.880 | 52.000 | 28.000 | 16.712 | 12.128 | 4.488 | 4.392 |

- **Memoria**: 16 byte per seme; con tabelle e vertici 151 byte per cella (Tarantasio), 141 (casa). Pezze del Tarantasio: circa 43 MB non compresse (circa 10 stimati in BC).
  Liste: 7,7 MB fissi per ospite.
- **Ombre**: spente per scelta. Accese cambiano l'immagine di 0,02 su 255 di media e costano fino a 41.000 triangoli per cascata (`shadows`).

## Limiti

- Le pezze seguono la risoluzione della pelle: circa 23 texel per cella. Da vicinissimo la vernice è morbida e il fianco sembra un po' acciottolato.
- A distanza media (4-6 m a 720p) il guadagno sul Tarantasio è piccolo: gli elementi crescono tardi rispetto al riferimento.
- Tetto della casa: guadagno moderato, il modello ha già le file a gradini. Bordi delle tavole con colore stirato; qualche tavola divisa lungo una macchia.
- Tetto di prova: il colore delle scandole non è quello della pelle lontana. Trama con moiré sulle righe fini.
- Nessun vettore di movimento per gli elementi: con FSR2 possibili scie sulle creature animate. Non provato.
- Non provati: LOD1/LOD2 dell'ospite, più copie dello stesso ospite, corteccia, piume, altre creature. Per una creatura senza semi noti serve riconoscere le celle nella texture, provato solo sul tetto.
- Nessun tempo GPU reale: i conti sono su un renderer software.
- All'uscita Godot segnala 3 texture non liberate.

## Rifare i dati

Servono Python con numpy, scipy, trimesh, opencv, Pillow. `D` è la cartella dei dati (`data=` del banco; predefinita `DEFAULT_OUT` in `scripts/bench.gd`).

1. Copiare i file veri (non i puntatori LFS) in `D/game/`: `tarantasio.glb` e `tarantasio_rigged.glb` da `assets/art/creatures/tarantasio/`;
   la casa e le texture `surface_cedar_shakes_*` da `assets/art/3d/environments/cedar_deep/`, con lo stesso percorso.
2. `python semina/immagini.py D/game/tarantasio_rigged.glb D/host/tex`
3. `python semina/creatura.py D/game D/host/tex/T_Tarantasio_BC.png D/host/tex/T_Tarantasio_N.jpeg D/tarantasio.celle`
4. `python semina/tetto.py <casa.glb> M_surface_cedar_shakes <albedo.jpg> <normal.jpg> D/tetto.celle`

Banco: `godot --path . -- host=tarantasio|tetto|tail|roof task=show|look|dolly|motion|counts|verify|shadow out=<cartella> data=D`.
Numeri della carrellata: `python semina/confronta.py <cartella> <host>`. Tavola: `python semina/tavola.py <cartella> confronto.jpg`.
