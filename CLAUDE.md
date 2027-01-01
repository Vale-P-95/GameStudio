# GameStudio

RPG d'azione originale in terza persona, realismo fantasy di ambientazione medievale, senza contorno disegnato (D-078). **Adesso un solo scenario: il porto di The Narrows, con Wren e le sue animazioni.** Il quadro completo è in [docs/PROGETTO.md](docs/PROGETTO.md).

**La fase iniziale fantasy (20-27/12/2026) è superata:** `design/narrative/`, `design/bestiary/`, `design/mechanics/`, `docs/world-lore.md`, le altre terre e il vecchio Wren non si usano come regola. Trama, personaggi e creature nuovi arriveranno dopo.

## Come si lavora

- Parla con Valerio in italiano semplice. Gioco e identificatori del codice in inglese.
- **Il lavoro concordato si porta avanti senza chiedere il permesso a ogni passo:** file, commit, PR e unione. Si chiede prima di cose nuove non concordate, di passi che non si possono annullare, di spese e di generare video.
- Una PR che fissa una scelta di gioco senza una sua decisione non si unisce.
- Se due fonti si contraddicono vale la decisione più recente di Valerio, poi `docs/REGOLE.md`.

## Che cosa leggere

Solo la parte che serve, cercando i titoli (`grep -n '^##'`) invece di aprire il file intero.

| Documento | Quando | Che cosa |
| --- | --- | --- |
| [docs/REGOLE.md](docs/REGOLE.md) | sempre §1, poi il capitolo del compito | regole di Valerio |
| [docs/DECISIONS.md](docs/DECISIONS.md) | prima di una scelta | le righe che toccano il compito |
| [docs/COORDINATION.md](docs/COORDINATION.md) | se tocchi file di altri o non sai dove va una cosa | la sezione che serve |
| [docs/stato/](docs/stato/README.md) | a inizio compito | solo la pagina dell'argomento; la aggiorni tu quando finisci |
| [docs/SKILLS.md](docs/SKILLS.md) | a inizio compito | solo la tua disciplina; le skill si **eseguono** e il riepilogo le elenca |
| [docs/TECNICHE.md](docs/TECNICHE.md) | prima di provare o cambiare una tecnica | indice e scheda; dopo la modifica `python3 tools/tecniche/tecniche.py genera` |
| [docs/ERRORI.md](docs/ERRORI.md) | quando qualcosa non va | cercare per parola; ogni errore nuovo si scrive |
| [docs/IDEAS.md](docs/IDEAS.md) | se prendi spunto da un altro gioco | ispirazione, mai copia |
| [design/art/guida-prompt-higgsfield.md](design/art/guida-prompt-higgsfield.md) | prima di un prompt Higgsfield | con `docs/REGOLE.md` §2 |
| [design/art/guida-riferimenti-reali.md](design/art/guida-riferimenti-reali.md) | prima di riprodurre qualcosa di vero | foto e video di riferimento, licenze, scheda dei tratti |
| [docs/REPOSITORY.md](docs/REPOSITORY.md) | se serve sapere dove va una cosa o quanto spazio c'è | cartelle e limiti del repository |

## Tecnica

- Godot 4.7.2 (Forward+), GDScript ([ADR 0001](docs/decisions/0001-engine.md)). Restare sulla 4.7.x.
- Blender 5.3 → glTF → Godot; Krita, Material Maker. Asset generati registrati con il prompt in `assets/ai-generated/AI_ASSET_LOG.md`.
- Traguardo: 60 fps stabili a 2560 × 1440 (16,7 ms anche nei punti peggiori) su GTX 1660 Super (D-086).
- Codice in `src/`, test in `tests/unit/` e `tests/integration/`, strumenti in `tools/`, design in `design/`. Non spostare né rinominare file esistenti senza chiedere.
- Il gioco attuale è nel ramo `claude/project-thread-so3ybj`, non ancora in `main`: controlla da quale ramo parti.
- Le regole di codice si caricano da `.claude/rules/` quando si lavora sui file interessati; gli standard completi sono in `.claude/docs/coding-standards.md`.
- La configurazione del framework è in `project.yaml`. Il framework (CCGS 1.3.0, MIT: `docs/ccgs/LICENSE-claude-code-game-studios`) fornisce skill e agenti: si usano quando servono, con la guida in `docs/ccgs/README.md`.
- La pubblicazione su Steam è rimandata: niente skill di release o lancio finché Valerio non lo chiede.
