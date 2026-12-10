"""Scientific claims and the evidence that supports or contradicts them.

A claim may only be accepted by an explicit human decision, and only when the
evidence behind it is actually readable: a reference counts as evidence for a
specific claim only when the exact position it was read at is recorded. A
matching title or abstract is not verification.
"""

from __future__ import annotations

from typing import Any

from .errors import GateError, ValidationError
from .models import Claim, ClaimStatus, ReadStatus, Reference, utc_now
from .registry import Registry

DECISIONS = ("accepted", "contested", "refuted", "withdrawn")
EVIDENCE_RELATIONS = ("supports", "contradicts")


def evidence(registry: Registry, claim_id: str) -> dict[str, Any]:
    """Everything linked to a claim, split by whether it supports or contradicts."""
    registry.get(claim_id)
    supporting: list[dict[str, Any]] = []
    contradicting: list[dict[str, Any]] = []
    for edge in registry.upstream(claim_id):
        if edge["relation"] not in EVIDENCE_RELATIONS:
            continue
        obj = registry.get(edge["id"])
        entry = {
            "id": obj.id,
            "kind": obj.kind,
            "title": obj.title,
            "relation": edge["relation"],
            "content_hash": obj.content_hash,
        }
        if isinstance(obj, Reference):
            entry.update({
                "read_status": obj.read_status.value,
                "locator": obj.locator,
                "evidence_kind": obj.evidence_kind.value,
            })
        (supporting if edge["relation"] == "supports" else contradicting).append(entry)
    return {"claim": claim_id, "supporting": supporting, "contradicting": contradicting}


def problems(registry: Registry, claim_id: str) -> list[str]:
    """Why this claim cannot be accepted as it stands."""
    claim = registry.get(claim_id)
    if not isinstance(claim, Claim):
        raise ValidationError(f"{claim_id} is a {claim.kind}, not a claim")
    chain = evidence(registry, claim_id)
    found: list[str] = []
    if not chain["supporting"]:
        found.append("no supporting evidence is linked")
    for item in chain["supporting"]:
        if item["kind"] != "reference":
            continue
        if item["read_status"] == ReadStatus.unread.value:
            found.append(f"supporting reference {item['id']} has not been read")
        if not item["locator"]:
            found.append(
                f"supporting reference {item['id']} records no page, section, figure or table; "
                "a title or abstract match does not verify a claim"
            )
    return found


def review_claim(registry: Registry, claim_id: str, reviewer: str, decision: str,
                 evidence_text: str, actor: str, rationale: str | None = None) -> Claim:
    """Record the human decision that accepts, contests, refutes or withdraws a claim."""
    if decision not in DECISIONS:
        raise ValidationError(f"Unknown decision {decision!r}; expected one of {', '.join(DECISIONS)}")
    if not reviewer.strip():
        raise ValidationError("A claim decision needs a named reviewer")
    if not evidence_text.strip():
        raise ValidationError("A claim decision needs the evidence the reviewer looked at")
    claim = registry.get(claim_id)
    if not isinstance(claim, Claim):
        raise ValidationError(f"{claim_id} is a {claim.kind}, not a claim")

    if decision == "accepted":
        blocking = problems(registry, claim_id)
        if blocking:
            raise GateError("Claim cannot be accepted: " + "; ".join(blocking))
        chain = evidence(registry, claim_id)
        if chain["contradicting"] and not (rationale or "").strip():
            raise GateError(
                "Contradicting evidence is linked ("
                + ", ".join(item["id"] for item in chain["contradicting"])
                + "); accepting the claim needs a written rationale"
            )

    review_id = f"rev-{claim_id}"[:60]
    if not registry.exists(review_id):
        registry.create("review", {
            "id": review_id,
            "title": f"Claim review: {claim.title}",
            "created_by": reviewer,
            "limitations": [],
            "target_id": claim.id,
            "target_version": claim.version,
            "target_content_hash": claim.content_hash,
            "reviewer": reviewer,
            "purpose_and_scope": "evidence sufficiency for the claim",
            "target_standard_and_version": "workbench claim review",
            "dimensions": {
                name: {"status": "pass" if decision == "accepted" else "needs_revision",
                       "evidence": evidence_text}
                for name in ("scientific_correctness", "academic_compliance", "visual_communication",
                             "editability", "reproducibility", "research_integrity")
            },
            "overall": "pass" if decision == "accepted" else "needs_revision",
            "unresolved": [] if decision == "accepted" else [rationale or decision],
        }, actor)
    registry.link(review_id, claim.id, "reviewed", actor)
    registry.record_event(actor, "claim-review", claim.id,
                          f"{reviewer} recorded {decision} at {utc_now()}")
    return registry.update(claim_id, {"claim_status": ClaimStatus(decision).value}, actor)  # type: ignore[return-value]
