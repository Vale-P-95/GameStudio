# Ambiente di sviluppo sul PC

Stato al 20/12/2026. Il PC di sviluppo è Windows; il progetto è clonato in `C:\Dev\GameStudio`.

## Software installato

| Software | Versione | Dove / note |
|---|---|---|
| Git + Git LFS | 2.55 | LFS attivo per gli asset binari (`.gitattributes`) |
| Visual Studio Code | 1.151 | Editor di codice |
| Godot | 4.7.2 | `C:\Godot`. Restare sulla 4.7.x: LimboAI 1.8.1 non funziona con la 4.8 |
| Blender | 5.3.1 | Con l'add-on MCP ufficiale di Blender Lab: Claude Code controlla Blender (server `blender` in `.mcp.json`). Procedura e problemi noti in [tools/blender-mcp.md](tools/blender-mcp.md) |
| Krita | 5.3.5 | Con il plugin AI Diffusion, ma **senza motore** di generazione (rimandato) |
| Material Maker | 1.8 | Texture procedurali per i modelli 3D |
| uv | — | Serve a Serena e al Blender MCP |
| RTK | — | Comprime l'output dei comandi per risparmiare token (impostazioni utente di Claude Code) |
| ccusage | — | Si avvia con `npx ccusage@latest`, mostra token e costi di Claude Code |

## Servizi collegati

| Servizio | Piano | Uso |
|---|---|---|
| Higgsfield | vedi il riferimento privato ([REPOSITORY](REPOSITORY.md)) | Collegato a Claude come connettore: immagini e video AI (concept, animazioni di prova, materiale social). Registrare ogni asset in `assets/ai-generated/AI_ASSET_LOG.md` |
| GitHub | — | Repo `Vale-P-95/GameStudio`, CI con GitHub Actions |

## Claude Code nel repo

Tutto è documentato in `docs/third-party/`:

- **Framework Claude Code Game Studios** (PR 3): 49 agenti, skill di workflow e hook in `.claude/` ([docs/ccgs/README.md](ccgs/README.md)).
- **Skill di game dev** (PR 2, 4, 6): router, Godot, discipline, generi, open world, combattimento, boss, quest, inventario, IA ([claude-plugins.md](third-party/claude-plugins.md)).
- **Plugin e MCP:** context7, playwright, security-guidance (plugin ufficiali), Serena (sola lettura), Blender MCP.
- **Addon Godot** (PR 7): GdUnit4, Dialogue Manager, Phantom Camera, Aseprite Wizard, LimboAI, Terrain3D ([godot-addons.md](third-party/godot-addons.md)).
- **Lint, test e CI** (PR 4): gdtoolkit, pre-commit, GdUnit4, godot-ci ([dev-tools.md](third-party/dev-tools.md)).

## Esclusi o rimandati

| Strumento | Stato | Motivo |
|---|---|---|
| Superpowers | Escluso | Si sovrappone al flusso di Claude Code Game Studios |
| Krita MCP | Escluso | Non necessario per ora |
| ArmorPaint | Rimandato | Material Maker basta per iniziare |
| Motore AI di Krita | Rimandato | Da installare quando serve generare in locale |
| Godot-MCP | Rimandato | Richiede Godot .NET e C# |
