# Quest Dependency & Softlock Audit

A softlock is a state where the player can neither progress nor recover, short of loading an older save. In quest content they are nearly always **authored**, not coded — the code faithfully executes an impossible design. This reference is how you find them before players do.

---

## 1. Model the Quest Set as a Directed Graph

Nodes are quests. Edges are prerequisites: an edge `A → B` means B requires A.

```mermaid
graph LR
    MQ1[mq_01_prologue] --> MQ2[mq_02_arrival]
    MQ2 --> SQ1[sq_blacksmith_debt]
    MQ2 --> SQ2[sq_lost_lamb]
    MQ2 --> MQ3[mq_03_the_pact]
    SQ1 --> SQ3[sq_hammer_reforged]
    MQ3 --> FA[sq_faction_ashen_oath]
    MQ3 --> FB[sq_faction_river_accord]
    FA -.mutually exclusive.- FB
    FA --> MQ4[mq_04_siege]
    FB --> MQ4
```

Three properties must hold, and all three are cheap to check automatically:

| Property | Violation | Consequence |
| :--- | :--- | :--- |
| **Acyclic** | A requires B, B requires A | Neither is ever offerable. Silent dead content. |
| **Reachable** | No path from any start node | Content that exists, is localized, is voiced, and can never be seen. |
| **Satisfiable** | A node requires two mutually exclusive ancestors | Unreachable in any single playthrough, but looks fine in review. |

The third is the dangerous one. In the graph above, if `mq_04_siege` required **both** faction quests rather than either, no playthrough could reach the finale. A reviewer reading the quest list sees two faction quests and a siege and nothing looks wrong.

### 1.1 Cycle detection

Three-colour DFS. Run it in CI on the quest data, not by hand.

```python
WHITE, GREY, BLACK = 0, 1, 2

def find_cycle(quests):
    """quests: {quest_id: [prerequisite_quest_id, ...]}
    Returns the first cycle found as a list of ids, or None."""
    colour = {q: WHITE for q in quests}
    stack = []

    def visit(node):
        colour[node] = GREY
        stack.append(node)
        for prereq in quests.get(node, ()):
            if prereq not in colour:
                raise KeyError(f"'{node}' requires unknown quest '{prereq}'")
            if colour[prereq] == GREY:          # back edge -> cycle
                return stack[stack.index(prereq):] + [prereq]
            if colour[prereq] == WHITE:
                found = visit(prereq)
                if found:
                    return found
        colour[node] = BLACK
        stack.pop()
        return None

    for quest in quests:
        if colour[quest] == WHITE:
            cycle = visit(quest)
            if cycle:
                return cycle
    return None
```

A ready-to-run validator covering all three properties plus the item and actor checks below is in [scripts/validate_quest_graph.py](../scripts/validate_quest_graph.py).

### 1.2 Satisfiability with mutual exclusions

For each node, walk its full ancestor set. If that set contains both members of any declared exclusive pair, the node is unreachable. Declare exclusions explicitly in the data — inferring them from dialogue is not possible:

```jsonc
"exclusiveGroups": [
  { "groupId": "faction_choice", "members": ["sq_faction_ashen_oath", "sq_faction_river_accord"] }
]
```

Then any node whose prerequisites require two members of one group is a build error, not a review note.

---

## 2. The Softlock Matrix

Every quest must have an explicit answer for each applicable row. "We'll handle it later" means "a player will hit this".

### 2.1 Actor failures

| # | Scenario | Required decision |
| :--- | :--- | :--- |
| A1 | **Quest giver dies before the quest is offered** | Make the NPC non-killable, respawn them, or accept that the quest is permanently missed and remove it from any downstream prerequisite chain. |
| A2 | **Quest giver dies while the quest is active** | Turn-in must be possible without them: an alternate NPC, a mailbox, or auto-complete on objective completion. |
| A3 | **Objective target dies to something other than the player** — another NPC, a hazard, a second quest | Objectives referencing a killable NPC need a death handler. This is the most-missed row because it never happens in scripted testing. |
| A4 | **Escort target dies, gets stuck, or falls out of the world** | Teleport-to-player leash on excessive distance, unstuck recovery, and a fail-and-retry path. Never a fail with no retry. |
| A5 | **Target NPC is already dead when the quest is offered** | Offer conditions must include a liveness check on every referenced actor. |

### 2.2 Item failures

| # | Scenario | Required decision |
| :--- | :--- | :--- |
| I1 | **Quest item sold to a vendor** | Flag quest items non-sellable while relevant, **or** guarantee vendor buyback, **or** make the item re-obtainable. Pick one and write it down. |
| I2 | **Quest item dropped or destroyed** | Same three options. A destroyed unique quest item with no re-acquisition is a hard softlock. |
| I3 | **Quest item consumed by crafting or by being edible** | Exclude quest-flagged items from recipe and consumable inputs. |
| I4 | **Inventory full when the item is granted** | Route to overflow/mail. Silently dropping a quest item is a softlock with no visible cause. |
| I5 | **Item is in a container or corpse that despawns** | Quest-relevant loot must never live on a despawning host, or must be re-granted on despawn. |

### 2.3 Spatial failures

| # | Scenario | Required decision |
| :--- | :--- | :--- |
| S1 | **Point of no return crossed with quests still active** | Warn explicitly, listing the quests that will be lost, and require confirmation. See §4. |
| S2 | **Objective location becomes inaccessible** (bridge destroyed, act transition, area flooded) | Either the objective auto-resolves, or the quest cannot be active at that point by construction. |
| S3 | **Finite spawn source depleted** — "collect 5 pelts", 4 wolves exist, no respawn | Count the actual world instances. Require at most 60% of available sources, or guarantee respawn. |
| S4 | **Player is inside a locked arena when a timed quest elapses** | Pause timers while the player is in a no-exit space. |

### 2.4 Graph and gate failures

| # | Scenario | Required decision |
| :--- | :--- | :--- |
| G1 | **Circular prerequisite** | Automated cycle check in CI. |
| G2 | **Unreachable quest** | Automated reachability check in CI. |
| G3 | **Requires two mutually exclusive ancestors** | Automated satisfiability check in CI. |
| G4 | **Stat/skill gate above the obtainable maximum at that point** | Compute the maximum obtainable value at the quest's gating level and assert the requirement is below it. `AnyOne` stages need at least one option with no stat gate. |
| G5 | **Sequence break: objective already satisfied before acceptance** | Retroactive evaluation on stage activation. Covered in the architecture reference §4.2. |
| G6 | **World mutation ordering** — quest A's completion removes quest B's precondition | For each quest, list the world changes it makes; cross-reference against every other quest's read set. This is what `onCompleteWorldChanges` is for. |

### 2.5 Persistence failures

| # | Scenario | Required decision |
| :--- | :--- | :--- |
| P1 | **Save/reload mid-cutscene or mid-stage-transition** | Stage transitions must be atomic with respect to saving: block autosave during transition, or make the transition idempotent on replay. |
| P2 | **Save made in a build where the quest had different stages** | Reconciliation pass on load (architecture reference §5.3). |
| P3 | **Reward granted but state write lost to a crash** | `RewardsGranted` flag inside the same write. |

---

## 3. Essential NPC Policy

Games that let the player kill anyone need a stated policy per NPC, decided at authoring time.

| Policy | Cost | Use when |
| :--- | :--- | :--- |
| **Immortal / essential flag** | Cheap. Breaks immersion, and players notice and mock it. | Hub vendors, main-story-critical NPCs in a game with no kill-anyone promise. |
| **`LootTurnIn`** — corpse drops a token, objective rewrites to "deliver token to fallback" | Low. **Best cost-to-outcome ratio.** | Any reward-bearing quest whose giver or turn-in actor is killable. Should be the default for side content. |
| **`AutoResolveByForce`** — killing counts as a resolution | Moderate. Preserves and rewards agency. | Antagonistic NPCs where killing is a plausible solution to the quest's problem. |
| **`SuccessorTransfer`** — role passes to a named replacement | Expensive. Best narrative result. | Faction leaders, shopkeepers with an apprentice, quest givers with an established relationship. |
| **`GracefulFail`** | Cheap, but consumes content. Must be acknowledged in dialogue or it reads as a bug. | Optional content whose loss is a meaningful consequence. |
| **`Respawns`** | Cheap. Undermines death's meaning. | Repeatable bounty givers, generic vendors. |
| **`BlockThenResolve`** — enter `Blocked`, resolve after a grace window | Low. Buys time for recovery. | When another route may still open: a successor arriving, an area reopening, a respawning target. |

### 3.0 `Immortal` is a last resort, not a default

**Marking an NPC unkillable purely to protect a quest is a design smell, not a solution.** It tells the player the world's rules bend around content, which is exactly the perception the other policies exist to avoid — and in a game that otherwise permits killing, players find these NPCs immediately and mock them.

Reserve `Immortal` for actors whose role is structural rather than narrative: hub officials referenced by many quests, where the cost of a successor chain genuinely is not justified.

For main-path actors that must survive, prefer an explicit, *scoped* protection with a stated reason over blanket immortality:

```jsonc
"npc_mentor_kade": {
  "policy": "PlotArmorUntilQuest",
  "untilQuest": "mq_07_the_betrayal",
  "thenPolicy": "SuccessorTransfer",
  "successor": "npc_kade_daughter",
  "justification": "Kade must survive to deliver the act 2 reveal; killable after it lands."
}
```

The `justification` field is not decoration. It is the thing a reviewer reads to decide whether the protection is still needed after the content around it changed, and without it every plot-armour flag becomes permanent by default.

**Make the build enforce this:** a side quest with no declared `giverDeathPolicy` fails validation (`E009`). A main-path actor using blanket `Immortal` with no justification should at minimum warn.

### 3.1 `LootTurnIn` in detail

This is the policy most worth implementing first, because one generic mechanism covers a whole class of actor deaths without authoring per-quest content:

```jsonc
"npc_creditor_veran": {
  "policy": "LootTurnIn",
  "tokenItem": "qi_verans_ledger",          // placed on the corpse
  "fallbackTurnInActorId": "npc_arbiter_town",
  "rewriteObjectiveTo": "Deliver token to fallbackTurnInActorId",
  "setFlag": "sq_debt.giver_killed"
}
```

On death: place `tokenItem` in the corpse container, rewrite the active objective to a `Deliver`, and mark the corpse persistent while the quest is active. The reward never becomes unreachable, the player's action has a visible consequence, and no bespoke dialogue is strictly required — though one line from the fallback NPC acknowledging it is cheap and worth it.

Two ordering requirements:
- **Process the death event after loot generation**, or there is no corpse container to place the token into.
- **Exempt the corpse from despawn** while any quest references it (softlock case I5).

Compare with `AutoResolveByForce`, which simply marks the stage resolved: that loses the reward and gives the player nothing to carry away. `LootTurnIn` costs one item definition and preserves both the reward and the narrative thread.

**Never leave this undecided.** Undecided means "killable, quest silently unfinishable", which is the worst option and the default one.

```jsonc
"actorPolicies": {
  "npc_smith_hala":     { "policy": "SuccessorTransfer", "successor": "npc_smith_apprentice" },
  "npc_creditor_veran": { "policy": "LootTurnIn", "tokenItem": "qi_verans_ledger",
                          "fallbackTurnInActorId": "npc_arbiter_town" }
}
```

### 3.2 Validate the policy set at build time

Every policy has preconditions that a build check can enforce, and this is cheaper than discovering them in play:

| Policy | Build assertion |
| :--- | :--- |
| `SuccessorTransfer` | `successor` is non-null and exists |
| `LootTurnIn` | `tokenItem` and `fallbackTurnInActorId` both exist |
| `AutoResolveByForce` | `resolvesObjective` names a real objective in the quest |
| `GracefulFail` | The quest is marked `isFailable` |
| Main-path giver or turn-in actor | Policy is `Immortal`, `SuccessorTransfer`, or `LootTurnIn` — never `GracefulFail` |
| Any | A policy exists at all (validator `E009`) |

---

## 4. Point-of-No-Return Checklist

Before any irreversible transition (act change, area collapse, final dungeon entry):

- [ ] Enumerate every quest that becomes unfinishable, computed from the data, not from memory.
- [ ] Warn the player by name: *"3 quests will be left unfinished: …"* — not a generic "you cannot return".
- [ ] Require explicit confirmation, distinct from a normal door interaction.
- [ ] Force an autosave to a **separate, non-overwritable slot** immediately before the transition.
- [ ] Verify no achievement is made unobtainable without warning.
- [ ] Verify vendors holding player-relevant stock are not orphaned mid-transaction.
- [ ] Verify quest items needed later are not left in a now-inaccessible stash.

The separate autosave slot is the item most often skipped and the one that turns a design complaint into a refund.

---

## 5. Audit Cadence

| When | What |
| :--- | :--- |
| On every quest data commit | CI: cycle, reachability, satisfiability, unknown-id references, localization key existence |
| Weekly | Actor and item policy coverage: every referenced NPC has a policy, every quest item has a loss rule |
| Per milestone | Spatial audit: walk every point of no return with a full quest log |
| Before content lock | Full matrix pass, one row at a time, per quest |
| Post-launch | Telemetry: quests accepted but never completed at an anomalous rate almost always indicate a softlock, not difficulty |

That last row is the highest-value signal you will ever get. A quest with a 95% acceptance rate and a 12% completion rate is broken, and no amount of internal testing would have found it.

---

## 6. Common Rationalizations

| Excuse | Reality |
| :--- | :--- |
| "The player wouldn't do that" | Players do everything. Someone is streaming an all-NPCs-dead run right now. |
| "QA will catch it" | QA follows test plans, which follow the happy path. Softlocks live off-path by definition. |
| "It's a rare edge case" | Rare × million players = a support queue and a patch. |
| "We'll add a fallback later" | Fallbacks require content — dialogue, VO, sometimes animation. After content lock they cannot be added. |
| "The quest marker will guide them" | Markers guide players who accepted the quest. The softlock is usually created before acceptance. |
| "We can hotfix it" | Not on console without a certification pass, and not for saves already softlocked. |
