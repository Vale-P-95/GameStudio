# Quest System Architecture

The state machine, data schema, runtime, and persistence contract for a quest system that survives save/load and out-of-order play.

---

## 1. The Quest State Machine

```mermaid
stateDiagram-v2
    [*] --> Locked
    Locked --> Available : All prerequisites satisfied
    Available --> Locked : Prerequisite invalidated (rep dropped, NPC died)
    Available --> Active : Player accepts
    Available --> Expired : Offer window closed

    Active --> ReadyToTurnIn : All required objectives complete
    Active --> Failed : Failure condition triggered
    Active --> Expired : Time limit elapsed
    Active --> Available : Player abandons (if abandonable)

    ReadyToTurnIn --> Active : Objective invalidated (escort target died)
    ReadyToTurnIn --> Completed : Turn-in interaction
    ReadyToTurnIn --> Failed : Failure condition triggered
    ReadyToTurnIn --> Expired : Time limit elapsed

    Completed --> Available : Repeatable, cooldown elapsed
    Completed --> [*]
    Failed --> [*]
    Expired --> [*]
```

### 1.1 Why `ReadyToTurnIn` must be its own state

Collapsing "objectives done" into `Completed` makes the extremely common "now return to the quest giver" structure impossible to express, and it forces reward granting to happen at objective completion rather than at turn-in. Keeping them separate also gives the quest marker system a clean signal for the *return* arrow.

### 1.1a `Blocked` — the state between "broken" and "resolved"

Add an eighth state: **`Blocked`**, meaning *the objectives are currently unreachable, but the outcome has not been decided yet.*

```
Active ──> Blocked ──> Active          (obstruction cleared)
                  └──> ReadyToTurnIn   (an alternative path satisfied it)
                  └──> Failed          (grace period elapsed)
```

`blockedReason` is a small enum: `GiverDead`, `TargetDead`, `TargetMissing`, `ItemDestroyed`, `AreaInaccessible`, `WorldChanged`.

**Why this beats resolving immediately.** Without `Blocked`, every actor death and item loss must apply its policy the instant it happens, which forces two bad choices: fail the quest immediately (harsh, and often wrong — the player may have another route), or silently do nothing (the softlock). `Blocked` gives you a third option:

- The quest log **shows the player why it stalled**, instead of leaving an objective that cannot be completed and no explanation.
- A `blockedGraceHours` window lets the situation recover on its own — a respawning target, a reopened area, a successor NPC arriving.
- Resolution becomes a deliberate, designed transition rather than an event-handler side effect.

Serialize `blockedReason` alongside the state. Note that `Blocked` is **not** terminal and must never be confused with `Failed`: a blocked quest still occupies a log slot and still deserves a marker.

### 1.2 Why `Failed` and `Expired` are distinct from each other and from `Locked`

| State | Meaning | Re-offerable? |
| :--- | :--- | :--- |
| `Locked` | Never started, prerequisites unmet | Yes, when prerequisites are met |
| `Available` | Never started, offerable now | — |
| `Failed` | Started and lost through player action | **No** — re-offering a quest the player already lost destroys the weight of failing |
| `Expired` | Window closed, with or without acceptance | No (unless explicitly seasonal/repeatable) |
| `Completed` | Turned in | Only if `IsRepeatable` |

Merging `Failed` into `Locked` is the single most common quest-state modelling error. The symptom is an NPC cheerfully offering the player a rescue quest for someone who died in the previous attempt.

### 1.3 Reward idempotency

**Grant rewards exactly once, on the transition into `Completed`, and record that the grant happened in the same save write as the state change.** If rewards are granted before the state write and the game crashes in between, the player reloads with the reward and the quest still turn-in-able — a duplication exploit that reaches speedrun forums within a week of launch.

```csharp
private void TransitionToCompleted(QuestRuntime quest) {
    if (quest.State == QuestState.Completed) return;   // idempotent guard

    quest.State = QuestState.Completed;
    quest.TurnedInCount++;
    quest.RewardsGranted = false;                       // written to save as part of state

    GrantRewards(quest);                                // may fail (full inventory)
    quest.RewardsGranted = true;

    _saveService.RequestFlush();                        // single write covering both facts
    EventBus.Publish(new QuestCompletedEvent(quest.Id));
}
```

On load, any quest with `State == Completed && !RewardsGranted` re-runs `GrantRewards`. Overflow rewards route to the mail/overflow buffer rather than being silently dropped.

---

## 2. Objective Type Taxonomy

Nine types cover essentially all quest content. Anything not expressible here is usually a scripted sequence wearing a quest costume.

| Type | Payload | Progress source | Notes |
| :--- | :--- | :--- | :--- |
| `Kill` | target id/tag, count, optional qualifier (weapon, location, condition) | `EnemyKilledEvent` | Qualifiers ("without taking damage") need explicit reset semantics on failure |
| `Collect` | item id, count, `consumeOnTurnIn` | `InventoryChangedEvent` | **Must evaluate retroactively** — see §4.2 |
| `Deliver` | item id, recipient npc id | Interaction | Item must be flagged non-sellable while the quest is active |
| `Reach` | zone/trigger id | `ZoneEnteredEvent` | Also fires from teleport/fast-travel, not just walking |
| `Interact` | target object/npc id, count | Interaction | Distinguish "talk to" from "talk to about X" (dialogue node id, not npc id) |
| `Escort` | npc id, destination, survival requirement | Tick + `EntityDiedEvent` | The classic failure source; see softlock audit |
| `Survive` | duration or wave count, arena id | Tick | Needs an explicit "what if the player leaves the arena" rule |
| `Craft` | recipe id, count | `ItemCraftedEvent` | Must not accept items crafted before acceptance unless intended |
| `Choose` | option set | Dialogue/UI selection | Not a progress counter — a branch selector that writes a flag |

### 2.1 Objective composition

```
Quest
 └── Stage[]                      ordered; only one stage is current
      ├── Objective[]             evaluated concurrently within the stage
      ├── completionMode          AllRequired | AnyOne | Count(n of m)
      └── onComplete: FlagWrite[]
```

- **Optional objectives** live in the stage but do not gate advancement; they modify the reward. Mark them clearly in the log or players read them as bugs.
- **`AnyOne` stages** are how you express "solve this however you like" (bribe / intimidate / sneak). This is where perceived player agency actually comes from, and it costs one extra objective row.
- **Hidden objectives** (revealed only when triggered) need a `revealCondition`, otherwise the log shows the player content they should not know.

---

## 3. Data Schema

Author quests as data assets, never as code. Designers must be able to add a quest without a programmer.

```jsonc
{
  "questId": "sq_blacksmith_debt",          // stable forever; never reuse or rename
  "type": "Side",                            // Main | Side | Repeatable | Bounty | Event
  "titleKey": "quest.sq_blacksmith_debt.title",   // localization keys, not literals
  "summaryKey": "quest.sq_blacksmith_debt.summary",
  "region": "riverhold",
  "recommendedLevel": 8,

  "prerequisites": [
    { "type": "QuestState", "questId": "mq_02_arrival", "equals": "Completed" },
    { "type": "PlayerLevel", "min": 6 },
    { "type": "Flag", "key": "faction.guild.reputation", "min": 25 }
  ],

  "offer": {
    "giverNpcId": "npc_smith_hala",
    "dialogueEntryNode": "dlg_smith_debt_offer",
    "isAbandonable": true,
    "expiry": { "type": "None" }            // None | PlaytimeSeconds | AfterQuest | GameDays
  },

  "stages": [
    {
      "stageId": "s1_learn_the_terms",
      "descriptionKey": "quest.sq_blacksmith_debt.s1",
      "completionMode": "AllRequired",
      "objectives": [
        { "objectiveId": "obj_talk_creditor", "type": "Interact",
          "target": "npc_creditor_veran", "dialogueNode": "dlg_veran_terms", "count": 1 }
      ],
      "onComplete": [ { "key": "sq_debt.terms_known", "set": true } ]
    },
    {
      "stageId": "s2_resolve",
      "descriptionKey": "quest.sq_blacksmith_debt.s2",
      "completionMode": "AnyOne",           // three legitimate solutions
      "objectives": [
        { "objectiveId": "obj_pay_debt", "type": "Deliver",
          "item": "cur_gold", "count": 500, "recipient": "npc_creditor_veran" },
        { "objectiveId": "obj_recover_ledger", "type": "Collect",
          "item": "qi_veran_ledger", "count": 1, "consumeOnTurnIn": true },
        { "objectiveId": "obj_intimidate", "type": "Interact",
          "target": "npc_creditor_veran", "dialogueNode": "dlg_veran_intimidate",
          "requires": [ { "type": "Stat", "key": "might", "min": 14 } ] }
      ],
      "optionalObjectives": [
        { "objectiveId": "obj_spare_thug", "type": "Choose", "rewardModifier": "bonus_reputation" }
      ]
    }
  ],

  "failureConditions": [
    { "type": "NpcDied", "npcId": "npc_smith_hala", "result": "Failed" },
    { "type": "NpcDied", "npcId": "npc_creditor_veran", "result": "AutoResolveStage",
      "resolveAs": "obj_intimidate",
      "comment": "Killing the creditor is a valid, if blunt, resolution. Do not softlock." }
  ],

  "rewards": {
    "xp": 450,
    "currency": { "cur_gold": 120 },
    "items": [ { "itemId": "wpn_smith_hammer", "quantity": 1 } ],
    "flags": [ { "key": "npc_smith_hala.is_ally", "set": true } ],
    "reputation": [ { "faction": "riverhold", "delta": 15 } ]
  },

  "onCompleteWorldChanges": [
    "npc_smith_hala offers tier-2 upgrades",
    "npc_creditor_veran leaves Riverhold permanently"
  ]
}
```

Note `failureConditions`: the creditor's death does not fail the quest, it **auto-resolves** a stage. Deciding this per-NPC at authoring time is what prevents the softlock class covered in the audit reference.

---

## 4. Runtime Implementation

### 4.1 Event-driven, never polling

Do not iterate active quests in `Update` asking "are you done yet". Register interest by objective type and let the event bus drive progress. A polling quest manager with 40 active quests and 6 objectives each is 240 checks per frame doing nothing.

```csharp
/// <summary>
/// Owns all quest runtime state. The single authority on quest progress;
/// no other system may mutate a QuestRuntime.
/// </summary>
public class QuestService {
    private readonly Dictionary<string, QuestRuntime> _runtime = new();
    private readonly Dictionary<string, QuestDefinition> _definitions;
    private readonly WorldStateService _world;

    // Reverse index: which active objectives care about which kill target.
    // Rebuilt on stage transitions only, so kill events are O(interested).
    private readonly Dictionary<string, List<ObjectiveRef>> _killListeners = new();

    // Reverse index: actorId -> every quest that references that actor in ANY
    // role (giver, turn-in, objective target, delivery recipient), across ALL
    // states -- not just active quests.
    //
    // Built once at load from the definition set, because the most dangerous
    // actor death is one that happens while the quest is still Locked or
    // Available. Without this index, handling ActorDied means scanning every
    // definition, so implementations skip it and only check active quests --
    // which is exactly softlock case A1 (giver dies before the quest is offered).
    private readonly Dictionary<string, List<string>> _actorQuestIndex = new();

    public void Initialize() {
        EventBus.Subscribe<EnemyKilledEvent>(OnEnemyKilled);
        EventBus.Subscribe<InventoryChangedEvent>(OnInventoryChanged);
        EventBus.Subscribe<ZoneEnteredEvent>(OnZoneEntered);
        EventBus.Subscribe<EntityDiedEvent>(OnEntityDied);
        EventBus.Subscribe<WorldFlagChangedEvent>(OnWorldFlagChanged);
    }

    public void Shutdown() {
        EventBus.Unsubscribe<EnemyKilledEvent>(OnEnemyKilled);
        EventBus.Unsubscribe<InventoryChangedEvent>(OnInventoryChanged);
        EventBus.Unsubscribe<ZoneEnteredEvent>(OnZoneEntered);
        EventBus.Unsubscribe<EntityDiedEvent>(OnEntityDied);
        EventBus.Unsubscribe<WorldFlagChangedEvent>(OnWorldFlagChanged);
    }

    private void OnEnemyKilled(EnemyKilledEvent e) {
        if (!_killListeners.TryGetValue(e.EnemyTypeId, out var refs)) return;

        // Iterate a snapshot: advancing an objective can complete a stage, which
        // rebuilds _killListeners mid-iteration.
        for (int i = refs.Count - 1; i >= 0; i--) {
            AdvanceObjective(refs[i], amount: 1);
        }
    }
}
```

### 4.2 Stored vs derived counters — decide per objective

The player already has 7 wolf pelts. They accept "Collect 5 wolf pelts". If objective progress is only driven by *future* `InventoryChangedEvent`s, the objective sits at 0/5 and the player must drop and re-pick-up the items to progress. They will instead conclude the quest is broken.

There are two ways to fix this, and the second is better wherever it applies.

| Model | Counter is | Correct for |
| :--- | :--- | :--- |
| **`Stored`** | Serialized in the save; mutated by events | Objectives counting **actions**: `Kill`, `Craft`, `Interact`, `Survive` — the world holds no record of them |
| **`Derived`** | Recomputed from world state on demand; **never serialized** | Objectives counting **state**: `Collect` (inventory), `Reach` (current zone), flag-based objectives |

Declare it in the objective schema:

```jsonc
{ "objectiveId": "obj_collect_pelts", "type": "Collect",
  "item": "qi_wolf_pelt", "count": 5, "countSource": "Derived" }
{ "objectiveId": "obj_kill_alpha", "type": "Kill",
  "target": "enemy_wolf_alpha", "count": 1, "countSource": "Stored" }
```

**Why `Derived` is strictly better where it applies.** A derived counter is *always* correct — on acceptance, after a reload, after the player sells the item, after a cloud sync from another device, after a definition change that alters the required count. A stored counter is a cache of world state, and every cache can desynchronise from the thing it caches. Seeding a stored counter at stage activation fixes only the acceptance case; it does not fix the reload-desync case, where a save written before the player dropped the item reports progress they no longer have.

```csharp
/// <summary>Current progress for an objective, from the appropriate source.</summary>
private int GetProgress(QuestRuntime quest, ObjectiveDefinition objective) {
    if (objective.CountSource == CountSource.Derived) {
        // Recomputed every read. Cannot desync, needs no seeding, and is
        // absent from the save file entirely.
        return EvaluateWorldState(objective);
    }
    return quest.Progress.GetValueOrDefault(objective.ObjectiveId);
}
```

**Seeding is the fallback, not the primary mechanism.** Use it only for `Stored` objectives that genuinely can be satisfied before acceptance — rare, but real (an objective keyed to a world flag another quest already set):

```csharp
private void ActivateStage(QuestRuntime quest, int stageIndex) {
    quest.CurrentStageIndex = stageIndex;
    var stage = _definitions[quest.Id].Stages[stageIndex];

    foreach (var objective in stage.Objectives) {
        if (objective.CountSource == CountSource.Derived) continue;  // nothing to seed

        quest.Progress[objective.ObjectiveId] = 0;
        int existing = EvaluatePreexistingState(objective);
        if (existing > 0) AdvanceObjective(new ObjectiveRef(quest.Id, objective.ObjectiveId), existing);
    }

    RebuildListenerIndex();
    EventBus.Publish(new QuestStageChangedEvent(quest.Id, stageIndex));
}
```

The mirror-image bug is seeding an objective that should not be seeded. "Craft 3 potions" satisfied from the player's existing potion stack completes instantly and skips the content that was meant to teach crafting. `Craft` is therefore `Stored` and never seeded, even though it superficially resembles `Collect` — which is precisely why the two are separate types in the taxonomy.

### 4.3 Counter clamping and negative progress

Applies to `Stored` counters. `Derived` counters cannot drift and need no clamping beyond the display cap.

```csharp
private void AdvanceObjective(ObjectiveRef reference, int amount) {
    var quest = _runtime[reference.QuestId];
    if (quest.State != QuestState.Active) return;      // ignore stale events

    var definition = FindObjective(reference);
    int current = quest.Progress.GetValueOrDefault(reference.ObjectiveId);

    // Clamp both ends. Collect objectives go DOWN when the player drops or sells
    // the item, and an unclamped counter goes negative and never completes again.
    int next = Mathf.Clamp(current + amount, 0, definition.RequiredCount);
    if (next == current) return;

    quest.Progress[reference.ObjectiveId] = next;
    EventBus.Publish(new ObjectiveProgressEvent(reference.QuestId, reference.ObjectiveId, next, definition.RequiredCount));

    EvaluateStageCompletion(quest);
}
```

Clamping to `RequiredCount` matters for a subtler reason: an objective stored at 8/5 that later drops by 4 lands at 4/5 and *un-completes* a stage the player already passed.

---

## 5. Persistence Contract

### 5.1 What must be serialized

| Data | Why it cannot be recomputed |
| :--- | :--- |
| Quest state per quest id | The whole point |
| Current stage index | Stage cannot be inferred from objective counters when stages share objectives |
| Per-objective counters, **`Stored` only** | Action counts have no world representation. `Derived` counters are recomputed — see §4.2 |
| `Quarantined[]` entries | Preserves progress when a definition is temporarily missing — see §5.4 |
| `RewardsGranted` flag | Prevents the duplication exploit in §1.3 |
| `StartedAtPlaytimeSeconds` | Required for expiry and for "how long has this been open" |
| `TurnedInCount` | Repeatable quest cooldowns and analytics |
| Chosen branch per `Choose` objective | Dialogue and world state read it for the rest of the game |
| World flags & reputation | The substrate every condition evaluates against |
| Completed / Failed / Expired sets | Must be distinguishable — see §1.2 |

### 5.2 What must NOT be serialized

- **`Derived` objective counters.** They are recomputed from world state (§4.2). Writing them creates the desync they exist to prevent.
- **Object references or scene indices.** Store `npc_creditor_veran`, never an `InstanceID`, which is regenerated on every load.
- **Localized display text.** Store the key; resolve at display time. Otherwise a save made in Turkish shows Turkish quest text after the player switches to English.
- **Rewards, titles, or any definition data.** The definition is the source of truth; duplicating it into the save means a balance patch never reaches existing players.
- **Derived UI state** (marker positions, sort order). Recompute on load.

### 5.3 Reconcile actor deaths on load

An actor can die through a path that never fired `ActorDied` to the quest system — a crash between the death and the save flush, a scripted removal, a world-state migration, or a death that happened in a build where the handler did not yet exist.

**The world save already records who is dead. Re-derive quest consequences from it on load rather than trusting that the event was processed:**

```csharp
/// <summary>
/// Replays actor-death consequences against the loaded save. Idempotent:
/// policies already applied are detected and skipped, so running this every
/// load is safe and is the only way to catch deaths whose events were lost.
/// </summary>
public void ReconcileActorDeaths(QuestSaveData save, ISet<string> killedActorIds) {
    foreach (string actorId in killedActorIds) {
        if (!_actorQuestIndex.TryGetValue(actorId, out var questIds)) continue;

        foreach (string questId in questIds) {
            var policy = ResolveActorPolicy(questId, actorId);
            if (policy == null) {
                Debug.LogError($"[Quest] '{questId}' references dead actor '{actorId}' with no policy.");
                continue;
            }
            // ApplyPolicy checks for its own marker flag first, so a policy
            // applied before the save was written is not applied twice.
            ApplyActorPolicy(save, questId, actorId, policy);
        }
    }
}
```

Ordering matters at runtime too: **process `ActorDied` after loot generation**, so a policy that needs to place an item on the corpse (see `LootTurnIn` in the softlock audit §3) has a corpse container to place it into.

### 5.4 Migration is guaranteed to be needed

Quest content changes after launch. Removing a quest, splitting a stage, or renumbering stages will encounter saves mid-quest.

```csharp
/// <summary>
/// Reconciles a loaded save against the current quest definitions.
/// Runs after schema migration, before the player regains control.
/// </summary>
public void ReconcileWithDefinitions(QuestSaveData save) {
    foreach (var entry in save.Active.ToArray()) {
        // Quest missing from the build. Quarantine rather than delete: the
        // definition may be absent because of a bad content build, a failed
        // asset bundle load, or a branch mismatch -- all recoverable. Deleting
        // the entry destroys the player's progress permanently for what may be
        // a transient condition, and the loss is silent.
        if (!_definitions.TryGetValue(entry.QuestId, out var definition)) {
            Debug.LogWarning($"[Quest] '{entry.QuestId}' has no definition; quarantining.");
            save.Quarantined.Add(entry);     // preserved verbatim, restored if the definition returns
            save.Active.Remove(entry);
            continue;
        }

        // Stage count shrank, or stages were reordered. Clamping is the only
        // safe move: advancing would skip content, and leaving it out of range
        // throws on the next tick.
        if (entry.StageIndex >= definition.Stages.Count) {
            Debug.LogWarning($"[Quest] '{entry.QuestId}' stage {entry.StageIndex} out of range; clamping.");
            entry.StageIndex = definition.Stages.Count - 1;
        }

        // Objective ids that no longer exist in this stage, and new ones that do.
        var validIds = definition.Stages[entry.StageIndex].AllObjectiveIds();
        foreach (string staleId in entry.ObjectiveProgress.Keys.Except(validIds).ToArray()) {
            entry.ObjectiveProgress.Remove(staleId);
        }
        foreach (string newId in validIds.Except(entry.ObjectiveProgress.Keys)) {
            entry.ObjectiveProgress[newId] = 0;   // will be seeded by retroactive evaluation
        }
    }
}
```

On every subsequent load, check the quarantine before anything else: if a definition has reappeared, move the entry back into `Active` untouched. That single step converts a broken content build from permanent progress loss into a temporary glitch.

**Never delete a quest id from the definition set after ship.** Retire it by marking it `"retired": true` so it stops being offered while existing saves still resolve. Deleting it means every save that completed it now reports it as never done, which can re-open content or break an achievement.

---

## 6. Quest Log & Tracker

| Element | Requirement |
| :--- | :--- |
| Log entry | Title, current stage description, per-objective progress `(3/5)`, region, recommended level |
| Sorting | Region, then recommended level. Not acceptance order — that becomes unusable past ~15 quests |
| Tracking | Player pins up to N (3–5) quests to the HUD; pinned set is serialized |
| Marker resolution | Markers resolve from the objective's target id at display time. Never store screen or world positions |
| Distant markers | Clamp to screen edge with a distance readout; an off-screen marker with no indicator reads as a missing marker |
| Stage history | Keep completed stage descriptions visible in the entry. Players return after a week and need the recap |
| Failed/expired | Move to a separate archive tab. Leaving them in the active list makes the log look broken |

### 6.1 Implicit turn-in

**Do not author "return to the quest giver" as an objective.** Nearly every quest ends that way, so auto-append it from `turnInActorId` when the last stage completes. Authoring it explicitly costs a row per quest, produces inconsistent phrasing across the content set, and makes the UI special-case the final step. One rule in the service replaces all of it.

### 6.2 World reaction: one component, not per-quest scripts

The rest of the game needs to react to quest state — markers appearing, enemies spawning, doors unlocking, NPCs changing dialogue. Writing that per quest produces scattered one-off scripts that nobody can find later.

**One generic component covers nearly all of it:**

```csharp
/// <summary>
/// Enables or disables children based on quest state. Attach anywhere in the
/// world; drives markers, spawned enemies, appearing items, and locked doors
/// from the same mechanism, with no per-quest code.
/// </summary>
public class QuestStateSwitch : MonoBehaviour {
    [Serializable] public struct Rule {
        public string     QuestId;
        public QuestState RequiredState;
        public GameObject Target;
    }

    [SerializeField] private Rule[] _rules;

    private void OnEnable() {
        EventBus.Subscribe<QuestStateChangedEvent>(Refresh);
        Apply();
    }

    private void OnDisable() => EventBus.Unsubscribe<QuestStateChangedEvent>(Refresh);

    private void Refresh(QuestStateChangedEvent _) => Apply();

    private void Apply() {
        for (int i = 0; i < _rules.Length; i++) {
            ref readonly Rule rule = ref _rules[i];
            if (rule.Target != null) {
                rule.Target.SetActive(QuestLog.GetState(rule.QuestId) == rule.RequiredState);
            }
        }
    }
}
```

Pair it with a single read-only query API — `QuestLog.GetState(questId)` — and dialogue selection uses the same call. **The rest of the game asks; it never pushes.** Anything writing quest state from outside `QuestService` is a bug.

### 6.3 Build the quest debug window on day one

Not when you are desperate. A window listing every quest with **Accept / Advance Stage / Complete / Reset** buttons turns each quest test from a multi-minute playthrough into a click, and quest bugs are exactly the kind that need to be reproduced twenty times in a row.

| Control | Why |
| :--- | :--- |
| Accept / Advance / Complete / Fail / Reset per quest | Reach any state without playing to it |
| Current state, stage index, and every objective counter | See what the save will contain |
| Set world flag / reputation directly | Test prerequisite and dialogue gating |
| Force actor death | Exercise the actor policy without hunting the NPC down |
| Dump save payload to the console | Verify the persistence contract by inspection |

Two hours of work. It pays for itself the first afternoon, and the actor-death button in particular is the only practical way to test the policies in §3 of the softlock audit.

### 6.4 Do not over-engineer at small scale

The reverse listener index in §4.1 exists for content sets in the dozens. **Below roughly ten quests, checking the current stage of every active quest on each event is a handful of comparisons — do not optimise it.** Use a flat list, keep the code readable, and note in a comment that the index is the upgrade path. The flat model refactors into the indexed one cleanly when volume justifies it; premature indexing just makes the system harder to debug while it is still small.

**The tracker is a read-only projection of `QuestService` state.** It subscribes to `ObjectiveProgressEvent` and `QuestStageChangedEvent` and holds no authority. A UI that caches quest progress will drift from the save file, and the drift only shows up after a reload.
