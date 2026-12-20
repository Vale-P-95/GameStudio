# 0003 – Architettura del codice di gioco

**Stato:** Accettata, 20 dicembre 2026. Le parti segnate *provvisorio* aspettano le regole in `design/mechanics/`.

## Contesto

Serve un prototipo giocabile del vertical slice (`design/narrative/vertical-slice.md`): un personaggio in terza persona, combattimento base, l'hodag come prima creatura e la pagina del Bestiario che si riempie. Lo sviluppa una persona sola con l'aiuto di AI, quindi l'architettura deve essere piccola, leggibile, testabile senza aprire l'editor e facile da cambiare quando arriva il design delle meccaniche.

## Opzioni considerate

1. **Molti autoload "manager"** (CombatManager, CreatureManager, UIManager…). Veloce all'inizio, ma ogni sistema dipende da tutti e i test unitari diventano difficili.
2. **Nessun autoload, tutto iniettato dalla scena principale.** Pulito, ma scomodo per Dialogue Manager e per le scene di test.
3. **Due autoload minimi più componenti e Resource** (scelta). Un bus di segnali senza stato, una sessione che instrada i salvataggi; tutto il resto sono nodi componenti e dati in `.tres`.

## Decisione

### Cartelle

```
src/
  core/          autoload e servizi trasversali (events.gd, game_session.gd, save/)
  data/          definizioni delle Resource (CreatureData, AttackData, PassageData, PlayerStats…)
  resources/     istanze .tres: creatures/, attacks/, passages/, player/
  gameplay/
    combat/      DamageInfo, Hitbox, Hurtbox, HealthComponent, feedback
    player/      controller, stamina, lock-on
    creatures/   base delle creature, task LimboAI, una cartella per creatura
    bestiary/    modello del Bestiario e passi
  ui/            HUD, pagina del Bestiario
  levels/        scene di livello e di test
tests/unit/<sistema>/   test GdUnit4, stesso nome del sistema
```

### Autoload

| Nome | File | Ruolo |
| --- | --- | --- |
| `Events` | `src/core/events.gd` | Bus di segnali tipizzati tra sistemi. Nessuno stato. |
| `GameSession` | `src/core/game_session.gd` | Dati caricati (`DataRegistry`), salvataggi. I sistemi si registrano con `register_saveable(key, provider)`. |

Gli autoload degli addon (`DialogueManager`, `PhantomCameraManager`) restano come sono. Un nuovo autoload richiede un nuovo ADR.

### Segnali

- Sul bus solo ciò che attraversa i sistemi: colpi (`hit_landed`), morti, creatura sconfitta o catalogata, righe della pagina, passi, feedback (shake e hit-stop), lock-on, salvataggi.
- I segnali locali (barra della vita che ascolta il suo `HealthComponent`) restano sul nodo che li emette.
- Nomi al passato (`creature_catalogued`), argomenti tipizzati, id come `StringName`.

### Dati

- Ogni creatura è un `CreatureData` in `src/resources/creatures/<id>.tres`: testo della pagina (dalla sceneggiatura, scheda 8), righe sbloccabili, passo, statistiche, attacchi (`AttackData`).
- I numeri di gioco stanno solo nei `.tres`, mai nel codice. I valori attuali sono *provvisori*.
- `DataRegistry` carica le creature per id; gestisce i file `.remap` delle build esportate.

### Salvataggi

- JSON versionato in `user://saves/slot_<n>.json`, scrittura atomica (file `.tmp` poi rinomina).
- `SaveService.migrate()` aggiorna i salvataggi vecchi un passo per versione.
- Ogni sistema fornisce `save_state() -> Dictionary` e `load_state(Dictionary)`; `GameSession` non conosce i sistemi, li instrada per chiave.
- Nella storia salvare è "leggere alla sosta": il punto di sosta chiama `GameSession.save_game()`. F5 e F9 salvano e caricano solo per debug.

### Fisica e input

Layer di collisione 3D: 1 `world`, 2 `player_body`, 3 `creature_body`, 4 `player_hurtbox`, 5 `creature_hurtbox`, 6 `interactable`. La hitbox del giocatore ha maschera 5, quella delle creature maschera 4.

Azioni di input in `project.godot`, tastiera e mouse più gamepad: `move_*`, `look_*`, `jump`, `dodge`, `sprint`, `attack_light`, `attack_heavy`, `block`, `lock_on`, `lock_target_prev/next`, `passage`, `interact`, `bestiary`, `pause`, `debug_save`, `debug_load`.

### Convenzioni

- GDScript tipizzato, `class_name` per le classi riusabili, doc comment `##` sulle API pubbliche.
- File e cartelle `snake_case`, classi `PascalCase`. Codice, commenti e nomi in inglese.
- Logica pura in classi `RefCounted` o in metodi statici, così i test non hanno bisogno di scene.
- Grafica solo placeholder (capsule e primitive) finché la direzione artistica non fissa lo stile.
- `gdlint` e `gdformat` passano prima di ogni PR; la CI li controlla insieme ai test GdUnit4.

## Conseguenze

- Ogni sistema si prova da solo con GdUnit4, senza avviare il gioco.
- Quando `design/mechanics/` fisserà le regole (inchiostro vivo, danni, resistenza), cambieranno soprattutto i `.tres` e poche funzioni pure.
- Le modifiche locali a Phantom Camera e Terrain3D sono documentate in `docs/third-party/godot-addons.md`.
- La sceneggiatura usa `do Slice.catalogue("hodag")`: lo stato `Slice` per Dialogue Manager sarà un oggetto che inoltra al Bestiario, da aggiungere con i dialoghi.
