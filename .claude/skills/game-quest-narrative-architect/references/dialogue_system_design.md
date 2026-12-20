# Dialogue System Design

Schema and production rules for branching conversations, condition wiring, and the voice-over pipeline.

---

## 1. Node Graph Schema

A conversation is a directed graph of **nodes** (something a character says) connected by **options** (something the player chooses) or by automatic transitions.

```jsonc
{
  "conversationId": "dlg_veran_terms",
  "speakerDefault": "npc_creditor_veran",
  "entryNode": "n_open",

  "nodes": [
    {
      "nodeId": "n_open",
      "speaker": "npc_creditor_veran",
      "lineKey": "dlg.veran.terms.open",          // localization key, never literal text
      "voiceId": "vo_veran_terms_001",            // stable VO asset id
      "emotion": "wary",                          // drives facial/animation selection
      "conditions": [],                            // node-level gate; skipped if unmet
      "onEnter": [],                               // effects fired when the line plays
      "options": [
        {
          "optionId": "opt_ask_amount",
          "lineKey": "dlg.veran.terms.opt_amount",
          "next": "n_amount",
          "once": true                             // disappears after being chosen
        },
        {
          "optionId": "opt_intimidate",
          "lineKey": "dlg.veran.terms.opt_intimidate",
          "next": "n_intimidated",
          "conditions": [ { "type": "Stat", "key": "might", "min": 14 } ],
          "showWhenUnmet": true,                   // visible but disabled, with the reason
          "unmetHintKey": "dlg.common.requires_might"
        },
        {
          "optionId": "opt_leave",
          "lineKey": "dlg.common.leave",
          "next": null                             // null terminates the conversation
        }
      ]
    },
    {
      "nodeId": "n_intimidated",
      "speaker": "npc_creditor_veran",
      "lineKey": "dlg.veran.terms.intimidated",
      "voiceId": "vo_veran_terms_014",
      "onEnter": [
        { "type": "SetFlag", "key": "sq_debt.resolved_by_force", "value": true },
        { "type": "AdvanceObjective", "quest": "sq_blacksmith_debt", "objective": "obj_intimidate" },
        { "type": "Reputation", "faction": "riverhold", "delta": -10 }
      ],
      "options": [ { "optionId": "opt_end", "lineKey": "dlg.common.done", "next": null } ]
    }
  ]
}
```

### 1.1 `showWhenUnmet` is a design decision, not a detail

| Setting | Player experience |
| :--- | :--- |
| Hidden when unmet | Player never learns the option existed. Cleanest UI, zero build feedback. |
| **Visible but disabled with a reason** | Player learns that Might 14 would have opened a path. Teaches the build system and makes stats feel meaningful. |
| Visible and selectable, fails on attempt | Feels like a bug unless the failure is itself content. |

The middle option is why players in *Disco Elysium* or *Fallout: New Vegas* talk about their builds. Hiding gated content makes character investment invisible. Default to visible-and-disabled for skill gates, hidden for spoiler gates.

### 1.2 Structure: hub-and-spoke, not trees

A literal tree doubles node count per depth level and is unaffordable past depth 4. Real conversations use a **hub**: a central node the player returns to after each branch, with `once: true` options that peel away as they are used.

```mermaid
graph TD
    HUB[n_hub: What do you want?] --> A[n_ask_debt]
    HUB --> B[n_ask_smith]
    HUB --> C[n_ask_town]
    A --> HUB
    B --> HUB
    C --> HUB
    HUB --> EXIT[Leave]
    HUB --> RES[n_resolve: gated, ends conversation]
```

Cost comparison for equivalent player-perceived depth:

| Structure | Nodes for 4 topics × 2 follow-ups | Notes |
| :--- | :--- | :--- |
| Full tree | 2⁴ = 16 leaf paths, ~30 nodes | Most never seen |
| Hub-and-spoke | 1 hub + 4 topics + 8 follow-ups = 13 | Every node reachable, all content used |

---

## 2. Conditions and Effects

Both must be **data**, evaluated by a generic interpreter. The moment a condition becomes a C# method, designers need a programmer to write dialogue.

### 2.1 Condition types

| Type | Payload | Example |
| :--- | :--- | :--- |
| `Flag` | key, equals / min / max | `sq_debt.terms_known == true` |
| `QuestState` | questId, equals | `sq_blacksmith_debt == Active` |
| `QuestStage` | questId, min / equals | `mq_03 stage >= 2` |
| `PlayerLevel` | min / max | `level >= 6` |
| `Stat` | key, min | `might >= 14` |
| `Item` | itemId, min count | has 500 gold |
| `Reputation` | faction, min / max | `riverhold >= 25` |
| `TimeOfDay` | range | night only |
| `OptionChosen` | conversationId, optionId | referenced a past choice |
| `Not` / `AnyOf` / `AllOf` | nested conditions | composition |

### 2.2 Effect types

| Type | Payload |
| :--- | :--- |
| `SetFlag` | key, value |
| `AdvanceObjective` | quest, objective, amount |
| `StartQuest` / `CompleteQuest` / `FailQuest` | questId |
| `GiveItem` / `TakeItem` | itemId, count |
| `Reputation` | faction, delta |
| `PlayCutscene` / `PlayAnimation` | assetId |
| `SetRelationship` | npcId, delta |
| `UnlockCodex` | entryId |

**Effects must be idempotent or guarded.** A node the player can re-enter that fires `GiveItem` on every entry is an infinite item duplication exploit, and dialogue is the most common place it appears. Either mark the option `once: true` or gate the effect behind a flag it also sets.

### 2.3 The `OptionChosen` condition is what makes reactivity cheap

Recording that the player was rude in act 1 costs one flag. Referencing it in act 3 costs one gated line. This is by far the highest ratio of perceived reactivity to production cost in narrative design — far higher than branching scenes.

---

## 3. Localization From Day One

**Never write a display string into a dialogue node.** Retrofitting localization onto a shipped dialogue database is a multi-week task that touches every file, and it is always underestimated.

| Rule | Reason |
| :--- | :--- |
| Nodes store keys; a string table resolves them | Single source of truth per language |
| Key format `dlg.<speaker>.<scene>.<slug>` | Sortable, greppable, diffable |
| Keys are immutable after first translation | Changing a key orphans every translation of it |
| Changing English text requires a **new** key or a version bump | Otherwise translators never learn the line changed and ship stale text |
| Never concatenate translated fragments | Word order differs by language; `"You have " + n + " items"` is unlocalizable |
| Use named placeholders: `"You owe {amount} to {creditor}"` | Positional `{0} {1}` cannot be reordered by the translator |
| Budget 30–40% text expansion from English | German and Turkish run long; UI that fits English exactly will clip |
| Ship a pseudo-localization build | `[!!! Ÿöü öwé {amount} !!!]` exposes hardcoded strings and clipping before translation starts |

### 3.1 Gendered and pluralized text

Player-authored names and variable counts break naive templates. Turkish, Russian, Polish, and Arabic need plural forms English does not have.

```jsonc
{
  "key": "quest.pelts.progress",
  "en": { "one": "{count} pelt collected", "other": "{count} pelts collected" },
  "tr": { "other": "{count} post toplandı" },
  "ru": { "one": "...", "few": "...", "many": "...", "other": "..." }
}
```

Use ICU MessageFormat or the engine's equivalent. Do not invent a plural scheme; the CLDR categories differ per language and a hand-rolled `if (n == 1)` is wrong for most of them.

---

## 4. Voice-Over Pipeline

### 4.1 Asset identity

Every line needs a stable `voiceId` assigned **at authoring time**, before any recording. Naming convention:

```
vo_<speaker>_<scene>_<index>
vo_veran_terms_014
```

Do not derive the filename from the line text or from the node id. Line text changes during editing; node ids get refactored. The `voiceId` is the contract with the audio department and must survive both.

### 4.2 Recording script export

The dialogue database is the source of truth; the recording script is generated from it, never maintained by hand.

| Column | Purpose |
| :--- | :--- |
| `voiceId` | Filename the actor's take becomes |
| Character | Casting |
| Line text | What to read |
| Emotion / direction | `wary`, `resigned`, `shouting over rain` |
| Context | What the player just said, so delivery lands |
| Branch note | "Player chose to threaten him" |
| Max duration | Hard limit if the line plays over a fixed animation |

The **context column** is the one that gets omitted and it is the one that determines whether a session needs re-recording. An actor reading a list of disconnected lines cannot infer tone.

### 4.3 Placeholder audio from the start

Generate TTS for every line as soon as it is written, and ship it in internal builds. Reasons:

- Timing problems surface immediately: lines that overrun their animation, conversations that outlast the scene.
- Missing lines become audible rather than silently skipped.
- The team plays the game with dialogue pacing from week one, which changes writing decisions.

Regenerate on every text change, automatically. A manual regeneration step will not be run.

### 4.4 Subtitle contract

| Requirement | Value |
| :--- | :--- |
| Speaker attribution | Always, with off-screen source marked: `[Veran (upstairs)]` |
| Reading speed | Minimum 1.5 s per line, and never faster than ~20 characters/second |
| Line length | Max ~42 characters per line, max 2 lines on screen |
| Sync | Subtitle appears with the first phoneme, not before |
| Non-speech audio | Captioned when gameplay-relevant: `[door unlatches behind you]` |
| Skip behaviour | Skipping audio must also advance the subtitle; a subtitle left on screen after skipping reads as a bug |

---

## 5. Barks and Ambient Reactivity

Barks — short unprompted lines triggered by world state — deliver most of a game's *felt* reactivity for a fraction of the cost of branching scenes.

```jsonc
{
  "barkSetId": "bark_riverhold_guards",
  "cooldownSeconds": 45,
  "perActorCooldownSeconds": 180,
  "entries": [
    { "lineKey": "bark.guard.debt_resolved",
      "conditions": [ { "type": "Flag", "key": "sq_debt.resolved_by_force", "equals": true } ],
      "weight": 3, "maxPlaysPerSave": 2 },
    { "lineKey": "bark.guard.generic_greet", "conditions": [], "weight": 1 }
  ]
}
```

Four rules make barks work instead of grating:

1. **Specific beats generic.** Weight condition-matching lines far above generic ones, so the player hears the reactive line first.
2. **`maxPlaysPerSave` on every specific line.** A pointed reference is delightful once and infuriating on the fifth repeat. This single field is the difference between "the town remembers what I did" and the arrow-to-the-knee problem.
3. **Two cooldowns: global and per-actor.** Without the per-actor cooldown, walking past a guard post triggers five guards simultaneously.
4. **Never bark over a conversation or a critical audio cue.** Barks are the lowest priority in the audio mix and must duck.

---

## 6. Common Mistakes

| Mistake | Consequence |
| :--- | :--- |
| Literal display strings in nodes | Localization retrofit costs weeks and misses lines |
| Conditions implemented as code | Designers blocked on engineering for every line |
| Un-guarded `GiveItem` on a re-enterable node | Item duplication exploit |
| Deep trees instead of hubs | Exponential content cost, most of it never seen |
| `voiceId` derived from node id or line text | Every text edit orphans a recorded asset |
| No placeholder audio | Timing failures discovered after recording is locked |
| Hiding all skill-gated options | Character build investment becomes invisible |
| No `maxPlaysPerSave` on barks | The one line every player mocks in reviews |
| Choices with no observable consequence | Players correctly conclude the choices are fake |
| Dialogue that mutates state without writing a flag | The change is lost on reload |
