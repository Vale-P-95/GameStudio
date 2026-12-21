# 0004 – Fisica Jolt integrata, Terrain3D 1.1.0, Effekseer non adottato

**Stato:** Accettata, 21 dicembre 2026. Valerio ha chiesto di studiare Jolt Physics, Terrain3D ed Effekseer e di usarli solo se non vanno in conflitto con quello che c'è già.

## Contesto

- **Fisica.** `project.godot` non indicava un motore fisico. Jolt è il predefinito solo per i progetti creati dall'editor 4.6 o successivo, che scrivono la riga nel file: senza riga Godot usa GodotPhysics3D. Il gioco girava quindi con il motore vecchio, anche se `docs/engine-reference/godot/` dà Jolt per predefinito.
- **Terreno.** Terrain3D 1.1.0 è già in `addons/terrain_3d` e Stillmere lo usa.
- **Effetti.** Oggi ci sono solo piccole esplosioni di particelle (`combat_feedback.gd`). L'art direction chiede `GPUParticles3D` e tratti d'inchiostro a nastro, con un budget di 2.000 particelle per effetto.

## Opzioni considerate

1. **Jolt integrato in Godot** (scelta). Una riga in `project.godot`, nessun file da scaricare.
2. **Estensione `godot-jolt` 0.9.0.** In manutenzione secondo la documentazione di Godot; oggi serve solo per i suoi giunti aggiuntivi, che non usiamo. Sarebbe un secondo Jolt accanto a quello integrato.
3. **Restare su GodotPhysics3D.** Nessun rischio immediato, ma più lento sul terreno.
4. **Effekseer per Godot 4 (1.80.5.1) subito.** Funziona, ma è un secondo sistema di particelle accanto a quello previsto dall'art direction.

## Decisione

1. **Jolt integrato**: `physics/3d/physics_engine="Jolt Physics"`. L'estensione `godot-jolt` non si installa.
2. **Terrain3D resta alla 1.1.0**, che è l'ultima versione stabile pubblicata (tag `v1.1.0-stable`; una 1.2.0 stabile non esiste).
3. **Effekseer non si installa per ora.** Si riapre la scelta quando si producono gli effetti dei Passi, se `GPUParticles3D` e le mesh a nastro non bastano.

## Prove (21/12/2026, Godot 4.7.2, Linux, CPU)

| Prova | GodotPhysics3D | Jolt |
| --- | --- | --- |
| Test GdUnit4 del progetto, tutte le suite | nessun fallimento | nessun fallimento |
| 2.000 raggi verso un terreno Terrain3D 512 × 512 m | 8 mancati | 0 mancati |
| `move_and_slide`, 60 personaggi sullo stesso terreno, per personaggio (3 giri) | 292-306 µs | 44-46 µs |
| Wren cammina per 8 secondi a Stillmere | 35,77 m, sempre a terra | 35,76 m, sempre a terra |

Il terreno della prova è rumore ripido, un caso peggiore di Stillmere. Il guadagno in gioco va misurato sul PC di Valerio.

Effekseer 1.80.5.1: si carica in Godot 4.7.2 e disegna in Forward+ (provati quattro effetti d'esempio). Il pacchetto pesa 154 MB decompresso, di cui circa 130 MB sono librerie iOS che non servono. SHA-256 dello zip: `1a4987f748156b4707659e9b96b9e28dad42614e2862dc63ec0da8408e089cb6`. Non è stato provato insieme al contorno, all'acqua e alla nebbia del gioco, né sulla GTX 1660 Super.

## Conseguenze

- Con Jolt `face_index` nei raggi vale -1, alcuni limiti morbidi dei giunti sono ignorati e i `RigidBody3D` cinematici congelati non segnalano contatti. Il codice attuale non usa nessuna di queste cose; chi aggiunge giunti o corpi rigidi legga prima la skill `godot-physics`.
- `tests/unit/core/test_physics_engine.gd` fallisce se la riga sparisce da `project.godot`.
- Per tornare indietro basta togliere la riga e il test.

Scena di prova con Jolt: [jolt_test_range.jpg](../../production/qa/evidence/physics/jolt_test_range.jpg).

Fonti: [Using Jolt Physics](https://docs.godotengine.org/en/4.7/tutorials/physics/using_jolt_physics.html), [godot-jolt](https://github.com/godot-jolt/godot-jolt), [Terrain3D](https://github.com/TokisanGames/Terrain3D), [EffekseerForGodot4](https://github.com/effekseer/EffekseerForGodot4), [note di versione di Effekseer](https://effekseer.github.io/Help_Godot/v4/en/history.html).
