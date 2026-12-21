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
| LimboAI | `addons/limboai` | 1.8.1 (`v1.8.1`, pacchetto `gdextension-4.6`) | MIT | https://github.com/limbonaut/limboai | Behavior tree e macchine a stati gerarchiche (LimboHSM) con editor visuale e debugger: l'IA delle creature e le fasi dei boss. È una GDExtension, non serve abilitarla tra i plugin. | 4.6 (la 1.8.x non funziona con Godot 4.8: per la 4.8 serve la 1.9.x) |
| Terrain3D | `addons/terrain_3d` | 1.1.0 (`v1.1.0-stable`) | MIT | https://github.com/TokisanGames/Terrain3D | Terreni enormi con LOD automatico (clipmap), scultura e pittura di texture, erba e oggetti sparsi, navigazione. GDExtension più plugin dell'editor. | 4.5 |

Valutati e non installati ([ADR 0004](../decisions/0004-fisica-jolt-effetti.md)):

- **godot-jolt** 0.9.0: non serve, Jolt è integrato in Godot e attivo in `project.godot`.
- **Effekseer per Godot 4** 1.80.5.1 (MIT): funziona con la 4.7.2, ma duplica `GPUParticles3D`. Da rivalutare con gli effetti dei Passi.

Note sulle versioni:

- **Dialogue Manager 4.x richiede Godot 4.6+**; per 4.4/4.5 esiste il ramo 3.10.
- I file di licenza sono dentro ogni cartella (`LICENSE` o `LICENSE.md`).

## Come abilitarli

`project.godot` (alla radice del repo, Godot 4.7.2, renderer Forward+) li abilita già:

- **Plugin attivi**: gdUnit4, Dialogue Manager, Phantom Camera e Terrain3D, con gli autoload
  `DialogueManager` e `PhantomCameraManager`.
- **LimboAI** è una GDExtension: si carica da sola, senza voce tra i plugin.
- **Aseprite Wizard è disattivato**: richiede Aseprite, che non è installato. Per usarlo,
  installa Aseprite, spunta il plugin in **Progetto > Impostazioni del progetto > Plugin** e
  indica il percorso dell'eseguibile in **Editor > Impostazioni dell'editor**.

Le cartelle `docs/`, `design/`, `marketing/`, `steam/` e `tools/` hanno un `.gdignore`,
così Godot non le scansiona.

## Estensioni native (LimboAI, Terrain3D)

Aggiunte il 2026-12-20 insieme a `project.godot`, scaricate dalle release ufficiali su
GitHub e verificate con il digest SHA-256 pubblicato da GitHub:

- LimboAI `limboai+v1.8.1.gdextension-4.6.zip`
  (`0910411f8dbc0da8920f6c8bbbb6397c347cd9f2f193942468a702dfb11d5f0e`)
- Terrain3D `Terrain3D_v1.1.0-stable.zip`
  (`51b78bc758f5759cbc8eaaab14e5cf4e8661717e265fdd760f5abf945f15b243`)

Copiata solo la cartella `addons/` di ogni pacchetto (i progetti `demo/` sono esclusi).
Le librerie native di tutte le piattaforme (circa 130 MB in totale) sono in **Git LFS**
(`addons/limboai/bin/**` e `addons/terrain_3d/bin/**` in `.gitattributes`): dopo il clone
serve `git lfs pull`, altrimenti Godot non trova le librerie.

**Non aggiornare Godot alla 4.8** senza passare prima LimboAI alla 1.9.x.

## Note su `.gitignore` e Git LFS

- La regola `examples/` del `.gitignore` esclude `addons/phantom_camera/examples/`:
  sono solo scene di esempio, l'addon funziona senza.
- La cartella `test/` interna di gdUnit4 è stata rimossa, come nel pacchetto ufficiale.
- I `.png` e `.ttf` degli addon restano nel normale storico git, non in LFS
  (eccezione in `.gitattributes`): sono icone e font piccoli.

## Aggiornare un addon

Scaricare il tag nuovo, sostituire l'intera cartella `addons/<nome>` (non mescolare file
di versioni diverse), aggiornare la tabella qui sopra e riaprire il progetto in Godot.

## Modifiche locali agli addon

Da riapplicare dopo ogni aggiornamento dell'addon.

- **Phantom Camera**, `scripts/panel/updater/update_button.gd`: la risposta di GitHub è letta
  come `Variant` e convertita in `Array` solo se lo è davvero. Quando GitHub limita le
  richieste risponde con un `Dictionary`, e il codice originale dava uno `SCRIPT ERROR`
  durante l'import headless, che fa fallire la CI.
- **Terrain3D**, `src/double_slider.gd`: se manca l'impostazione `interface/editor/display_scale`
  (primo import headless in CI, senza impostazioni dell'editor) usa il valore automatico
  invece di assegnare `null` a un `int`, che dava uno `SCRIPT ERROR`.
