# Strumenti di sviluppo e CI

Strumenti gratuiti e open source per tenere pulito il codice GDScript e verificare il
progetto Godot a ogni push. Nessuno di questi serve a eseguire il gioco.

| Strumento | Versione fissata | Licenza | Dove |
|---|---|---|---|
| [gdtoolkit](https://github.com/Scony/godot-gdscript-toolkit) (`gdlint`, `gdformat`) | 4.8.0 | MIT | `tools/requirements-dev.txt`, `.pre-commit-config.yaml` |
| [pre-commit](https://pre-commit.com) | 4.7.0 | MIT | `tools/requirements-dev.txt` |
| [godot-ci](https://github.com/abarichello/godot-ci) (immagine Docker `barichello/godot-ci`) | 4.7.2 | MIT | `.github/workflows/godot-ci.yml` |
| GdUnit4 (framework di test) | vedi `addons/gdUnit4` | MIT | usato dal workflow Godot CI |

## Cosa fanno

- **gdlint**: linter GDScript. Segnala nomi non conformi (funzioni `snake_case`, classi
  `PascalCase`, costanti `MAIUSCOLO`), righe oltre 100 caratteri, ordine delle sezioni di
  classe, variabili e argomenti inutilizzati, `return` dopo `else` superflui e simili.
  Configurazione: `gdlintrc` (default di gdtoolkit; esclude `addons/`, `.godot/`, `builds/`).
- **gdformat**: formattatore GDScript "senza opinioni" (stile unico, indentazione a tab come
  l'editor Godot, righe da 100). Configurazione: `gdformatrc`.
- **pre-commit**: esegue gdformat e gdlint sui file `.gd` modificati in `src/` e `tests/`
  prima di ogni commit. `addons/` è codice di terzi e non viene mai toccato.

## Uso in locale

Serve Python 3.9 o successivo. Conviene un ambiente virtuale:

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r tools/requirements-dev.txt
pre-commit install                   # attiva gli hook su questo clone
```

Comandi utili:

```bash
gdlint src tests                     # controlla lo stile
gdformat src tests                   # riformatta i file (li modifica)
gdformat --check --diff src tests    # mostra cosa cambierebbe, senza scrivere
pre-commit run --all-files           # esegue gli hook su tutto il repo
```

Se un commit viene bloccato da gdformat, i file sono già stati riformattati: rivedili,
aggiungili di nuovo con `git add` e ripeti il commit. Per disattivare una regola gdlint
su una riga: `# gdlint: ignore=nome-regola`; per tutto il progetto: aggiungila a
`disable:` in `gdlintrc`.

## Cosa fa la CI (GitHub Actions)

Entrambi i workflow girano su push a `main`, su ogni pull request e possono essere avviati a
mano da *Actions > Run workflow*. Hanno solo permessi di lettura sul repository e non
pubblicano nulla su itch.io o Steam.

### `GDScript lint` (`.github/workflows/gdscript-lint.yml`)

Installa gdtoolkit da `tools/requirements-dev.txt` ed esegue `gdlint` e
`gdformat --check --diff` su `src/` e `tests/`. Se non ci sono ancora file `.gd` termina
con successo e un avviso.

### `Godot CI` (`.github/workflows/godot-ci.yml`)

1. **Controllo prerequisiti**: verifica cosa esiste nel repo e decide quali job eseguire.
   I job mancanti risultano *saltati*, non falliti.
2. **Test GdUnit4 (headless)**: parte solo se esistono `project.godot`,
   `addons/gdUnit4` e file `.gd` in `tests/`. Importa il progetto (`godot --headless --import`)
   e lancia `GdUnitCmdTool.gd -a res://tests`. Codice di uscita 0 o 101 (warning) = verde,
   100 = test falliti. I report (`reports/`, log) sono scaricabili come artifact
   `gdunit4-reports`.
3. **Export Windows / Linux / Web**: parte solo su push a `main` o avvio manuale, e solo se
   esistono `project.godot` ed `export_presets.cfg`. Esporta i preset chiamati esattamente
   `Windows Desktop`, `Linux` e `Web` (un preset assente viene saltato) e carica ogni build
   come artifact `build-<piattaforma>-<commit>`, conservato 14 giorni.

### Versione di Godot

La CI usa `barichello/godot-ci:4.7.2` (template di export inclusi). La versione deve
coincidere con quella dell'editor del team, perché i template di export devono
corrispondere esattamente. Per cambiarla aggiorna, in `godot-ci.yml`, sia `GODOT_VERSION`
sia i due `image:`. I tag disponibili sono su
[Docker Hub](https://hub.docker.com/r/barichello/godot-ci/tags) (a dicembre 2026 esiste anche `4.8`).

### Aggiornare gdtoolkit

Cambia la versione in `tools/requirements-dev.txt` e `rev:` in `.pre-commit-config.yaml`
(devono coincidere), poi `pip install -r tools/requirements-dev.txt` e
`pre-commit run --all-files`.
