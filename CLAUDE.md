# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through 49 coordinated Claude Code subagents.
Each agent owns a specific domain, enforcing separation of concerns and quality.

## Technology Stack

- **Engine**: Godot 4.7.2 (Forward+), see `docs/decisions/0001-engine.md`
- **Performance target**: stable 60 fps at 2560×1440 (16.7 ms even in the worst spots) on a GTX 1660 Super (D-086)
- **Language**: GDScript
- **Version Control**: Git with trunk-based development
- **Build System**: Godot export templates; CI in `.github/workflows/` (godot-ci 4.7.2)
- **Asset Pipeline**: Blender 5.3 → glTF → Godot; Krita, Material Maker; AI assets logged in `assets/ai-generated/AI_ASSET_LOG.md`
- **Game**: original realistic medieval-fantasy 3D open-world action RPG, no drawn outline (D-078), with creatures from world mythologies (`docs/decisions/0002-direzione-gioco.md`)

> **Note**: Engine-specialist agents exist for Godot, Unity, and Unreal with
> dedicated sub-specialists. Use the set matching your engine.

## Project Structure

@.claude/docs/directory-structure.md

## Engine Version Reference

<!-- ENGINE-REFERENCE-IMPORT: the line under this comment is engine-specific,
     and there is none until an engine is set. /setup-engine, the grow's record
     step and /project-settings (engine.name) write
     @docs/engine-reference/<engine>/VERSION.md here for the chosen engine. Skills
     that need the pinned version read that file on demand either way. -->


## Technical Preferences

`project.yaml` at the repo root is the primary config store — engine, specialists,
naming, platform, performance, modes. Skills resolve it via `resolve_config`
(see `.claude/docs/config-resolution.md`).

`.claude/docs/technical-preferences.md` is the **legacy fallback**, read on demand
when a key is absent from `project.yaml`. It is not imported here: before
`/setup-engine` runs it is almost entirely `[TO BE CONFIGURED]` placeholders, and
after it runs `project.yaml` holds the real values.

## Coordination Rules

@.claude/docs/coordination-rules.md

## Collaboration Protocol

**User-driven collaboration, not autonomous execution.**
Every task follows: **Question -> Options -> Decision -> Draft -> Approval**

- Agents MUST ask "May I write this to [filepath]?" before using Write/Edit tools
  (exempt: `active.md` appends, agent memory, a subagent's new file at the path
  its orchestrating skill named; see `.claude/rules/agent-memory.md`)
- Agents MUST show drafts or summaries before requesting approval
- Multi-file changes require explicit approval for the full changeset
- No commits without user instruction
- A skipped or dismissed question is not an answer: act on nothing, re-ask in
  plain text and wait
- Started outside this file's folder? Warn first: hooks, deny rules and the
  ask-first mode load only when Claude Code starts here

See `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md` for full protocol and examples.

> **First session?** Say "make me a game" (`/prototype`), or run `/start` to begin
> the guided onboarding flow.

## Coding Standards

@.claude/docs/coding-standards.md

## Context Management

Read `.claude/docs/context-management.md` on demand — it is a reference, not
session context. Two of its conventions are load-bearing and cited by name
elsewhere in the repo, so they are restated here rather than lost:

- **`production/session-state/active.md` is the session checkpoint.** The file is
  the memory, not the conversation. Read it first after any compaction, crash, or
  `/clear`.
- **Helpers in `.claude/scripts/` emit observations, never verdicts.** A script
  that scores or judges will eventually contradict a mode or override it cannot
  see. (Cited by `artifact-check.sh` and `adr-dep-graph.sh`.)

## Note per questo repository (GameStudio)

- Comunica con l'utente in italiano.
- Per sapere a che punto è una terra o un argomento leggi solo la sua pagina in `docs/stato/` (indice: `docs/stato/README.md`), e aggiornala quando finisci.
- Il framework Claude Code Game Studios (CCGS, v1.3.0, licenza MIT: `docs/ccgs/LICENSE-claude-code-game-studios`)
  convive con le altre skill in `.claude/skills/` (mappa per disciplina: `docs/SKILLS.md`).
- Il repository ha già cartelle proprie: `assets/`, `audio/`, `design/`, `docs/`, `marketing/`, `steam/`, `tools/`, `builds/`, `src/`.
  Usale insieme alla struttura descritta in `.claude/docs/directory-structure.md`; non spostare né rinominare file esistenti senza chiedere.
- La pubblicazione su Steam è rimandata: le skill di release e lancio non servono finché l'utente non lo chiede.
- Guida originale del framework: `docs/ccgs/README.md`. Per iniziare: `/start`.
- **Prompt Higgsfield (regola di Valerio, vale per ogni sessione).** Ogni prompt per Higgsfield, che sia immagine, video, render o modello 3D,
  deve essere estremamente dettagliato in ogni aspetto: soggetto, taglia e proporzioni, anatomia, materiali e superfici, tratti distintivi,
  posa e azione, ambientazione, luce, inquadratura e obiettivo, stile, movimento e durata per i video, vincoli (niente testo, loghi o design esistenti).
  Prima di scriverlo, raccogli e usa le informazioni già prodotte dalle altre sessioni di sviluppo: scheda della creatura in `design/bestiary/bestiario.md`,
  trama e lore in `design/narrative/`, stile grafico in `design/art/` (modello di prompt in `design/art/esplorazione-stile.md`), concept già approvati
  in `assets/art/concept/`. Registra ogni asset generato con il prompt completo in `assets/ai-generated/AI_ASSET_LOG.md`, e stima i crediti prima di generare.
  **Modello e struttura (regola di Valerio, 28/12/2026):** `gpt_image_2_6` per le tavole del porto e di Wren, `muse_image_2_0` (0,25 crediti) per le prove economiche; altre creature e terre si concordano quando si riprendono (D-085); nessuna riserva di crediti (30/12/2026), prima di generare un video si chiede a lui; niente immagini superflue, più viste e dettagli in una sola tavola. Struttura del brief, modelli per tipo e controlli: `design/art/guida-prompt-higgsfield.md`.

## Regole condivise per tutte le sessioni (regola di Valerio)

Le regole che le sessioni condividono stanno in un solo posto, per non duplicarle qui:

- **[docs/COORDINATION.md](docs/COORDINATION.md)**: chi possiede cosa, quale documento vince in caso di conflitto, come si propone una modifica a un file altrui, convenzioni (lingua, nomi, branch, commit, PR), checklist di inizio e fine compito, regole per Higgsfield e per il PC.
- **[docs/DECISIONS.md](docs/DECISIONS.md)**: decisioni già prese da Valerio, proposte aperte e conflitti noti.
- **[docs/REGOLE.md](docs/REGOLE.md)**: tutte le regole date da Valerio (merge, skill, coerenza, Higgsfield, qualità 3D, consumi). Ogni sessione lo legge prima di ogni compito.
- **[docs/SKILLS.md](docs/SKILLS.md)**: quali skill usare per ogni disciplina. Le skill si **eseguono** (passi, modelli, script), non si leggono soltanto, e il riepilogo finale le elenca.

- **[docs/TECNICHE.md](docs/TECNICHE.md)**: indice di tutte le tecniche del gioco divise per argomento (pioggia, acqua, vento, cielo, luce, superfici, piante, Wren, animazioni, fisica, fluidità…); le schede stanno in `docs/tecniche/<argomento>.md`. **Regola di Valerio (25 e 28/12/2026): chi aggiunge, cambia o scarta una tecnica aggiorna la sua scheda nella stessa PR**, poi lancia `python3 tools/tecniche/tecniche.py genera`. Prima di provarne una, controlla nell'indice che non sia già stata scartata. Errori e correzioni vanno in [docs/ERRORI.md](docs/ERRORI.md).
- **[docs/IDEAS.md](docs/IDEAS.md)**: registro delle idee e ispirazioni tratte da altri giochi (mai copiate), con destinatario, priorità e stato. Consultalo prima di lavorare sulla tua area e aggiorna lo stato con una PR.

Prima di ogni compito leggi COORDINATION.md (§1 e §8) e DECISIONS.md. Chi aggiunge o rimuove una skill aggiorna `docs/SKILLS.md` nella stessa pull request.
