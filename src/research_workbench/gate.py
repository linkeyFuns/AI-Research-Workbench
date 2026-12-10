"""Release gate for research artifacts.

Generation, machine checking and human review are recorded separately and are
bound to one object version and content hash. Editing a YAML or JSON file can
never produce an approval: approvals exist only as gate records written by an
explicit review action.
"""

from __future__ import annotations

import json
from typing import Any

from .errors import GateError, ValidationError
from .models import (Artifact, ArtifactState, Review, ReviewDimension, ReviewStatus,
                     VETO_DIMENSIONS, utc_now)
from .registry import Registry

TRANSITIONS: dict[ArtifactState, set[ArtifactState]] = {
    ArtifactState.draft: {ArtifactState.generated, ArtifactState.blocked, ArtifactState.stale},
    ArtifactState.generated: {ArtifactState.machine_checked, ArtifactState.needs_revision,
                              ArtifactState.blocked, ArtifactState.stale},
    ArtifactState.machine_checked: {ArtifactState.human_reviewed, ArtifactState.needs_revision,
                                    ArtifactState.rejected, ArtifactState.blocked, ArtifactState.stale},
    ArtifactState.human_reviewed: {ArtifactState.approved, ArtifactState.needs_revision,
                                   ArtifactState.rejected, ArtifactState.blocked, ArtifactState.stale},
    ArtifactState.approved: {ArtifactState.released, ArtifactState.needs_revision,
                             ArtifactState.stale, ArtifactState.superseded},
    ArtifactState.released: {ArtifactState.superseded, ArtifactState.stale},
    ArtifactState.needs_revision: {ArtifactState.draft, ArtifactState.generated, ArtifactState.blocked},
    ArtifactState.rejected: {ArtifactState.draft, ArtifactState.superseded},
    ArtifactState.blocked: {ArtifactState.draft, ArtifactState.generated},
    ArtifactState.stale: {ArtifactState.generated, ArtifactState.needs_revision, ArtifactState.superseded},
    ArtifactState.superseded: set(),
}

MACHINE_RESULTS = ("passed", "findings", "failed", "blocked")
DECISIONS = ("approved", "needs_revision", "rejected")


class Gate:
    def __init__(self, registry: Registry, standards: list | None = None):
        self.registry = registry
        # When a standards registry is supplied, a release must name a standard
        # that exists there and carries a specific version.
        self.standards = standards

    # ------------------------------------------------------------- transitions

    def _artifact(self, artifact_id: str) -> Artifact:
        obj = self.registry.get(artifact_id)
        if not isinstance(obj, Artifact):
            raise GateError(f"{artifact_id} is a {obj.kind}, not an artifact")
        return obj

    def _move(self, artifact: Artifact, target: ArtifactState, actor: str, reason: str) -> Artifact:
        allowed = TRANSITIONS[artifact.state]
        if target not in allowed:
            raise GateError(
                f"{artifact.id} cannot move from {artifact.state.value} to {target.value}; "
                f"allowed: {', '.join(sorted(item.value for item in allowed)) or 'none'}"
            )
        updated = self.registry.update(artifact.id, {"state": target.value}, actor)
        self.registry.record_event(actor, "gate", artifact.id, f"{artifact.state.value} -> {target.value}: {reason}")
        return updated  # type: ignore[return-value]

    # ------------------------------------------------------------- generation

    def record_generation(self, artifact_id: str, actor: str) -> Artifact:
        artifact = self._artifact(artifact_id)
        if artifact.state is ArtifactState.draft:
            return self._move(artifact, ArtifactState.generated, actor, "generated")
        if artifact.state in {ArtifactState.needs_revision, ArtifactState.blocked, ArtifactState.stale}:
            return self._move(artifact, ArtifactState.generated, actor, "regenerated")
        raise GateError(f"{artifact_id} is already {artifact.state.value}")

    # ---------------------------------------------------------- machine checks

    def record_machine_check(self, artifact_id: str, checks: dict[str, Any], result: str,
                             actor: str) -> Artifact:
        if result not in MACHINE_RESULTS:
            raise ValidationError(f"Unknown machine-check result {result!r}")
        if not checks:
            raise ValidationError("A machine check must record what was checked")
        artifact = self._artifact(artifact_id)
        if artifact.state not in {ArtifactState.generated, ArtifactState.machine_checked}:
            raise GateError(f"Machine checks require a generated artifact; {artifact_id} is {artifact.state.value}")
        self._supersede_machine_checks(artifact.id)
        with self.registry.db.transaction():
            self.registry.db.execute(
                "INSERT INTO machine_checks (object_id, object_version, object_content_hash, checked_at, "
                "checker, result, checks) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (artifact.id, artifact.version, artifact.content_hash, utc_now(), actor, result,
                 json.dumps(checks, ensure_ascii=False, sort_keys=True)),
            )
        if result == "passed":
            return self._move(artifact, ArtifactState.machine_checked, actor, "machine check passed")
        return self._move(artifact, ArtifactState.needs_revision, actor, f"machine check {result}")

    def latest_machine_check(self, artifact_id: str) -> dict[str, Any] | None:
        """Most recent machine check, or ``None`` when it no longer matches the content."""
        artifact = self._artifact(artifact_id)
        row = self.registry.db.one(
            "SELECT * FROM machine_checks WHERE object_id = ? AND superseded_at IS NULL "
            "ORDER BY id DESC LIMIT 1",
            (artifact_id,),
        )
        if row is None or row["object_content_hash"] != artifact.content_hash:
            return None
        return dict(row)

    # ------------------------------------------------------------ human review

    def record_human_review(self, review_payload: dict[str, Any], actor: str) -> Review:
        """Store a six-dimension review bound to one artifact version and hash."""
        review = Review.model_validate({**review_payload, "kind": "review"})
        artifact = self._artifact(review.target_id)
        if review.target_content_hash != artifact.content_hash:
            raise GateError("Review was written against different content; re-check the artifact")
        if artifact.state not in {ArtifactState.machine_checked, ArtifactState.human_reviewed}:
            raise GateError(
                f"Human review requires a machine-checked artifact; {artifact.id} is {artifact.state.value}"
            )
        stored = self.registry.create("review", review.model_dump(mode="json"), actor)
        self.registry.link(stored.id, artifact.id, "reviewed", actor)
        if stored.overall == ReviewStatus.failed:
            self._move(artifact, ArtifactState.rejected, actor, "human review failed")
        elif stored.overall == ReviewStatus.needs_revision:
            self._move(artifact, ArtifactState.needs_revision, actor, "human review needs revision")
        else:
            self._move(artifact, ArtifactState.human_reviewed, actor, "human review recorded")
        return stored  # type: ignore[return-value]

    def approve(self, artifact_id: str, reviewer: str, scope: str, standard: str,
                evidence: str, unresolved: list[str], decision: str, actor: str) -> Artifact:
        """Record the formal human decision that allows or blocks release."""
        if decision not in DECISIONS:
            raise ValidationError(f"Unknown decision {decision!r}; expected one of {', '.join(DECISIONS)}")
        artifact = self._artifact(artifact_id)
        if artifact.state is not ArtifactState.human_reviewed:
            raise GateError(
                f"Approval requires a human-reviewed artifact; {artifact_id} is {artifact.state.value}"
            )
        review = self._latest_review(artifact)
        if review is None:
            raise GateError("No human review record exists for this artifact version")
        veto_failed = any(
            review.dimensions[name].status is ReviewStatus.failed for name in VETO_DIMENSIONS
        )
        if decision == "approved" and veto_failed:
            raise GateError("Scientific correctness or research integrity failed; approval is not allowed")
        if decision == "approved" and unresolved:
            raise GateError("Unresolved items must be cleared or the artifact must not be approved")
        self._supersede_approvals(artifact.id)
        with self.registry.db.transaction():
            self.registry.db.execute(
                "INSERT INTO approvals (object_id, object_version, object_content_hash, reviewer, reviewed_at, "
                "scope, input_digest, standard, evidence, unresolved, decision) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (artifact.id, artifact.version, artifact.content_hash, reviewer, utc_now(), scope,
                 _input_digest(artifact), standard, evidence,
                 json.dumps(unresolved, ensure_ascii=False), decision),
            )
        target = {
            "approved": ArtifactState.approved,
            "needs_revision": ArtifactState.needs_revision,
            "rejected": ArtifactState.rejected,
        }[decision]
        return self._move(artifact, target, actor, f"human decision: {decision}")

    def current_approval(self, artifact_id: str) -> dict[str, Any] | None:
        artifact = self._artifact(artifact_id)
        row = self.registry.db.one(
            "SELECT * FROM approvals WHERE object_id = ? AND superseded_at IS NULL ORDER BY id DESC LIMIT 1",
            (artifact_id,),
        )
        if row is None:
            return None
        record = dict(row)
        if record["object_content_hash"] != artifact.content_hash:
            return None
        return record

    # ---------------------------------------------------------------- release

    def release(self, artifact_id: str, actor: str) -> Artifact:
        artifact = self._artifact(artifact_id)
        approval = self.current_approval(artifact_id)
        if approval is None:
            raise GateError("Release requires a current approval for this exact version")
        if approval["decision"] != "approved":
            raise GateError(f"Release blocked: the current approval says {approval['decision']}")
        review = self._latest_review(artifact)
        if review is None:
            raise GateError("Release requires a human review record")
        for name in VETO_DIMENSIONS:
            if review.dimensions[name].status is not ReviewStatus.passed:
                raise GateError(f"Release blocked: {name.value} is {review.dimensions[name].status.value}")
        if not artifact.standard_id:
            raise GateError("Release requires the artifact to be bound to an academic standard version")
        self._require_accepted_claims(artifact)
        if self.standards is not None:
            self.require_bindable_standard(artifact.standard_id)
        return self._move(artifact, ArtifactState.released, actor, "released")

    def _require_accepted_claims(self, artifact: Artifact) -> None:
        """A released artifact may not depend on a claim that is not accepted."""
        from .models import Claim, ClaimStatus

        for dependency in artifact.dependencies:
            if not self.registry.exists(dependency):
                continue
            obj = self.registry.get(dependency)
            if isinstance(obj, Claim) and obj.claim_status is not ClaimStatus.accepted:
                raise GateError(
                    f"Release blocked: claim {obj.id} is {obj.claim_status.value}, not accepted"
                )

    def require_bindable_standard(self, standard_id: str):
        """A formal release must name a registered standard with a specific version."""
        from .errors import NotFound
        from .standards import find

        try:
            record = find(self.standards, standard_id)
        except NotFound as exc:
            raise GateError(str(exc)) from None
        if record.anchor() is None:
            raise GateError(
                f"Standard {standard_id} has neither a version nor a verifiable "
                "URL/location/date anchor; a formal release must bind a specific standard"
            )
        return record

    # ---------------------------------------------------------------- helpers

    def mark_stale(self, artifact_id: str, reason: str, actor: str) -> Artifact:
        artifact = self._artifact(artifact_id)
        self._supersede_approvals(artifact.id)
        self._supersede_machine_checks(artifact.id)
        return self._move(artifact, ArtifactState.stale, actor, reason)

    def _latest_review(self, artifact: Artifact) -> Review | None:
        rows = self.registry.db.execute(
            "SELECT e.src_id FROM edges e JOIN objects o ON o.id = e.src_id "
            "WHERE e.dst_id = ? AND e.relation = 'reviewed' AND o.kind = 'review' ORDER BY o.created_at DESC",
            (artifact.id,),
        )
        for row in rows:
            review = self.registry.get(row["src_id"])
            if isinstance(review, Review) and review.target_content_hash == artifact.content_hash:
                return review
        return None

    def _supersede_approvals(self, artifact_id: str) -> None:
        self.registry.db.execute(
            "UPDATE approvals SET superseded_at = ? WHERE object_id = ? AND superseded_at IS NULL",
            (utc_now(), artifact_id),
        )

    def _supersede_machine_checks(self, artifact_id: str) -> None:
        self.registry.db.execute(
            "UPDATE machine_checks SET superseded_at = ? WHERE object_id = ? AND superseded_at IS NULL",
            (utc_now(), artifact_id),
        )


def _input_digest(artifact: Artifact) -> str:
    """Digest of everything the reviewer actually looked at."""
    from .hashing import content_hash

    return content_hash({
        "artifact": artifact.content_hash,
        "files": [item.model_dump(mode="json") for item in artifact.files],
        "dependencies": sorted(artifact.dependencies),
    })
