# Side Quest Design Patterns

Side quests are where most games' content budget goes and where most of it is wasted. The failure mode is uniform: a fetch objective with flavour text, offered by a nameless NPC, rewarding an item the player already outgrew.

This reference is the catalogue of structures that avoid that, plus the economics that decide whether a side quest is worth building.

---

## 1. Archetype Catalogue

Each archetype is a *structure*, not a theme. Any of them can be reskinned to any setting.

| # | Archetype | Structure | Cost | Best for |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **The Reversal** | Stated premise is false. Rescue target is the perpetrator; the thief was reclaiming their own property. | Medium | The single most memorable side quest in most games |
| 2 | **The Escalation** | Trivial favour → real consequence. Deliver a letter → the letter starts a feud. | Medium | Teaching that actions propagate |
| 3 | **The Dilemma** | Two sympathetic claims, one resource. No option is clean, and the game does not signal a correct answer. | Medium | Establishing moral tone |
| 4 | **The Character Study** | Low mechanical stakes, high character revelation. The blacksmith's dead apprentice. | Low | Making a hub town feel inhabited |
| 5 | **The Mechanic Tutorial** | Teaches a system by requiring its use. A quest that cannot be solved without the grapple. | Low | Onboarding without a tutorial popup |
| 6 | **The Environmental Mystery** | No giver. A corpse, a note, a diverted river. The player assembles it. | Low | Highest discovery reward per unit cost |
| 7 | **The Chain** | 3–5 quests, one recurring character, arc-shaped. | High | Attachment; the payoff justifies the length |
| 8 | **The Bootstrap** | Player restores a broken system: reopen the mine, restock the vendor. Reward is a permanent world change. | Medium | Making the world feel improvable |
| 9 | **The Rival** | An NPC pursues the same objectives. Racing them, or finding them already there. | High | Competence pressure |
| 10 | **The Deferred Payoff** | Planted in act 1, resolves in act 3. Spare the bandit; they return as an ally. | Low (if planned) | Rewarding long-term memory |
| 11 | **The Faction Errand** | Reputation-gated ladder with narrative dressing. | Low per unit | Structured mid-game progression |
| 12 | **The Bounty / Repeatable** | Systemic, procedurally targeted, infinite. | Very low per unit | Economy sink and floor content |

**Composition budget for a mid-size RPG (~40 side quests):** roughly 1–2 Chains, 4–6 Reversals or Dilemmas, 8–10 Character Studies, 6–8 Environmental Mysteries, 10–12 Faction Errands, plus a Bounty system. If a content list is more than ~30% Faction Errands and Bounties, players will describe the game as padded regardless of the writing quality.

---

## 2. The Memorable Specific

**Every side quest needs exactly one thing a player could describe to a friend.** Not one per region — one per quest.

| Category | Example |
| :--- | :--- |
| A reversal | The missing husband left voluntarily |
| A named character with one strong trait | The bookkeeper who counts aloud when nervous |
| A location that exists only here | The flooded observatory |
| A mechanical novelty | The only fight where you have no weapon |
| A consequence that persists | A shop that stays closed for the rest of the game |
| A single striking image | Every clock in the house set to the same wrong hour |

The test: write the quest's one-sentence description with the objective removed. If nothing remains, it is a fetch quest with flavour text and should either get a specific or be cut and folded into the bounty system, where the player's expectations are correctly set.

---

## 3. Reward Design

### 3.1 Relevance window

A reward matters only if it is useful when earned. Gear rewards obey a window:

$$\text{useful until level} \approx L_{\text{offer}} + 4$$

Given a quest offered at level $L_{\text{offer}}$, the item's power tier must target $L_{\text{offer}}$, not the level of the content it was authored alongside. Two failure modes:

| Failure | Player reads it as |
| :--- | :--- |
| Reward tiered below $L_{\text{offer}}$ | "Side content is not worth doing" — and they stop doing all of it |
| Reward tiered far above $L_{\text{offer}}$ | Trivializes the next 10 hours of main content |

**Prefer non-power rewards for optional content**, because they never fall out of the window:

- Cosmetics and transmog
- Permanent world changes (a vendor stocks better goods, a shortcut opens)
- Recipes, blueprints, map markers
- Currency (self-balancing — it is spent at current prices)
- Passive utility with no combat power (faster travel, extra stash space)
- Companion or follower unlocks
- Codex entries and lore that unlock dialogue elsewhere

### 3.2 The reward should reference the quest

A generic sword is forgotten. The blacksmith's own hammer, with a name and one line of description tying it to her, is remembered and kept in inventory past its usefulness. This costs one string and zero mechanics.

### 3.3 Economy integration

Every quest reward is an **economy faucet** and must be accounted in the faucet/sink model (see `game-design-architect` → `system_design_formulas.md`).

| Reward type | Faucet impact | Control |
| :--- | :--- | :--- |
| One-shot quest currency | Bounded by content volume | Safe; count total and include in the model |
| Repeatable bounty currency | **Unbounded** | Requires a cap: daily limit, diminishing returns, or reputation gate |
| Gear | Indirect (players sell surplus) | Vendor sell prices at 10–25% of buy price |
| XP | Progression pacing | Sum all optional XP; verify the player cannot exceed the intended level for main content |

That last row is routinely missed: if completing every side quest in act 1 pushes the player 6 levels above act 2's design target, act 2's difficulty curve collapses. Either budget optional XP into the curve, or scale it.

---

## 4. Repeatable and Bounty Systems

Repeatables are floor content: they guarantee the player always has *something* to do. They also mint currency forever, so they need brakes.

```jsonc
{
  "questId": "rq_bounty_predators",
  "type": "Bounty",
  "isRepeatable": true,
  "generation": {
    "targetPool": ["enemy_wolf", "enemy_bear", "enemy_lynx"],
    "countRange": [4, 8],
    "regionScoped": true,
    "excludeRecentTargets": 2
  },
  "availability": {
    "concurrentMax": 3,
    "refreshPeriod": "GameDay",
    "cooldownAfterTurnIn": { "type": "GameDays", "value": 1 }
  },
  "rewardScaling": {
    "baseCurrency": 40,
    "perTargetCurrency": 8,
    "diminishingAfterTurnIns": 5,
    "diminishingFactor": 0.6,
    "floorFactor": 0.25
  }
}
```

| Mechanism | Purpose |
| :--- | :--- |
| `concurrentMax` | Stops the log filling with bounties |
| `refreshPeriod` | Paces engagement instead of allowing an infinite grind session |
| `diminishingAfterTurnIns` + `floorFactor` | Caps the hourly currency rate without ever making the activity worthless |
| `excludeRecentTargets` | Prevents the same bounty three times in a row, which reads as broken |
| `regionScoped` | Keeps travel time proportional to reward |

**Never let a repeatable be the optimal way to earn anything.** If bounty grinding out-earns every other activity, it becomes mandatory, and the player who follows the incentive has a worse time than the player who ignores it — a design failure that punishes engagement.

---

## 5. Reputation and Consequence

### 5.1 Make consequences observable

A reputation number that only gates a shop discount is a scoreboard. Consequence should be perceptible without opening a menu:

| Tier | Observable change |
| :--- | :--- |
| Hostile | Guards follow the player; some vendors refuse service; ambushes on roads |
| Disliked | Prices up 25%; curt greeting barks; some dialogue options removed |
| Neutral | Baseline |
| Liked | Prices down 10%; friendly barks; a minor NPC favour |
| Revered | A follower offers to join; a building opens; unique vendor stock |

Each tier needs at least one change the player encounters without looking for it. Barks are the cheapest vehicle (see the dialogue reference §5).

### 5.2 Exclusive content must be signposted

If choosing faction A permanently closes faction B's five quests, tell the player that a choice is being made — not what the outcome will be, but that the door closes. Silent permanent exclusion is experienced as a bug, and players who discover it afterwards feel tricked rather than challenged.

The signposting does not have to be a UI warning. A character saying "if you take their oath, you will not be welcome here again" does the same work and stays in fiction.

---

## 6. Discovery

A quest the player never finds is unbuilt content. Vary the discovery channel, and never rely on a single one.

| Channel | Effect on player |
| :--- | :--- |
| NPC with a marker | Reliable, zero discovery satisfaction. Fine for faction errands. |
| Overheard bark or conversation | Player feels they found it. High value per line of audio. |
| Environmental storytelling only | Highest satisfaction, highest miss rate. Reserve for optional depth, never for gated rewards. |
| Quest board / notice board | Good for bounties; sets systemic expectations correctly |
| Item description or found letter | Rewards readers; pairs well with the Deferred Payoff |
| Rumour ledger unlocked by dialogue | Explicit but earned; good compromise |

**Rule: content behind an unmarked discovery channel must never be a prerequisite for anything.** Environmental mysteries are optional depth by definition; the moment a main-path item hides behind one, a measurable fraction of players are hard-blocked.

---

## 7. Density and Pacing

| Region role | Side quest count | Composition |
| :--- | :--- | :--- |
| Opening hub | 4–6 | Mostly Character Study and Mechanic Tutorial; establish that side content is worth doing |
| Mid-game hub | 8–12 | Full mix, including one Chain and the faction ladder |
| Late hub | 5–8 | Payoffs for earlier plants; Bootstrap quests that visibly change the world |
| Wilderness zone | 3–5 | Environmental Mysteries and Bounties; no long dialogue away from a hub |
| Point-of-no-return zone | 0–1 | Anything here is likely to be missed; see the softlock audit §4 |

**Front-load quality.** The player decides whether side content in your game is worth engaging with in the first two hours, based on the first two or three quests they complete. If those are fetch quests, they will skip the good ones later. Put two of your best quests in the opening hub.

---

## 8. Anti-Patterns

| Anti-pattern | Why it fails |
| :--- | :--- |
| Fetch quest with flavour text | No memorable specific; teaches the player to disengage |
| "Kill 10 rats" as the *only* objective type | Systemic content masquerading as authored content |
| Reward tiered below the offer level | Actively teaches that side content is a waste |
| Backtracking with no new content | Travel time without new information is the definition of padding |
| Unmarked timed quest | Player loses content to a clock they were never shown |
| Quest giver with no name | Signals to the player that this is filler, before they read a word |
| Optional content required for the best ending | Converts optional into mandatory and hides it |
| 40 quests, one archetype | Volume without variety reads as fewer quests, not more |
| Choice with no observable consequence | Players correctly conclude the choice was fake |
| Chain quest with no payoff | Breaks the contract that length implies significance |
