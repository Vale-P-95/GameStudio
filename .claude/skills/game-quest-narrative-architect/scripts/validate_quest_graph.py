#!/usr/bin/env python3
"""
Quest graph validator.

Checks a directory of quest definition JSON files for the structural defects that
produce dead content and progression softlocks:

  E000  malformed file or schema violation (wrong JSON type for a known field,
        prerequisite entry that is not an object, unreadable file, ...). Reported
        once, then the defect is neutralised so downstream checks can run without
        crashing on it.

  E001  duplicate quest id
  E002  prerequisite references an unknown quest id
  E003  circular prerequisite chain
  E004  quest unreachable from any entry point
  E005  quest requires two members of the same exclusive group (unsatisfiable)
  E006  exclusive group references an unknown quest id
  E007  stage has no objectives
  E008  duplicate objective id within a quest
  E009  objective references an actor with no declared policy
  E010  quest item has no declared loss rule
  E011  every option in an AnyOne stage is stat-gated (no ungated path)
  E012  quest is its own prerequisite
  E013  actor policy entry has no 'policy' field
  E014  actor policy is missing a field its type requires
  E015  AutoResolveByForce names an objective that does not exist
  E016  Main-path quest giver uses a policy that can lose the quest

  W101  quest has no failure conditions declared (may be intentional)
  W102  Collect/Deliver objective count is high relative to declared world sources
  W103  quest declares no rewards
  W104  retired quest is still listed as a prerequisite
  W105  GracefulFail policy on a quest not marked isFailable
  W106  Collect/Reach objective declares no countSource
  W107  Collect/Reach objective uses a Stored counter (Derived cannot desync)

Exit code is 1 if any error is found, 0 otherwise. Warnings never fail the build.

Usage:
    python3 validate_quest_graph.py <quest_dir> [--policies actor_policies.json]
                                                [--exclusives exclusive_groups.json]
                                                [--strict]

  --strict  treat warnings as errors

Quest JSON schema is documented in ../references/quest_system_architecture.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

WHITE, GREY, BLACK = 0, 1, 2


class Report:
    """Collects findings and renders them grouped by severity."""

    def __init__(self) -> None:
        self.errors: list[tuple[str, str]] = []
        self.warnings: list[tuple[str, str]] = []

    def error(self, code: str, message: str) -> None:
        self.errors.append((code, message))

    def warn(self, code: str, message: str) -> None:
        self.warnings.append((code, message))

    def render(self) -> str:
        lines = []
        for code, message in sorted(self.errors):
            lines.append(f"  ERROR  {code}  {message}")
        for code, message in sorted(self.warnings):
            lines.append(f"  WARN   {code}  {message}")
        return "\n".join(lines)

    @property
    def ok(self) -> bool:
        return not self.errors


def load_quests(quest_dir: Path, report: Report) -> dict[str, dict]:
    """Loads every *.json in quest_dir, keyed by questId."""
    quests: dict[str, dict] = {}
    files = sorted(quest_dir.rglob("*.json"))
    if not files:
        print(f"No quest JSON files found under {quest_dir}", file=sys.stderr)
        return quests

    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            report.error("E000", f"{path.name}: invalid JSON ({exc})")
            continue

        quest_id = data.get("questId")
        if not quest_id:
            report.error("E000", f"{path.name}: missing 'questId'")
            continue
        if quest_id in quests:
            report.error("E001", f"duplicate quest id '{quest_id}' in {path.name}")
            continue

        data["_sourceFile"] = path.name
        quests[quest_id] = data
    return quests


def _is_int(value) -> bool:
    """True for ints and for numeric floats like 6.0 (JSON has no int type)."""
    return isinstance(value, int) or (isinstance(value, float) and value.is_integer())


def check_schema(quests: dict[str, dict], report: Report) -> None:
    """Type-checks the fields the structural checks rely on, so a malformed
    file produces an E000 instead of a traceback deep in a check."""
    for quest_id, quest in quests.items():
        where = quest["_sourceFile"]

        if not isinstance(quest.get("stages", []), list):
            report.error("E000", f"{where}: 'stages' must be an array")
            quest["stages"] = []
        # replace non-dict stages with empty dicts so later checks never see one
        quest["stages"] = [s if isinstance(s, dict) else {} for s in quest["stages"]]
        if any(s == {} for s in quest["stages"]):
            report.error("E000", f"{where}: every entry in 'stages' must be an object")

        prereqs = quest.get("prerequisites", [])
        if not isinstance(prereqs, list):
            report.error("E000", f"{where}: 'prerequisites' must be an array")
            quest["prerequisites"] = []
        else:
            kept: list = []
            for p in prereqs:
                if isinstance(p, dict):
                    kept.append(p)
                elif isinstance(p, str):
                    # Tolerated shorthand: "mq_02" == QuestState Completed.
                    kept.append({"type": "QuestState", "questId": p, "equals": "Completed"})
                elif p is None:
                    report.error("E000", f"{where}: null entry in 'prerequisites'")
                else:
                    report.error(
                        "E000",
                        f"{where}: prerequisite entries must be objects "
                        f"(got {type(p).__name__}); expected "
                        '{"type": "QuestState", "questId": "..."}',
                    )
            quest["prerequisites"] = kept

        offer = quest.get("offer")
        if offer is not None and not isinstance(offer, dict):
            report.error("E000", f"{where}: 'offer' must be an object")
            quest["offer"] = {}

        failure_conditions = quest.get("failureConditions")
        if failure_conditions is not None and not isinstance(failure_conditions, list):
            report.error("E000", f"{where}: 'failureConditions' must be an array")
            quest["failureConditions"] = []

        rewards = quest.get("rewards")
        if rewards is not None and not isinstance(rewards, (dict, list)):
            report.error("E000", f"{where}: 'rewards' must be an object or array")
            quest["rewards"] = {}

        actor_policies = quest.get("actorPolicies")
        if actor_policies is not None and not isinstance(actor_policies, dict):
            report.error("E000", f"{where}: 'actorPolicies' must be an object")
            quest["actorPolicies"] = {}

        item_rules = quest.get("itemRules")
        if item_rules is not None and not isinstance(item_rules, dict):
            report.error("E000", f"{where}: 'itemRules' must be an object")
            quest["itemRules"] = {}


def prerequisite_ids(quest: dict) -> list[str]:
    """Extracts prerequisite quest ids, ignoring level/flag/stat prerequisites.

    Assumes check_schema() has already run: entries are objects here.
    """
    return [
        p["questId"]
        for p in quest.get("prerequisites", [])
        if isinstance(p, dict)
        and p.get("type") == "QuestState"
        and isinstance(p.get("questId"), str)
    ]


def check_references(quests: dict[str, dict], report: Report) -> None:
    for quest_id, quest in quests.items():
        for prereq in prerequisite_ids(quest):
            if prereq == quest_id:
                report.error("E012", f"'{quest_id}' lists itself as a prerequisite")
            elif prereq not in quests:
                report.error(
                    "E002",
                    f"'{quest_id}' requires unknown quest '{prereq}' ({quest['_sourceFile']})",
                )
            elif quests[prereq].get("retired"):
                report.warn("W104", f"'{quest_id}' requires retired quest '{prereq}'")


def find_cycle(quests: dict[str, dict]) -> list[str] | None:
    """Three-colour DFS over the prerequisite graph. Returns the first cycle found."""
    colour = {q: WHITE for q in quests}
    stack: list[str] = []

    def visit(node: str) -> list[str] | None:
        colour[node] = GREY
        stack.append(node)
        for prereq in prerequisite_ids(quests[node]):
            if prereq not in colour or prereq == node:
                continue  # unknown / self-reference already reported
            if colour[prereq] == GREY:
                return stack[stack.index(prereq):] + [prereq]
            if colour[prereq] == WHITE:
                found = visit(prereq)
                if found:
                    return found
        colour[node] = BLACK
        stack.pop()
        return None

    for quest_id in quests:
        if colour[quest_id] == WHITE:
            cycle = visit(quest_id)
            if cycle:
                return cycle
    return None


def check_reachability(quests: dict[str, dict], report: Report) -> None:
    """A quest is reachable if all its prerequisite chains bottom out at entry points."""
    entry_points = {q for q, data in quests.items() if not prerequisite_ids(data)}
    if not entry_points:
        report.error("E004", "no entry-point quest exists (every quest has a prerequisite)")
        return

    reachable = set(entry_points)
    changed = True
    while changed:
        changed = False
        for quest_id, quest in quests.items():
            if quest_id in reachable:
                continue
            prereqs = prerequisite_ids(quest)
            if prereqs and all(p in reachable for p in prereqs):
                reachable.add(quest_id)
                changed = True

    for quest_id in sorted(set(quests) - reachable):
        if quests[quest_id].get("retired"):
            continue
        report.error(
            "E004",
            f"'{quest_id}' is unreachable from any entry point ({quests[quest_id]['_sourceFile']})",
        )


def ancestors(quest_id: str, quests: dict[str, dict]) -> set[str]:
    """All transitive prerequisites of quest_id. Cycle-safe."""
    seen: set[str] = set()
    frontier = [quest_id]
    while frontier:
        current = frontier.pop()
        for prereq in prerequisite_ids(quests.get(current, {})):
            if prereq in quests and prereq not in seen:
                seen.add(prereq)
                frontier.append(prereq)
    return seen


def check_satisfiability(
    quests: dict[str, dict], groups: list[dict], report: Report
) -> None:
    """A quest requiring two members of one exclusive group can never be reached."""
    for group in groups:
        if not isinstance(group, dict):
            report.error("E000", "every entry in 'exclusiveGroups' must be an object")
            continue
        members = {m for m in group.get("members", []) if isinstance(m, str)}
        for member in members:
            if member not in quests:
                report.error(
                    "E006",
                    f"exclusive group '{group.get('groupId')}' references unknown quest '{member}'",
                )

    for quest_id in quests:
        chain = ancestors(quest_id, quests) | {quest_id}
        for group in groups:
            if not isinstance(group, dict):
                continue
            members = {m for m in group.get("members", []) if isinstance(m, str)} & chain
            if len(members) > 1:
                report.error(
                    "E005",
                    f"'{quest_id}' requires mutually exclusive quests "
                    f"{sorted(members)} from group '{group.get('groupId')}'",
                )


def check_structure(quests: dict[str, dict], report: Report) -> None:
    for quest_id, quest in quests.items():
        stages = quest.get("stages", [])
        if not stages:
            report.error("E007", f"'{quest_id}' has no stages")

        seen_objectives: set[str] = set()
        for index, stage in enumerate(stages):
            if not isinstance(stage, dict):
                continue  # already reported by check_schema
            objectives = _objectives_in_stage(stage)
            if not objectives:
                report.error(
                    "E007",
                    f"'{quest_id}' stage {index} ('{stage.get('stageId', '?')}') has no objectives",
                )

            for objective in objectives:
                objective_id = objective.get("objectiveId")
                if objective_id in seen_objectives:
                    report.error(
                        "E008", f"'{quest_id}' has duplicate objective id '{objective_id}'"
                    )
                seen_objectives.add(objective_id)

            # An AnyOne stage whose every branch is stat-gated is only passable by
            # a build that meets one of the gates. Low-stat builds hard-block here.
            if stage.get("completionMode") == "AnyOne" and objectives:
                gated = [
                    o for o in objectives
                    if any(
                        isinstance(r, dict) and r.get("type") == "Stat"
                        for r in o.get("requires", [])
                    )
                ]
                if len(gated) == len(objectives):
                    report.error(
                        "E011",
                        f"'{quest_id}' stage '{stage.get('stageId')}' is AnyOne but every "
                        f"option is stat-gated; no ungated path exists",
                    )

        if not quest.get("failureConditions"):
            report.warn("W101", f"'{quest_id}' declares no failureConditions")
        if not quest.get("rewards"):
            report.warn("W103", f"'{quest_id}' declares no rewards")


def check_actor_policies(
    quests: dict[str, dict], policies: dict[str, dict], report: Report
) -> None:
    """Every NPC an objective depends on needs a death/absence policy."""
    actor_objective_types = {"Interact", "Escort", "Deliver"}

    for quest_id, quest in quests.items():
        referenced: set[str] = set()

        giver = quest.get("offer", {}).get("giverNpcId")
        if giver:
            referenced.add(giver)

        for objective in iter_objectives(quest):
            if objective.get("type") in actor_objective_types:
                for key in ("target", "recipient"):
                    value = objective.get(key)
                    if isinstance(value, str) and value.startswith("npc_"):
                        referenced.add(value)

        local = quest.get("actorPolicies", {})
        for actor in sorted(referenced):
            if actor not in policies and actor not in local:
                report.error(
                    "E009",
                    f"'{quest_id}' depends on actor '{actor}' with no declared policy "
                    f"(immortal / auto-resolve / graceful-fail / respawn / successor)",
                )


POLICY_REQUIREMENTS = {
    # policy name -> (required fields, human-readable purpose)
    "SuccessorTransfer": (("successor",), "the actor that inherits the role"),
    "LootTurnIn": (("tokenItem", "fallbackTurnInActorId"), "the dropped token and the fallback recipient"),
    "AutoResolveByForce": (("resolvesObjective",), "the objective the kill resolves"),
}


def _objectives_in_stage(stage: dict) -> list[dict]:
    """Objectives of one stage, with non-dict entries dropped (schema errors
    for those were already reported by check_schema)."""
    raw = stage.get("objectives", [])
    if not isinstance(raw, list):
        raw = []
    optional = stage.get("optionalObjectives", [])
    if isinstance(optional, list):
        raw = raw + optional
    return [o for o in raw if isinstance(o, dict)]


def iter_objectives(quest: dict):
    """Every objective dict of a quest across all stages. Safe on malformed data."""
    for stage in quest.get("stages", []):
        if isinstance(stage, dict):
            yield from _objectives_in_stage(stage)


def all_objective_ids(quest: dict) -> set[str]:
    ids = set()
    for objective in iter_objectives(quest):
        if objective.get("objectiveId"):
            ids.add(objective["objectiveId"])
    return ids


def check_policy_preconditions(
    quests: dict[str, dict], policies: dict[str, dict], report: Report
) -> None:
    """A policy whose preconditions are unmet is worse than no policy: it looks
    handled in review and softlocks at runtime."""
    for quest_id, quest in quests.items():
        merged = dict(policies)
        merged.update(quest.get("actorPolicies", {}))
        objective_ids = all_objective_ids(quest)

        giver = quest.get("offer", {}).get("giverNpcId")
        is_main = quest.get("type") == "Main"

        for actor_id, policy_def in merged.items():
            if not isinstance(policy_def, dict):
                report.error(
                    "E000",
                    f"'{quest_id}' actor '{actor_id}' has a non-object policy entry",
                )
                continue
            policy = policy_def.get("policy")
            if not policy:
                report.error("E013", f"'{quest_id}' actor '{actor_id}' has a policy entry with no 'policy' field")
                continue

            required, purpose = POLICY_REQUIREMENTS.get(policy, ((), ""))
            for field in required:
                if not policy_def.get(field):
                    report.error(
                        "E014",
                        f"'{quest_id}' actor '{actor_id}' uses {policy} but is missing "
                        f"'{field}' ({purpose})",
                    )

            # AutoResolveByForce must name an objective that actually exists.
            target = policy_def.get("resolvesObjective")
            if policy == "AutoResolveByForce" and target and target not in objective_ids:
                report.error(
                    "E015",
                    f"'{quest_id}' actor '{actor_id}' resolves to unknown objective '{target}'",
                )

            # A main-path giver that can be lost outright is a progression block.
            if is_main and actor_id == giver and policy in {"GracefulFail", "Respawns"}:
                report.error(
                    "E016",
                    f"'{quest_id}' is Main but its giver '{actor_id}' uses {policy}; "
                    f"use Immortal, SuccessorTransfer, or LootTurnIn",
                )

            if policy == "GracefulFail" and not quest.get("isFailable", True):
                report.warn(
                    "W105",
                    f"'{quest_id}' actor '{actor_id}' uses GracefulFail but the quest is not marked isFailable",
                )


def check_counter_sources(quests: dict[str, dict], report: Report) -> None:
    """Collect/Reach objectives track world state and should be Derived; a Stored
    counter for them desyncs on reload after the player drops the item."""
    derivable = {"Collect", "Reach"}
    for quest_id, quest in quests.items():
        for objective in iter_objectives(quest):
            if objective.get("type") not in derivable:
                continue
            source = objective.get("countSource")
            if source is None:
                report.warn(
                    "W106",
                    f"'{quest_id}' objective '{objective.get('objectiveId')}' "
                    f"({objective.get('type')}) declares no countSource; default it to Derived",
                )
            elif source == "Stored":
                    report.warn(
                        "W107",
                        f"'{quest_id}' objective '{objective.get('objectiveId')}' "
                        f"({objective.get('type')}) is Stored; Derived cannot desync on reload",
                    )


def check_item_rules(
    quests: dict[str, dict], item_rules: dict[str, dict], report: Report
) -> None:
    """Quest items must declare what happens when the player loses them."""
    for quest_id, quest in quests.items():
        for objective in iter_objectives(quest):
            if objective.get("type") not in {"Collect", "Deliver"}:
                continue
            item = objective.get("item")
            # Currencies cannot be destroyed or sold, so they need no rule.
            if not isinstance(item, str) or item.startswith("cur_"):
                continue

            rule = (item_rules.get(item) if isinstance(item_rules, dict) else None) \
                or quest.get("itemRules", {}).get(item)
            if not rule:
                report.error(
                    "E010",
                    f"'{quest_id}' requires item '{item}' with no loss rule "
                    f"(nonSellable / reobtainable / vendorBuyback)",
                )
                continue

            sources = rule.get("worldSourceCount") if isinstance(rule, dict) else None
            required = objective.get("count", 1)
            if not _is_int(required):
                report.warn(
                    "W102",
                    f"'{quest_id}' objective '{objective.get('objectiveId')}' has a "
                    f"non-numeric count '{required}'; skipping the supply check",
                )
                continue
            if isinstance(sources, int) and sources > 0 and required > sources * 0.6:
                    report.warn(
                        "W102",
                        f"'{quest_id}' requires {required}x '{item}' but only {sources} "
                        f"world sources exist (>60% of supply)",
                    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a quest definition graph.")
    parser.add_argument("quest_dir", type=Path, help="directory containing quest *.json files")
    parser.add_argument("--policies", type=Path, help="actor policy JSON: {npc_id: {policy: ...}}")
    parser.add_argument("--exclusives", type=Path, help="exclusive group JSON: {exclusiveGroups: [...]}")
    parser.add_argument("--items", type=Path, help="item rule JSON: {item_id: {...}}")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args()

    if not args.quest_dir.is_dir():
        print(f"Not a directory: {args.quest_dir}", file=sys.stderr)
        return 2

    def load_optional(path: Path | None, default):
        if not path:
            return default
        if not path.is_file():
            print(f"Warning: {path} not found, skipping those checks", file=sys.stderr)
            return default
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"Warning: {path} is not valid JSON ({exc}), skipping those checks", file=sys.stderr)
            return default
        if default != {} and not isinstance(data, list):
            print(f"Warning: {path} should contain a top-level array, skipping those checks", file=sys.stderr)
            return default
        if default == {} and not isinstance(data, dict):
            print(f"Warning: {path} should contain a top-level object, skipping those checks", file=sys.stderr)
            return default
        return data

    report = Report()
    quests = load_quests(args.quest_dir, report)
    if not quests:
        print(report.render() or "No quests loaded.", file=sys.stderr)
        return 2

    policies = load_optional(args.policies, {})
    item_rules = load_optional(args.items, {})
    exclusives_doc = load_optional(args.exclusives, {})
    groups = exclusives_doc.get("exclusiveGroups", []) if isinstance(exclusives_doc, dict) else []

    check_schema(quests, report)
    check_references(quests, report)

    cycle = find_cycle(quests)
    if cycle:
        report.error("E003", "circular prerequisite chain: " + " -> ".join(cycle))
    else:
        # Reachability is only meaningful on an acyclic graph; a cycle makes every
        # node in it unreachable and would flood the report with consequences.
        check_reachability(quests, report)

    check_satisfiability(quests, groups, report)
    check_structure(quests, report)
    check_counter_sources(quests, report)
    check_policy_preconditions(quests, policies, report)
    if policies:
        check_actor_policies(quests, policies, report)
    if item_rules:
        check_item_rules(quests, item_rules, report)

    print(f"Validated {len(quests)} quests from {args.quest_dir}")
    rendered = report.render()
    if rendered:
        print(rendered)
    print(f"\n{len(report.errors)} error(s), {len(report.warnings)} warning(s)")

    if not report.ok:
        return 1
    if args.strict and report.warnings:
        print("Failing due to --strict.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
