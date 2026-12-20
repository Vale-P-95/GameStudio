# Contribuire a GameStudio

Studio indie one-person: queste regole servono a tenere ordine anche lavorando da soli (e con agenti AI).

## Workflow

1. **Issue prima di tutto**: ogni lavoro parte da un'issue (template in `.github/ISSUE_TEMPLATE/`), con etichetta di tipo, priorità (`p0`-`p2`) e milestone.
2. **Un branch per issue/feature**, creato da `main`:

   | Prefisso    | Uso                         | Esempio                       |
   |-------------|-----------------------------|-------------------------------|
   | `feat/`     | meccanica / funzionalità    | `feat/12-dash-player`         |
   | `fix/`      | bug                         | `fix/34-crash-salvataggio`    |
   | `asset/`    | nuovi asset o sostituzioni  | `asset/21-sprite-nemici`      |
   | `docs/`     | documentazione, GDD, ADR    | `docs/1-adr-engine`           |
   | `chore/`    | tooling, config, CI         | `chore/5-setup-lfs`           |

   Formato: `<tipo>/<numero-issue>-<descrizione-breve>` in minuscolo con trattini.
3. **Commit piccoli e frequenti**, con la convenzione sotto.
4. **Pull Request verso `main`**: compila il template, collega l'issue (`Closes #12`), allega screenshot/GIF per modifiche visive. Anche da soli: rileggi il diff prima del merge.
5. **Merge** con *squash* e cancella il branch. `main` deve sempre aprirsi e buildare.

## Convenzione commit

[Conventional Commits](https://www.conventionalcommits.org/it/), descrizione in italiano all'imperativo:

```
<tipo>(<ambito opzionale>): <descrizione>

feat(player): aggiungi dash con cooldown
fix(save): evita corruzione del file su chiusura forzata
asset(ui): aggiungi icone inventario
docs(adr): scelta engine
chore(lfs): traccia file .wav e .blend
```

Tipi: `feat`, `fix`, `asset`, `docs`, `refactor`, `perf`, `test`, `chore`, `build`.

## Naming file asset

Formato: `<prefisso>_<nome>_<variante>_<NN>.<ext>` — minuscolo, `snake_case`, niente spazi né accenti, numerazione a due cifre.

| Prefisso | Tipo                 | Esempio                          |
|----------|----------------------|----------------------------------|
| `chr_`   | personaggi           | `chr_hero_idle_01.png`           |
| `env_`   | ambienti / tileset   | `env_forest_tileset_01.png`      |
| `prop_`  | oggetti di scena     | `prop_barrel_broken_01.png`      |
| `ui_`    | interfaccia / icone  | `ui_icon_sword_01.png`           |
| `vfx_`   | effetti visivi       | `vfx_explosion_small_01.png`     |
| `mdl_`   | modelli 3D           | `mdl_chest_01.glb`               |
| `tex_`   | texture / materiali  | `tex_stone_albedo_01.png`        |
| `anim_`  | animazioni           | `anim_hero_run_01.anim`          |
| `mus_`   | musica               | `mus_main_theme_01.ogg`          |
| `sfx_`   | effetti sonori       | `sfx_footstep_grass_03.wav`      |
| `vo_`    | voce                 | `vo_npc_merchant_greet_01.ogg`   |
| `mkt_`   | marketing / Steam    | `mkt_capsule_main_616x353.png`   |

- I file sorgente (`.psd`, `.kra`, `.blend`, progetti audio) stanno accanto all'export con lo stesso nome base.
- Le versioni si gestiscono con Git, non con suffissi tipo `_final_v2`.

## Asset generati con AI

- Salvali in `assets/ai-generated/` (o spostali nella cartella finale dopo la rifinitura).
- **Registra ogni asset** in `assets/ai-generated/AI_ASSET_LOG.md`: file, tool e modello, prompt, data, licenza/termini, eventuali modifiche manuali.
- Usa solo tool i cui termini consentono l'uso commerciale; tieni traccia per la disclosure AI richiesta da Steam.

## File grandi e Git LFS

- Immagini, audio, video, modelli 3D e file sorgente pesanti vanno su **Git LFS** (vedi `.gitattributes`).
- Prima di committare un nuovo tipo di file binario, verifica che sia tracciato: `git lfs track "*.ext"`.
- Niente build, cache dell'engine o export temporanei nel repo (vedi `.gitignore`).

## Setup GitHub

Etichette, milestone e issue iniziali si creano con:

```bash
tools/scripts/setup_github.sh [owner/repo] [--issues]
```
