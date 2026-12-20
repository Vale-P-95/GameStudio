# GameStudio

Studio indie di una persona, con un obiettivo concreto: **pubblicare su Steam almeno un videogioco originale**, usando tutti gli strumenti utili (engine, AI per codice, arte e audio, automazioni).

## Stato

| Voce | Stato |
|---|---|
| Fase attuale | 0: setup dello studio e degli strumenti |
| Engine | **Decisione aperta**: raccomandato Godot 4 ([ADR 0001](docs/decisions/0001-engine.md)) |
| Concept di gioco | Da definire: 3 pitch a confronto ([template](docs/PITCH_TEMPLATE.md)) |

## Piano in breve

1. **Setup** di repo, tool gratuiti e Git LFS
2. **Concept**: 3 pitch e prototipi da una settimana, poi la scelta di uno
3. **Prototipo e vertical slice**
4. **Pre-produzione**: GDD completo, art bible, pipeline asset AI
5. **Produzione → Alpha → Beta**: gioco completo e rifinito
6. **Pubblicazione su Steam** (pagina, demo, lancio): **in pausa**, si riprende a gioco quasi finito

Priorità attuale: **creare il gioco**. Dettagli e durate sono in [docs/ROADMAP.md](docs/ROADMAP.md).

## Struttura del repo

| Cartella | Contenuto |
|---|---|
| `design/` | Concept, meccaniche, livelli, narrativa, UI/UX |
| `src/` | Progetto dell'engine (struttura interna in base all'engine scelto) |
| `assets/` | Arte 2D/3D, UI, font, VFX, asset generati da AI con registro |
| `audio/` | Musica, effetti, voci, ambienti |
| `tools/` | Script, pipeline, prompt e workflow AI |
| `marketing/` | Trailer, screenshot, press kit, social, devlog |
| `steam/` | Store page, achievement, config SteamPipe, documenti legali |
| `builds/` | Build locali (ignorate da git) |
| `docs/` | Roadmap, GDD, pitch, decisioni (ADR), tool |

## Documenti chiave

- [Roadmap](docs/ROADMAP.md)
- [Scelta dell'engine (ADR 0001)](docs/decisions/0001-engine.md)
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
