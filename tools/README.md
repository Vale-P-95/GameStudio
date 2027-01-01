# tools/

Strumenti di supporto alla produzione (non fanno parte della build del gioco).

| Cartella | Contenuto |
|---|---|
| `scripts/` | Script singoli: rinomina asset, export batch, build automatiche |
| `radar/` | `radar.py`: avvisa quando due lavori toccano gli stessi file, confronta le PR aperte con l'elenco di chi usa modelli e scena (`/mnt/project-files/blocchi/elenco.md`), conta i numeri ripetuti e i documenti diversi tra i due rami. Legge e basta; serve `gh` |
| `pipelines/` | Pipeline multi-step (es. export Blender → engine, build + upload SteamPipe) |
| `ai/` | Prompt, template e workflow per tool AI (immagini, audio, codice, testi) |
| `balance/` | Controlli dei numeri di design: `check_weapons.py` verifica armi, consumabili e valuta da `design/mechanics/data/armi-oggetti.json`; `check_encounters.py` verifica gli incontri da `design/mechanics/data/incontri-*.json` (slice per default, o il file passato come argomento); `check_boss_budget.py` verifica stamina e danni di Wren contro i boss da `design/mechanics/data/bilancio-combattimento.json` |

**Convenzioni**
- Nomi file in `snake_case` con verbo: `export_sprites.py`, `build_release.sh`.
- Linguaggi preferiti: Python 3 e Bash/PowerShell; ogni script con commento d'uso in testa.
- Dipendenze Python in `requirements.txt` nella cartella dello strumento.
- `ai/`: un file per prompt riutilizzabile (`ai/prompts/<categoria>/<nome>.md`) con tool, parametri
  ed esempi di output; workflow (es. ComfyUI) come `.json` in `ai/workflows/`.
- Mai committare chiavi API: leggerle da variabili d'ambiente o `.env` (ignorato da git).
