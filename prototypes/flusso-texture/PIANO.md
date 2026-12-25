# Flusso delle texture: piano e contratto comune

Scopo: tenere nella memoria video solo la parte e la risoluzione di ogni texture che si vede, per usare più dettaglio (anche oltre il 4K) dentro 6 GB (GTX 1660 Super, QHD, 16,7 ms in tutto). Tutto spento nel gioco: si lavora solo qui dentro.

## Vincoli
- Godot 4.7.2, Forward+, GDScript e compute GLSL. Niente motore modificato. Le modifiche al gioco non sono di questa fase.
- Ogni prototipo sta nella sua cartella, che è un progetto Godot autonomo (`project.godot`), leggero da avviare. Nessuno scrive nella cartella di un altro né fuori da `prototypes/flusso-texture/`, salvo dove detto nel compito.
- Identificatori e commenti nel codice in inglese; README e documenti in italiano semplice. GDScript tipizzato, commenti brevi.
- Solo misure fatte davvero. Il cloud disegna col processore (lavapipe): valgono memoria, conteggi, tempi CPU relativi e immagini, NON i millisecondi GPU. Una stima si chiama stima.
- Niente pennellate o filtri sull'immagine: Valerio le ha scartate. Dettaglio e tridimensionalità sì.
- Nessun binario pesante in git: le texture di prova si generano o si leggono dal progetto e stanno in `/tmp` o in `user://`. Foto di prova in JPEG, una tavola sola per prototipo (`confronto.jpg`).
- La macchina ha 4 core per tutti: scene piccole (960x540), niente cicli di attesa, comandi sotto il minuto dove possibile.
- Non fare commit né push: li fa la sessione principale.

## Avvio
`SCREEN=960x540 bash /home/user/GameStudio/tools/godot/model_lab/godot_forward.sh --path <cartella> <scena> -- <argomenti>` (Godot in `/home/user/godot/`, lavapipe già installato). Test senza schermo: `--headless -s`.

## Pezzi
| Cartella | Che cosa fa |
|---|---|
| `livelli/` | Tiene di ogni texture solo i livelli (mip) che servono. Nessuno shader cambia. |
| `bisogno/` | Matematica: quale livello serve a ogni texture in questa vista. Dà i numeri a `livelli/` e `pagine/`. |
| `pagine/` | Texture virtuale: solo i quadratini visibili, in una memoria fissa. |
| `compressione/` | Sceglie il formato più leggero a parità di resa, mappa per mappa. |
| `oltre-4k/` | Dettaglio calcolato alla scheda quando una pagina serve, oltre la risoluzione su disco. |

## Contratto fra i pezzi
- `level`: 0 = risoluzione piena, +1 = metà lato. Il livello necessario è un float; si tiene in memoria `floor(level - margin)`.
- `bisogno/needed_level.gd` (`class_name NeededLevel`, `extends RefCounted`):
  - `static func mesh_density(mesh: Mesh, surface: int) -> float`: densità UV al 95° percentile, in unità UV per metro a scala 1.
  - `static func level_for(texture_size: float, uv_per_metre: float, distance: float, pixels_per_metre_at_1m: float, uv_scale := 1.0) -> float`
  - `pixels_per_metre_at_1m = screen_height / (2 * tan(fov_y / 2))`.
- Lo streamer riceve richieste `{path: String -> level: float}` e non sa da dove vengano.
