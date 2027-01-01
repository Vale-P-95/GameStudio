# Il repository: come è fatto e quali limiti ha

Si apre quando serve sapere dove va una cosa o quanto spazio c'è. Chi possiede ogni cartella e le convenzioni (rami, commit, PR) stanno in [COORDINATION.md](COORDINATION.md); le skill in [SKILLS.md](SKILLS.md). Dati letti l'01/01/2027.

Specifiche del PC, abbonamenti e programmi installati non stanno qui, perché il repository è pubblico: sono nel file privato `riferimento/pc-abbonamenti-programmi.md` della cartella condivisa del progetto.

## 1. In breve

- `Vale-P-95/GameStudio`, **pubblico**. Ramo principale: `main`.
- Il gioco attuale è nel ramo `claude/project-thread-so3ybj`, non ancora in `main` ([stato](stato/README.md)).
- I file pesanti (immagini, modelli, audio, video, librerie native) stanno in **Git LFS**; l'elenco dei tipi è in `.gitattributes`.

## 2. Cartelle

| Cartella | Che cosa contiene |
| --- | --- |
| `src/` | Codice e scene del gioco |
| `assets/` | Modelli, texture, immagini; concept in `assets/art/concept/`, asset generati registrati in `assets/ai-generated/` |
| `audio/` | Suoni e musiche |
| `design/` | Documenti di design: arte, audio, livelli, interfaccia; le parti della fase iniziale sono superate |
| `docs/` | Regole, decisioni, stato, tecniche, ricerche, errori |
| `tests/` | Prove automatiche |
| `tools/` | Script per Blender, Godot, CI e pipeline |
| `addons/` | Componenti di terze parti per Godot |
| `prototypes/`, `production/` | Prototipi; prove e gestione della produzione |
| `marketing/`, `steam/` | Fermi fino alla pubblicazione |
| `builds/`, `reports/`, `research_notes/`, `locale/` | Esportazioni, rapporti, appunti, traduzioni |
| `.claude/`, `.github/` | Skill e agenti; controlli automatici |

## 3. Limiti

| Limite | Valore | Che cosa comporta |
| --- | --- | --- |
| Repository pubblico | tutto ciò che si carica è visibile e resta nella storia | Niente dati personali, percorsi del PC, crediti, spese o materiali senza licenza di ridistribuzione |
| File normale in Git | GitHub rifiuta oltre 100 MB | I file pesanti passano da LFS |
| Spazio LFS | non scende mai, anche cancellando | Si caricano solo versioni finali. Numeri e soglie: [spazio-github](stato/spazio-github.md) |
| Traffico LFS | 10 GiB al mese | Prima di scaricare si usa la copia condivisa ([REGOLE](REGOLE.md) §4.11) |
| Scritture dalle sessioni cloud | non si cancellano né si riscrivono i rami altrui | La pulizia della storia si fa con Valerio |

## 4. Controlli automatici

In `.github/workflows/`: `godot-ci.yml` (gioco e test), `gdscript-lint.yml` (stile del codice), `tecniche.yml` (indice delle tecniche). Non si unisce con un controllo rosso.
