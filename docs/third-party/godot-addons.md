# Addon Godot vendorizzati

Addon di terze parti copiati in `addons/` (cioè `res://addons/` una volta creato
`project.godot` alla radice del repo). Fonte: tag ufficiali upstream, verificati con
`git ls-remote --tags` il 2026-12-20. Target: Godot 4.7.x.

| Addon | Cartella | Versione / tag | Licenza | Link | Cosa fa | Godot minimo |
|---|---|---|---|---|---|---|
| GdUnit4 | `addons/gdUnit4` | 6.2.3 (`v6.2.3`) | MIT | https://github.com/MikeSchulze/gdUnit4 | Framework di unit test per GDScript/C#: test runner nell'editor e da riga di comando (CI), assert, mock, spy, scene runner. | 4.5 (testato fino a 4.7.1) |
| Dialogue Manager | `addons/dialogue_manager` | 4.3.0 (`v4.3.0`) | MIT | https://github.com/nathanhoad/godot_dialogue_manager | Dialoghi ramificati scritti in stile copione (file `.dialogue`), editor dedicato e runtime stateless con balloon di esempio. | 4.6 |
| Phantom Camera | `addons/phantom_camera` | 0.12.1.1 (`v0.12.1.1`) | MIT | https://github.com/ramokz/phantom-camera | Telecamere 2D/3D in stile Cinemachine: follow, gruppi, look-at, priorità e transizioni con tween. | 4.4 (badge README) |
| Aseprite Wizard | `addons/AsepriteWizard` | 9.8.0 (`v9.8.0-4`, ramo Godot 4) | MIT | https://github.com/viniciusgerevini/godot-aseprite-wizard | Importa file `.aseprite`/`.ase` in SpriteFrames, AnimationPlayer, texture e tileset. Richiede Aseprite installato (o i "bake files" per CI). | 4.x (progetto demo upstream su 4.5; nessun minimo dichiarato) |

Note sulle versioni:

- **Dialogue Manager 4.x richiede Godot 4.6+**; per 4.4/4.5 esiste il ramo 3.10.
- I file di licenza sono dentro ogni cartella (`LICENSE` o `LICENSE.md`).

## Come abilitarli

Dopo la creazione di `project.godot` alla radice del repo:

1. Apri il progetto nell'editor Godot 4.7.
2. **Progetto > Impostazioni del progetto > Plugin**: spunta *Abilitato* per
   gdUnit4, Dialogue Manager, Phantom Camera e Aseprite Wizard.
3. Riavvia l'editor se un plugin lo chiede (Dialogue Manager e gdUnit4 registrano autoload
   e pannelli).
4. Aseprite Wizard: in **Editor > Impostazioni dell'editor** indica il percorso
   dell'eseguibile Aseprite.

## Non incluso: LimboAI

LimboAI (https://github.com/limbonaut/limboai, MIT; behavior tree e state machine per
l'IA dei nemici) **non è vendorizzato**: la versione GDExtension porta circa 88 MB di
binari nativi e la versione dipende da quella di Godot (1.8.x per Godot 4.6-4.7, 1.9.x
per Godot 4.8). Installarlo dall'Asset Library dell'editor quando il gioco avrà nemici o
NPC e la versione di Godot sarà fissata con `/setup-engine`.

## Note su `.gitignore` e Git LFS

- La regola `examples/` del `.gitignore` esclude `addons/phantom_camera/examples/`:
  sono solo scene di esempio, l'addon funziona senza.
- La cartella `test/` interna di gdUnit4 è stata rimossa, come nel pacchetto ufficiale.
- I `.png` e `.ttf` degli addon restano nel normale storico git, non in LFS
  (eccezione in `.gitattributes`): sono icone e font piccoli.

## Aggiornare un addon

Scaricare il tag nuovo, sostituire l'intera cartella `addons/<nome>` (non mescolare file
di versioni diverse), aggiornare la tabella qui sopra e riaprire il progetto in Godot.
