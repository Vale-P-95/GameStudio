# Studio di animazione: dal video alla clip di gioco

Un video entra, escono la clip per Godot, un rapporto in italiano e la cartella da aprire nel pannello di revisione.

## Il comando unico (dalla radice del repository)

```sh
python -m tools.mocap.studio.pipeline clip.mp4 cartella --gem presa.npz   # percorso migliore
GEM_DIR=/percorso/GEM-X python -m tools.mocap.studio.pipeline clip.mp4 cartella   # calcola anche GEM-X
python -m tools.mocap.studio.pipeline clip.mp4 cartella --mediapipe       # solo MediaPipe
```

Catena: lettura (unita a GEM se c'è) → pulizia → personaggio (retargeting e correzione di abiti e terreno) →
pulizia → GLB → verifica **sul GLB esportato**.

| Opzione | Effetto |
| --- | --- |
| `--gem file.npz` | presa GEM-X: uscita di `tools/mocap/extract.py` o di `from_gem` |
| `--mediapipe` | ignora `GEM_DIR` |
| `--character nome\|file.glb` | predefinito `wren` (`assets/art/3d/characters/wren/char_wren_v01.glb`) |
| `--name` | nome della clip (predefinito: quello del video). Con `walk`, `jog`, `run` o `sprint` nel nome valgono i limiti più stretti delle andature |
| `--keys 0:0,50:40` | cambio di ritmo, fotogramma sorgente:fotogramma clip |
| `--loop`, `--in-place` | ciclo; clip sul posto |
| `--gait` | camminata o corsa: polsi in linea con gli avambracci |
| `--no-feet` | la pulizia non blocca i piedi |
| `--skid l:30:55`, `--no-auto-skid` | sbandate volute |
| `--constraints c.json` | prese e appoggi (`retarget/README.md`) |
| `--no-body` | salta la correzione di abiti e terreno |

Lo studio e GEM-X usano due ambienti Python diversi. `GEM_PYTHON` indica quello di GEM-X; se manca si cerca
`.venv`/`venv` dentro `GEM_DIR` (o accanto), poi si usa il Python dello studio.

## Fotogrammi al secondo

GEM-X lavora a 30 fps e da solo porterebbe un video a 24 fps a 30 ripetendo un fotogramma ogni 5: il
movimento allora pulsa. `tools/mocap/run.py` gli dà invece ogni fotogramma vero una volta sola, e `from_gem`
rimette la presa sui 30 fps per interpolazione. Il fotogramma `n` della clip è sempre il secondo `n/30` del video.
Oltre i 45 fps si tiene un fotogramma ogni due (o tre).

Anche il video può scattare di suo: nei filmati Higgsfield provati (`rj3`, `stop3`) un passo su quattro è
circa un quinto più corto, già nei pixel. `from_gem` lo riconosce allo stesso modo, corregge il ritmo e
`report.md` lo scrive.

Le prese calcolate prima si riparano da sole quando passano da `--gem`, oppure:

```sh
python -m tools.mocap.studio.from_gem vecchia.npz pulita.npz
```

Il motivo ripetuto (periodo 4, 5 o 6) si riconosce dalla velocità delle articolazioni e il ritmo viene corretto;
`report.md` lo segnala. La riparazione attenua il difetto ma non ricostruisce quello che GEM-X non ha visto:
se c'è il video, meglio ricalcolare.

Codice d'uscita: 0 superata, 1 non superata, 2 incompleta (niente fallisce, ma qualcosa non è misurabile),
3 la catena si è interrotta.

## Cosa trovi nella cartella

| File | Contenuto |
| --- | --- |
| `report.md` | cosa passa, cosa no, cosa non è misurato, quali parti del corpo sono indovinate |
| `gate.json` | gli stessi numeri, completi |
| `<nome>.glb`, `<nome>.json` | clip per il gioco e durata, contatti, pose chiave |
| `<nome>.npz` | la stessa clip nel formato `Motion` |
| `pannello/` | fotogrammi, punti 2D, suggerimenti, `sync.json`, `apri_pannello.sh` e `.bat` |
| `lavoro/` | passaggi intermedi (si può cancellare) |

Il fotogramma `i` è lo stesso in clip, npz, fotogrammi, punti 2D e suggerimenti, a 30 fps. Con `--keys` i
fotogrammi del pannello sono riordinati come la clip. `sync.json` dice a quale secondo del video originale
corrisponde ogni fotogramma (`video_seconds`, `video_offset_s`).

Il pannello si apre con `cartella/pannello/apri_pannello.sh` (`GODOT=/percorso/godot` se non è nel PATH).
Su Windows si può anche trascinare la cartella risultato su `tools\godot\anim_studio\apri_risultato.bat`.
Guida: `tools/godot/anim_studio/README.md`.

Nessun comando dello studio scrive dentro `assets/` o `src/` del repository (né sopra il file di partenza):
le clip approvate si copiano a mano.

**Il verdetto non basta:** peso, anticipo, contatto e silhouette si giudicano a occhio (`QUALITA.md`).

## Le parti dello studio

| Cartella | Fa | Guida |
| --- | --- | --- |
| `read/` | video o tavola di pose → movimento (MediaPipe) | `read/README.md` |
| `from_gem.py` | presa GEM-X → movimento | `tools/mocap/README.md` |
| `retarget/` | movimento → scheletro del personaggio, GLB, fasi di gioco | `retarget/README.md` |
| `clean/` | pulizia e controllo di qualità | `clean/README.md` |
| `motion.py` | formato comune | nel file |

Il comando unico non taglia la clip nelle fasi di gioco: per quello c'è `retarget phases` sul file `<nome>.npz`.

## Installazione

Studio: `pip install mediapipe opencv-python-headless numpy scipy` e i due modelli MediaPipe in `~/models`
(indirizzi in `read/README.md`).

GEM-X (facoltativo, consigliato): Python 3.10+, `git`, `ffmpeg` nel PATH, circa 15 GB liberi. Dalla cartella
in cui lo si vuole tenere:

```sh
git clone https://github.com/NVlabs/GEM-X
cd GEM-X
python -m venv .venv
.venv/bin/python -m pip install -e ".[video]"      # Windows: .venv\Scripts\python
.venv/bin/hf download nvidia/GEM-X body_s240000.ckpt vitpose.pth motion_native77_e774_s292175.ckpt motion_stats_raw.npz body_video_native77.yaml --local-dir weights
.venv/bin/hf download nvidia/SOMA-X SOMA_neutral.npz SOMA_template_rig.usda SOMA_procedural_transforms.json --revision v0.3.3 --local-dir assets/soma
```

Il rilevatore di persone di GEM-X non serve (`run.py` ricava il riquadro dal fondo grigio). Se la rete blocca
gli host `xethub` di Hugging Face, impostare `HF_HUB_DISABLE_XET=1`.

### Windows (PowerShell)

`ffmpeg`: `winget install Gyan.FFmpeg`, poi riaprire il terminale. Nei comandi sopra usare
`.venv\Scripts\python` e `.venv\Scripts\hf`. Poi, dalla radice del repository:

```powershell
$env:GEM_DIR = "C:\percorso\GEM-X"
python -m tools.mocap.studio.pipeline clip.mp4 cartella
```

Il pannello si apre con `cartella\pannello\apri_pannello.bat` (`GODOT` = percorso di Godot se non è nel PATH).
`run.py` gira su CPU (4 thread): 10-15 minuti per un video di 4-5 s; servono circa 16 GB di RAM.
Su Windows il percorso non è ancora stato provato.

Test: `python -m unittest tools.mocap.studio.tests.test_pipeline` (senza modelli né video).

## Licenze (sintesi; non è un parere legale)

| Componente | Licenza | Uso nel gioco |
| --- | --- | --- |
| MediaPipe e i suoi pesi | Apache 2.0 | solo strumento |
| Scheletro a riposo SOMA-X | Apache 2.0 | solo strumento |
| GEM-X: codice | Apache 2.0 | solo strumento |
| GEM-X: pesi | NVIDIA Open Model License (uso commerciale consentito) | solo strumento |
| OpenCV | Apache 2.0 | solo strumento |
| NumPy, SciPy | BSD-3-Clause | solo strumento |

Nel gioco entrano solo le animazioni, non librerie né pesi. Niente SMPL né modelli di sola ricerca. I video di
partenza (Higgsfield) vanno registrati in `assets/ai-generated/AI_ASSET_LOG.md`. Dettagli e fonti:
`read/README.md` e `docs/tech/mocap-da-video-2026-12.md`.
