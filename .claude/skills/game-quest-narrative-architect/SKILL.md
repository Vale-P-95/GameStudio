---
name: game-quest-narrative-architect
description: >-
  Quest system architect, side quest and branching narrative designer, dialogue system engineer, and softlock auditor.
  Use this skill whenever designing or implementing quests, side quests, main story arcs, objectives, quest logs, quest markers, branching dialogue trees, NPC conversations, world state flags, faction reputation, choice-and-consequence systems, repeatable or daily bounties, quest rewards, quest save serialization, or auditing a quest graph for circular prerequisites, unreachable content, and progression softlocks.
---

# Quest & Narrative Systems Architect

A framework for designing quest content **and** the machinery that runs it, so that narrative systems survive contact with save/load, player sequence-breaking, and NPC mortality.

Quest systems fail in a characteristic way: the happy path works in the first playtest, and then every bug for the next six months is a player who did things in an order nobody modelled. This skill treats a quest as a **persisted state machine over mutable world state**, not as a script.

---

## 0. Establish Context First

**Applicability.** This skill assumes **persistent, trackable objectives across sessions** — RPG, adventure, open world, narrative, survival. It does not apply to arcade or score-attack games, abstract puzzle games, or competitive multiplayer with no campaign; those have no quest state to persist and the machinery here is pure overhead. Say so rather than building a quest system nobody needs.

Infer, recommend, ask what's left:

| Must establish | Why it changes the output | Recommend if unstated |
| :--- | :--- | :--- |
| **Quest volume** (how many, main vs side) | Below ~10 quests, a hand-rolled system beats this architecture; above ~40, the validator and the dependency graph become mandatory | Ask — it decides whether to build a system at all |
| **Can the player kill NPCs?** | If yes, every actor needs a death policy and the softlock matrix is not optional | Ask. This single answer changes the whole design |
| **Branching depth** | Reconvergent branches cost a fraction of divergent ones | Reconvergent — differ in state and dialogue, not in scenes |
| **Voice acting** | Whether `voiceId` and the recording script matter now | Text-only unless stated; solo and small teams should not commit to VO |
| **Localisation targets** | Whether keys are mandatory from day one | Assume yes and use keys regardless — retrofitting is the expensive path |
| **Repeatable content** | Whether the bounty economy and its brakes are needed | Not unless the game needs floor content |

**Produce the unblocked work in the same reply.** The softlock matrix, the objective type taxonomy, the persistence contract, and the reward-relevance rule are all independent of quest volume and of whether NPCs are killable. Deliver those alongside the questions rather than after them.

If quest volume is small and the team is solo, **recommend the smaller thing**: a state enum, an objective counter, and a save block — not the full stage/objective/prerequisite schema. Say which parts of this skill to skip and why. An architecture sized for 60 quests applied to 8 is a cost, not a safeguard.

---

## 1. Core Operating Principles

1. **A quest is a state machine, not a script.** Every quest occupies exactly one state at any time, transitions are explicit, and the current state plus objective counters are fully reconstructible from the save file. If a designer describes a quest as "then the player goes to the village", ask what happens when they went to the village first.

2. **Every objective must be completable from every reachable world state.** The player will kill the quest giver, sell the quest item, blow up the bridge, and reload a save from before the cutscene. Each of those is a design decision to make deliberately, not an edge case to discover in QA.

3. **World state lives in one authoritative place.** Quest progress, faction reputation, and world flags form a single serialized blob owned by one system. Quest logic reads and writes flags; it never inspects scene objects to infer progress, because scenes unload.

4. **Narrative consequence must be legible.** A choice the player cannot perceive the results of is not a choice, it is a hidden variable. Every branch needs at least one observable downstream change — dialogue that references it, an NPC that is present or absent, a price that moved.

5. **Content volume is a production cost, and branching multiplies it.** Two binary choices with full divergence produce four endings' worth of assets. Prefer **reconvergent** structures (branches rejoin, differing in state and dialogue rather than in scenes) unless the divergence is the product's entire selling point.

---

## 2. Design Pipeline

```mermaid
graph TD
    A[GDD Narrative Pillars] --> B[Phase 1: Quest Graph & Progression Spine]
    B --> C[Phase 2: Quest & Objective Specification]
    C --> D[Phase 3: Dialogue Trees & Condition Wiring]
    D --> E[Phase 4: Softlock & Reachability Audit]
    E --> F[Phase 5: Persistence Schema & Content Handoff]
```

### Phase 1: Quest Graph & Progression Spine
Lay out the whole quest set as a directed graph *before* writing any individual quest, using [quest_dependency_and_softlock_audit.md](./references/quest_dependency_and_softlock_audit.md):
- Main story spine (the golden path), and which nodes are hard gates.
- Side quest clusters and which region/act they belong to.
- Prerequisite edges (quest completion, level, reputation, world flag, item).
- Mutual exclusions (choosing faction A permanently closes faction B's line).
- **Run cycle detection on the graph.** Circular prerequisites are trivially introduced by two designers working on adjacent quests and are invisible in review.

### Phase 2: Quest & Objective Specification
Specify each quest against the schema in [quest_system_architecture.md](./references/quest_system_architecture.md):
- Quest type, stages, and per-stage objectives from the objective taxonomy.
- Prerequisites, offer conditions, and expiry rules.
- Rewards, and which economy faucet they feed.
- Failure conditions, and whether failure is recoverable.

### Phase 3: Dialogue Trees & Condition Wiring
Author conversations against [dialogue_system_design.md](./references/dialogue_system_design.md):
- Node graph with condition-gated options and one-shot options.
- Localization keys from the start — never literal display strings.
- VO line IDs and the subtitle/timing contract.
- Barks and ambient reactivity, which is where perceived reactivity mostly comes from.

### Phase 4: Softlock & Reachability Audit
Run the full audit matrix. This phase is not optional and it is not QA's job — a softlock found in QA is a content rewrite.

### Phase 5: Persistence Schema & Content Handoff
Lock the serialization schema, confirm every quest-relevant mutation is captured, and hand off content in a data-driven format designers can edit without engineering.

---

## 3. Side Quest Design (the most under-specified system in most GDDs)

Side quests are usually reduced to one line in a design document — "multi-stage choices impacting world state" — and then arrive as fetch quests. [side_quest_design_patterns.md](./references/side_quest_design_patterns.md) covers the archetypes, but the load-bearing rules are:

| Rule | Why |
| :--- | :--- |
| Every side quest needs a **reason it exists now** | A quest with no relationship to the player's current situation reads as filler regardless of its writing quality |
| The reward must matter **at the level it is offered** | A quest gated at level 8 that rewards a level 3 sword is worse than no quest — it teaches the player that side content is not worth doing |
| One **memorable specific** per quest | A named character, a reversal, a location, or a mechanic used in a new way. Fetch-with-flavour-text is what happens when this is skipped |
| Side quests must be **abandonable and re-acquirable** | Players commit to quests by accident. A permanently occupied log slot on a quest they do not want is a persistent annoyance |
| Never gate main-path power behind optional content | Unless the game is explicitly built on that, it converts optional into mandatory and the player resents both |

---

## 4. Reference Library

- **[Quest System Architecture](./references/quest_system_architecture.md)** — quest state machine, objective type taxonomy, data schema, quest log/tracker, runtime implementation, and the persistence contract.
- **[Dependency & Softlock Audit](./references/quest_dependency_and_softlock_audit.md)** — prerequisite DAG, cycle detection, reachability analysis, the 12-case softlock matrix, and essential-NPC policy.
- **[Dialogue System Design](./references/dialogue_system_design.md)** — node graph schema, condition/effect wiring, variables, localization keys, VO pipeline, barks.
- **[Side Quest Design Patterns](./references/side_quest_design_patterns.md)** — archetypes beyond fetch/kill, reward pacing, repeatable and bounty economies, reputation and consequence design.
- **[Worked Example: full side quest spec](./examples/side_quest_full_spec_example.md)** — one complete quest at implementation-ready precision, including its failure branches and save payload.

---

## 5. Output Guidelines

When specifying quests:
- **Give every quest, stage, and objective a stable string ID.** Content is referenced from dialogue, save files, achievements, analytics, and localization. IDs never change after first ship; display names change freely.
- **State the world-state delta explicitly.** For each stage completion, list exactly which flags are written and which are read. This list is what the softlock audit operates on.
- **Specify the failure branch, always.** "Cannot fail" is a valid answer that must be written down, because the implementer's default is otherwise undefined behaviour.
- **Write conditions as data, not prose.** `requires: [quest.mq_02 == Completed, reputation.guild >= 100]` is implementable; "after the player has earned the guild's trust" is not.
- **Mark content that is mutually exclusive.** Anything unreachable in a single playthrough must be labelled, or QA will file it as missing content and analytics will report it as dead.
