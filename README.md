# GameStudio

Studio indie di una persona, con un obiettivo concreto: **pubblicare su Steam almeno un videogioco originale**, usando tutti gli strumenti utili (engine, AI per codice, arte e audio, automazioni).

## Stato (30/12/2026)

> La versione del gioco che si prova oggi è sul ramo [`claude/project-thread-so3ybj`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-so3ybj), non ancora unito a `main`. `main` non contiene i lavori più recenti sul porto e su Wren.

| Voce | Stato |
|---|---|
| Gioco | **Fantasy action RPG open world in 3D realistico**, con creature da mitologie e folklore di tutto il mondo ([ADR 0002](docs/decisions/0002-direzione-gioco.md)) |
| Engine | **Godot 4.7.2**, GDScript ([ADR 0001](docs/decisions/0001-engine.md)) |
| Fase | Primo scenario: il porto di The Narrows, con il protagonista Wren e le sue animazioni ([a che punto siamo](docs/ROADMAP.md)). Altre terre, creature e trama in pausa |
| Steam | **In pausa**: prima si crea il gioco |

## Piano in breve

1. **Setup** di repo, tool e PC: fatto ([SETUP_PC.md](docs/SETUP_PC.md))
2. **Concept**: bestiario, pitch definitivo, primi prototipi del combattimento
3. **Prototipo e vertical slice**: una piccola regione con poche creature e un boss
4. **Pre-produzione**: GDD completo, art bible, pipeline asset AI
5. **Produzione → Alpha → Beta**: gioco completo e rifinito
6. **Pubblicazione su Steam** (pagina, demo, lancio): **in pausa**, si riprende a gioco quasi finito

Dettagli e durate sono in [docs/ROADMAP.md](docs/ROADMAP.md).

## Cosa c'è già

- **Progetto Godot** alla radice (`project.godot`) con gli addon GdUnit4, Dialogue Manager, Phantom Camera, LimboAI e Terrain3D
- **Claude Code**: framework Claude Code Game Studios (49 agenti), circa 140 skill di game dev, plugin context7, playwright e security-guidance, MCP per Serena e Blender
- **Qualità**: lint e formattazione GDScript, test GdUnit4, CI su GitHub Actions
- **PC**: Git + LFS, VS Code, Godot, Blender con MCP, Krita, Material Maker; Higgsfield (piano Plus) collegato come connettore

## Struttura del repo

| Cartella | Contenuto |
|---|---|
| `design/` | Concept, meccaniche, livelli, narrativa, UI/UX |
| `src/` | Codice e scene del gioco (Godot) |
| `addons/` | Addon Godot di terze parti |
| `.claude/` | Agenti, skill, hook e regole di Claude Code |
| `production/` | Stato delle sessioni e materiale di produzione del framework |
| `assets/` | Arte 2D/3D, UI, font, VFX, asset generati da AI con registro |
| `audio/` | Musica, effetti, voci, ambienti |
| `tools/` | Script, pipeline, prompt e workflow AI |
| `marketing/` | Trailer, screenshot, press kit, social, devlog |
| `steam/` | Store page, achievement, config SteamPipe, documenti legali |
| `builds/` | Build locali (ignorate da git) |
| `docs/` | Roadmap, GDD, pitch, decisioni (ADR), tool, documentazione di terze parti |

## Documenti chiave

- [Roadmap](docs/ROADMAP.md)
- [Scelta dell'engine (ADR 0001)](docs/decisions/0001-engine.md) · [Direzione del gioco (ADR 0002)](docs/decisions/0002-direzione-gioco.md)
- [Ambiente di sviluppo sul PC](docs/SETUP_PC.md)
- [Mappa delle skill per disciplina](docs/SKILLS.md)
- Skill e plugin: [Claude Code](docs/third-party/claude-plugins.md) · [Addon Godot](docs/third-party/godot-addons.md) · [Lint, test e CI](docs/third-party/dev-tools.md)
- [Template GDD](docs/GDD_TEMPLATE.md) · [Template pitch](docs/PITCH_TEMPLATE.md)
- [Stack di tool e AI](docs/TOOLS.md)
- [Come si lavora nel repo](CONTRIBUTING.md)

## Primi passi

```bash
git lfs install                          # prima di aggiungere file binari
tools/scripts/setup_github.sh            # crea etichette e milestone M0–M5 su GitHub
tools/scripts/setup_github.sh --issues   # ...e anche le issue iniziali di M0/M1
```

## Contenuti generati da AI

Ogni asset creato con l'AI va registrato in [assets/ai-generated/AI_ASSET_LOG.md](assets/ai-generated/AI_ASSET_LOG.md) (tool, prompt, licenza). Serve per la dichiarazione dei contenuti AI richiesta da Steam e per verificare i diritti d'uso commerciale.
