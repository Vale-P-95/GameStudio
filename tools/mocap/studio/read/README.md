# `studio.read`: da video e immagini al file di movimento

Legge clip e tavole di pose con MediaPipe (CPU) e scrive il formato comune di `studio/motion.py`,
con gli stessi 77 nomi di articolazione di `from_gem.py`.

## Comandi (dalla radice del repo)

```bash
python -m tools.mocap.studio.read video clip.mp4 presa.npz          # solo MediaPipe
python -m tools.mocap.studio.from_gem take.npz gem.npz clip.mp4     # poi il percorso migliore:
python -m tools.mocap.studio.read merge gem.npz clip.mp4 presa.npz  # corpo GEM, onestà e mani MediaPipe
python -m tools.mocap.studio.read image tavola.png pose.npz --panels 4x2   # oppure --panels 6
python -m tools.mocap.studio.read overlay presa.npz foglio.jpg      # controllo a occhio
python -m tools.mocap.studio.read check presa.npz                   # numeri
python -m unittest tools.mocap.studio.tests.test_read               # test senza modelli né video
```

Opzioni: `--fps` (video, predefinito 30), `--no-hands`, `--offset` (merge: secondo del video in cui inizia la presa
GEM; di norma viene trovato da solo).

**Preferire `merge`.** `video` serve quando GEM non c'è: la profondità di una sola camera è debole.

## Installazione

`pip install mediapipe opencv-python-headless numpy scipy`; su Linux senza schermo anche `apt install libegl1 libgles2`.
Modelli in `~/models` (o nella cartella indicata da `MOCAP_MODELS`), **mai nel repo**:

- https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task
  (sha256 `64437af8…bc7b`, 30 MB)
- https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
  (sha256 `fbc2a300…cde1`, 8 MB)

## Cosa scrive

Per `presa.npz`:

| File | Contenuto |
| --- | --- |
| `presa.npz` | `Motion`; `meta['frames']` = nome della cartella dei fotogrammi, relativo al file |
| `presa.frames/f00000.jpg…` | un fotogramma per ogni fotogramma del movimento (per `image`: un riquadro per posa) |
| `presa.kp2d.npz` | `kp` [T,J,2] pixel, `vis` [T,J], `size` [larghezza, altezza], `names` [J] |

`meta` contiene anche `events` (start, end, apex, low, reach, still), `times` (secondo del video per fotogramma),
`swapped_frames` (scambi destra/sinistra corretti), e per `merge` `video_offset_s`, `camera_error_px`, `camera`
(matrice 3×4 punti → pixel) e `contacts_gem`.

## Come leggere `conf`

Sotto 0,5 = **non misurato** (`Motion.hidden()`): la posa c'è, ma è una stima.

- visibilità del modello, abbassata a 0,3 se il punto sta dietro un altro segmento del corpo (test geometrico),
  a 0,1 se fuori quadro, a 0,4 dopo uno scambio di lato o un salto isolato; 0 se nessuna persona;
- in `video` e `image` un'articolazione vale quanto il più debole dei punti che ne danno la rotazione; colonna,
  collo e spalle (clavicole) sono dedotti (≤ 0,45); occhi, mandibola, `HeadEnd` e `ToeEnd` non hanno rotazione (0);
- in `merge` il corpo è di GEM, quindi conta solo ciò che si vede; dove GEM e i pixel non combaciano, ≤ 0,45;
- dita: valgono solo se la mano è stata trovata con il polso visibile, altrimenti 0 o 0,15 (interpolate);
- `image`: mai oltre 0,6, la profondità da un disegno è un'ipotesi; riquadro dubbio ≤ 0,45;
- arto disegnato lungo meno di metà della sua lunghezza 3D (punta verso la camera): ≤ 0,45;
- in `merge` un osso con l'estremità lontana nascosta vale ≤ 0,45.

**`conf` dice «visto nell'immagine», non «3D esatto».** Sui tre video di prova, gli arti di `video` e di `merge`
differiscono in 3D di 15° (mediana) e 28° (p90), con `conf` alta o bassa senza differenza. Una presa `from_gem`
non passata da `merge` ha `conf` 1 ovunque: non dice cosa ha indovinato.

`vis` del file 2D è la visibilità del punto; `conf` è la fiducia nella rotazione (può essere più bassa).

## Contatti e radice

I contatti dei piedi si leggono sui pixel (tallone o punta fermi, sulla linea del terreno, senza strisciare). Valgono
anche per `merge`; quelli di GEM restano in `meta['contacts_gem']`. Camera **fissa** necessaria. Il lettore non
blocca i piedi: lo fa la pulizia (`studio.clean`).

## Guardie

- Video con più di una persona in almeno un quarto dei campioni: **rifiutato** (senza guardia: errore mediano 33° con
  solo il 5% degli arti dichiarati nascosti). Ritaglia il video sull'attore.
- Camera che si muove (deriva dello sfondo oltre il 2% dell'altezza): avviso, `meta['camera_moved']`, contatti
  vuoti, spostamento da non usare. Su fondo liscio senza trama non è rilevabile (`camera_drift_px` = null).
- `image`: un riquadro è **rifiutato** (posa a riposo, `conf` 0, `meta['refused_panels']`) se non c'è una persona,
  il corpo non è intero, lo scheletro non sta sul disegno o la lettura specchiata è del tutto diversa; è
  **dubbio** (`meta['doubtful_panels']`) se la lettura specchiata differisce poco o manca. Se nessun riquadro
  si legge il comando fallisce.

## Tavole disegnate e rendering (provate il 24/12/2026 su `assets/art/concept/`)

| Tavola | Esito |
| --- | --- |
| paesani (4 turnaround), `ref_outfit_default`, `wren_looks_tavola` (rendering) | lette tutte |
| `01-wren-turnaround` | fronte bene; profilo e retro dubbi (gambe incrociate di dietro); riquadro del busto rifiutato |
| leprecauno | fronte e profilo bene, retro dubbio, secondo profilo non trovato |
| varianti di Wren (figura e primi piani nella stessa cella) | 2, 4, 6 lette; busti, mani e figure tagliate rifiutati |
| domovoj (tozzo, barba), kappa | nessuna persona: rifiutate |
| hodag, jorogumo | scheletri inventati su coda e zampe: ora rifiutati |

Le tavole provate hanno solo pose neutre (e il kappa): **pose d'azione disegnate non sono state provate**. La griglia
è a celle uguali, quindi le tavole con riquadri irregolari vanno ritagliate a mano. Soglie tarate su queste 40 celle.

## Video non da studio (prove simulate a partire da `rj3.mp4`)

| Prova | Direzione arti contro l'originale, mediana (p90) | Esito |
| --- | --- | --- |
| Stanza o bosco dipinti come sfondo, camera fissa | 3° (7°) | usabile |
| Camera a mano / panoramica | 3° (8°) | segnalata: pose sì, spostamento e contatti no |
| Verticale, persona piccola, buio e rumore | 7° (78°) | scadente: molti fotogrammi nascosti, da rifare |
| Seconda persona in quadro | 33° (88°) | rifiutato |

Lo sfondo è stato sostituito con una maschera e il movimento di camera è artificiale: non è un vero telefono
(mosso, rolling shutter, frame rate variabile e prospettiva non sono provati). Lo script GEM `tools/mocap/run.py`
richiede ancora il fondo grigio.

## Misure sui due video a pagamento (24/12/2026, 4 core, nessuna GPU)

`rj3.mp4` (salto in corsa) e `stop3.mp4` (frenata), 121 fotogrammi a 24/s, circa 22 s di calcolo ciascuno.
Persona trovata in 121/121; mano sinistra/destra trovate in 77/87 (salto) e 118/106 (frenata).

| Misura | video rj3 | video stop3 | merge rj3 | merge stop3 |
| --- | --- | --- | --- | --- |
| Direzione degli arti contro i punti 2D, media (p90) | 6,3° (12,8°) | 8,2° (18,8°) | 3,4° (7,0°) | 3,1° (5,4°) |
| Scarto di riproiezione mediano | 17 px | 18 px | 8 px | 6 px |
| Arti segnati nascosti | 29% | 13% | 23% | 8% |
| Scatto massimo in 1/30 s | 38° | 20° | 25° | 17° |
| Piede che scivola nei contatti, mediana (max), **prima della pulizia** | 15 (32) cm | 16 (30) cm | 14 (28) cm | 9 (15) cm |
| Dopo `studio.clean` + `gate`, piedi fermi | 0,2 cm | 0,0 cm | 0,02 cm | 0,3 cm |

Dopo la pulizia tutte le voci misurabili del `gate` passano (piedi, terreno, scatti, fluidità, somiglianza, onestà);
le voci 5, 7, 8 e 9 richiedono dati che il lettore non ha.

`merge` ha ritrovato da solo il taglio delle prese GEM: 0,42 s e 0,21 s, cioè i fotogrammi 10 e 5 del video.

Percorso `video` contro `merge`, differenza di direzione 3D di busto e arti visti: mediana da 8° a 26°. È la profondità debole:
il 2D combacia, il 3D no.

## Limiti

- Una sola persona, camera fissa, lente di circa 45° supposta (la distanza e lo spostamento dipendono da questa ipotesi).
- Nel percorso `video` la torsione di avambracci, polsi e busto è approssimata e i piedi scivolano.
- Arti nascosti: la posa è un'ipotesi del modello o un'interpolazione, segnata in `conf`.
- Mani piccole, mosse o coperte non vengono lette.
- Vesti lunghe o personaggi non umani: MediaPipe non è fatto per loro.
- Armi e oggetti non sono tracciati.

## Licenze (controllate il 24/12/2026; non è un parere legale)

| Componente | Licenza | Fonte |
| --- | --- | --- |
| MediaPipe (codice) | Apache 2.0 | https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE |
| Pose landmarker (pesi, BlazePose GHUM) | Apache 2.0 | https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf |
| Hand landmarker (pesi) | Apache 2.0 | https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20(Lite_Full)%20with%20Fairness%20Oct%202021.pdf |
| `rest_skeleton.json` (posizioni a riposo SOMA-X) | Apache 2.0 | https://github.com/NVlabs/SOMA-X |
| OpenCV | Apache 2.0 (le ruote pip includono FFmpeg LGPL; non si distribuisce col gioco) | https://github.com/opencv/opencv |
| NumPy, SciPy | BSD-3-Clause | https://numpy.org, https://scipy.org |

Niente SMPL né modelli di sola ricerca. Nel gioco entrano solo le animazioni, non librerie o pesi.
