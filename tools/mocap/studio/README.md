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

`GEM_PYTHON` indica il Python dell'ambiente GEM-X, se diverso da quello dello studio.

Codice d'uscita: 0 superata, 1 non superata, 2 incompleta (niente fallisce, ma qualcosa non è misurabile),
3 la catena si è interrotta.

## Cosa trovi nella cartella

| File | Contenuto |
| --- | --- |
| `report.md` | cosa passa, cosa no, cosa non è misurato, quali parti del corpo sono indovinate |
| `gate.json` | gli stessi numeri, completi |
| `<nome>.glb`, `<nome>.json` | clip per il gioco e durata, contatti, pose chiave |
| `<nome>.npz` | la stessa clip nel formato `Motion` |
| `pannello/` | fotogrammi, punti 2D, suggerimenti, `sync.json`, `apri_pannello.sh` |
| `lavoro/` | passaggi intermedi (si può cancellare) |

Il fotogramma `i` è lo stesso in clip, npz, fotogrammi, punti 2D e suggerimenti, a 30 fps. Con `--keys` i
fotogrammi del pannello sono riordinati come la clip. `sync.json` dice a quale secondo del video originale
corrisponde ogni fotogramma (`video_seconds`, `video_offset_s`).

Il pannello si apre con `cartella/pannello/apri_pannello.sh` (`GODOT=/percorso/godot` se non è nel PATH).
Guida: `tools/godot/anim_studio/README.md`.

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

`pip install mediapipe opencv-python-headless numpy scipy` e i due modelli MediaPipe in `~/models`
(indirizzi in `read/README.md`). Per GEM-X vedi `tools/mocap/README.md`.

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
