"""Bounded, non-recursive Spawn (interfaces/spawn.md), implemented as a policy gate.

What "spawn" means here: a role may ask the orchestrator to run ONE pre-defined child role from a fixed
allow-list. A child is code plus a fixed prompt, never new code, new prompts, or a chat agent.
Limits (hard ceilings in config.py; config can only lower them):
  * depth: a child sits at depth 1 and cannot spawn (max depth 1). Recursion is impossible by construction.
  * count: at most max_children_per_run (ceiling 2) children per run.
  * cost: refused when the model-call budget cannot cover the child.
  * triggers: only a named trigger (an unresolved disagreement) justifies a spawn, never ambition.
  * model output never spawns anything: a model reply that asks for more agents is ignored and logged.
Every decision, approved or refused, is recorded with its reason. A child inherits every charter rule
and has an explicit right to challenge its parent (its dissent is recorded, never overruled).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from sanctuary_p1.adapters.base import now_iso

CHARTER_INHERITED = [
    "No Seer paywalls (charter 9).",
    "No diagnostic authority: claims are checked, never people (charter 2).",
    "Empirical findings kept separate from speculation (charter 3).",
    "Minority views and uncertainty are kept, never averaged away.",
    "Consent and opt-out apply (charter 1, 4).",
    "Environmental accounting applies (charter 7).",
    "The child may not spawn.",
]
CHILD_KINDS = {
    "second_opinion_verifier": {
        "description": "Runs the fixed verifier prompt once, on a model family not already used in this run.",
        "may_spawn": False, "may_challenge_parent": True,
    },
}
TRIGGERS = {"unresolved_disagreement"}


@dataclass
class SpawnDecision:
    approved: bool
    reason: str
    kind: str
    trigger: str
    parent_role: str
    parent_depth: int
    child_depth: int | None
    gap: str
    justification: str
    decided_at: str = field(default_factory=now_iso)
    charter_inherited: list = field(default_factory=list)
    may_challenge_parent: bool = False
    may_spawn: bool = False

    def as_dict(self) -> dict:
        return dict(self.__dict__)


class SpawnPolicy:
    def __init__(self, max_depth: int, max_children: int, max_model_calls: int):
        self.max_depth, self.max_children, self.max_calls = max_depth, max_children, max_model_calls
        self.log: list[SpawnDecision] = []

    @property
    def children_approved(self) -> int:
        return sum(1 for d in self.log if d.approved)

    def request(self, *, parent_role: str, parent_depth: int, kind: str, trigger: str, gap: str, justification: str,
                calls_used: int, calls_needed: int, model_available: bool = True) -> SpawnDecision:
        def decide(ok: bool, reason: str) -> SpawnDecision:
            spec = CHILD_KINDS.get(kind, {})
            d = SpawnDecision(approved=ok, reason=reason, kind=kind, trigger=trigger, parent_role=parent_role,
                              parent_depth=parent_depth, child_depth=parent_depth + 1 if ok else None, gap=gap,
                              justification=justification,
                              charter_inherited=list(CHARTER_INHERITED) if ok else [],
                              may_challenge_parent=bool(ok and spec.get("may_challenge_parent")),
                              may_spawn=False)
            self.log.append(d)
            return d

        if kind not in CHILD_KINDS:
            return decide(False, f"refused: unknown child kind {kind!r} (allow-list: {sorted(CHILD_KINDS)})")
        if trigger not in TRIGGERS:
            return decide(False, f"refused: {trigger!r} is not a recognised trigger")
        if not gap.strip() or not justification.strip():
            return decide(False, "refused: a gap statement and a proportionality justification are required (spawn.md inputs)")
        if parent_depth + 1 > self.max_depth:
            return decide(False, f"refused: depth limit {self.max_depth} reached (parent depth {parent_depth}); children cannot spawn")
        if self.children_approved >= self.max_children:
            return decide(False, f"refused: child limit {self.max_children} reached")
        if calls_used + calls_needed > self.max_calls:
            return decide(False, f"refused: model-call budget {self.max_calls} cannot cover {calls_needed} more call(s) ({calls_used} used)")
        if not model_available:
            return decide(False, "refused: no unused, license-permitted model family is available")
        return decide(True, "approved: within depth, count and cost limits")
