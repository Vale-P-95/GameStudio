# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through 49 coordinated Claude Code subagents.
Each agent owns a specific domain, enforcing separation of concerns and quality.

## Technology Stack

- **Engine**: Godot 4.7.2 (Forward+), see `docs/decisions/0001-engine.md`
- **Language**: GDScript
- **Version Control**: Git with trunk-based development
- **Build System**: Godot export templates; CI in `.github/workflows/` (godot-ci 4.7.2)
- **Asset Pipeline**: Blender 5.3 → glTF → Godot; Krita, Material Maker; AI assets logged in `assets/ai-generated/AI_ASSET_LOG.md`
- **Game**: original stylized 3D fantasy open-world action RPG with creatures from world mythologies (`docs/decisions/0002-direzione-gioco.md`)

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
- Il framework Claude Code Game Studios (CCGS, v1.3.0, licenza MIT: `docs/ccgs/LICENSE-claude-code-game-studios`)
  convive con le 46 skill di awesome-gamedev-agent-skills in `.claude/skills/` (vedi `.claude/skills/README.md`).
- Il repository ha già cartelle proprie: `assets/`, `audio/`, `design/`, `docs/`, `marketing/`, `steam/`, `tools/`, `builds/`, `src/`.
  Usale insieme alla struttura descritta in `.claude/docs/directory-structure.md`; non spostare né rinominare file esistenti senza chiedere.
- La pubblicazione su Steam è rimandata: le skill di release e lancio non servono finché l'utente non lo chiede.
- **Regola per i prompt Higgsfield (Valerio, 20/12/2026), valida per tutte le sessioni.** Ogni prompt per generare immagini,
  video o render/modelli 3D deve essere super dettagliato in ogni aspetto (stile, soggetto, anatomia, materiali, posa, ambiente,
  luce, inquadratura, vincoli) e deve attenersi alle informazioni delle altre sessioni di sviluppo: scheda del bestiario
  (`design/bestiary/`), narrativa (`design/narrative/`), art direction (`design/art/art-direction.md`) e meccaniche
  (`design/mechanics/`). Prima di scrivere il prompt si leggono quei documenti; ogni generazione va registrata in
  `assets/ai-generated/AI_ASSET_LOG.md`. Modello di prompt: `design/art/art-direction.md`, sezione 5.
- Guida originale del framework: `docs/ccgs/README.md`. Per iniziare: `/start`.
- **Prompt Higgsfield (regola di Valerio, vale per ogni sessione).** Ogni prompt per Higgsfield, che sia immagine, video, render o modello 3D,
  deve essere estremamente dettagliato in ogni aspetto: soggetto, taglia e proporzioni, anatomia, materiali e superfici, tratti distintivi,
  posa e azione, ambientazione, luce, inquadratura e obiettivo, stile, movimento e durata per i video, vincoli (niente testo, loghi o design esistenti).
  Prima di scriverlo, raccogli e usa le informazioni già prodotte dalle altre sessioni di sviluppo: scheda della creatura in `design/bestiary/bestiario.md`,
  trama e lore in `design/narrative/`, stile grafico in `design/art/` (modello di prompt in `design/art/esplorazione-stile.md`), concept già approvati
  in `assets/art/concept/`. Registra ogni asset generato con il prompt completo in `assets/ai-generated/AI_ASSET_LOG.md`, e stima i crediti prima di generare.
