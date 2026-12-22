"""Local qualification behavior only; no actual destination is contacted."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import unittest

from factory.runtime.distribution import (
    DistributionScope, DistributionStatus, VerifiedDistributionSnapshot, evaluate_distribution,
)


class StaticEvidence:
    """Scripted response for exercising the local validation boundary."""

    def __init__(self, snapshot):
        self.snapshot = snapshot

    def read_current(self, scope):
        return self.snapshot


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.scope = DistributionScope(
            "job", "product", "rc1", "build", "mobile", "v1", "destination", "a" * 64,
        )
        now = datetime.now(timezone.utc)
        self.snapshot = VerifiedDistributionSnapshot(
            self.scope, "package:1", "account:1", "declarations:1", "authorization:1",
            "submission:1", "outcome:1", "policy:1", "sub-id", "sub-id",
            DistributionStatus.PUBLISHED, DistributionStatus.PUBLISHED,
            now - timedelta(minutes=1), now + timedelta(minutes=5),
        )

    def test_local_package_does_not_imply_destination_completion(self):
        self.assertFalse(evaluate_distribution(self.scope).approved)
        self.assertFalse(evaluate_distribution(self.scope, StaticEvidence(None)).approved)

    def test_only_the_approved_destination_condition_satisfies_gate(self):
        for state in DistributionStatus:
            with self.subTest(state=state):
                result = evaluate_distribution(
                    self.scope, StaticEvidence(replace(self.snapshot, status=state)),
                )
                self.assertEqual(result.status, state)
                self.assertEqual(result.approved, state is DistributionStatus.PUBLISHED)
        accepted = replace(self.snapshot, status=DistributionStatus.ACCEPTED,
                           required_status=DistributionStatus.ACCEPTED)
        result = evaluate_distribution(self.scope, StaticEvidence(accepted))
        self.assertTrue(result.approved)
        self.assertIn(accepted.destination_outcome, result.evidence_references)
        self.assertFalse(evaluate_distribution(self.scope, StaticEvidence(
            replace(accepted, status=DistributionStatus.PUBLISHED),
        )).approved)

    def test_scope_submission_and_provenance_must_match(self):
        variants = (
            replace(self.snapshot, scope=replace(self.scope, profile_version="v2")),
            replace(self.snapshot, scope=replace(self.scope, package_sha256="b" * 64)),
            replace(self.snapshot, scope=replace(self.scope, destination="elsewhere")),
            replace(self.snapshot, outcome_submission_id="different-submission"),
            replace(self.snapshot, completion_policy=""),
            replace(self.snapshot, authorization=""),
            replace(self.snapshot, required_status=DistributionStatus.SUBMITTED),
        )
        for snapshot in variants:
            with self.subTest(snapshot=snapshot):
                self.assertFalse(evaluate_distribution(self.scope, StaticEvidence(snapshot)).approved)

    def test_stale_unverifiable_or_unavailable_evidence_fails_closed(self):
        stale = replace(self.snapshot, expires_at=self.snapshot.observed_at)
        result = evaluate_distribution(self.scope, StaticEvidence(stale))
        self.assertFalse(result.approved)
        self.assertEqual(result.reason, "stale_or_invalid_destination_evidence")

        class Unavailable:
            def read_current(self, scope):
                raise OSError("trusted source disconnected")

        self.assertFalse(evaluate_distribution(self.scope, Unavailable()).approved)

    def test_malformed_release_scope_never_reaches_trusted_source(self):
        class UnexpectedRead:
            calls = 0

            def read_current(self, scope):
                self.calls += 1
                return None

        source = UnexpectedRead()
        for scope in (None, {}, replace(self.scope, build_id=" "), replace(self.scope, package_sha256="")):
            with self.subTest(scope=scope):
                self.assertEqual(evaluate_distribution(scope, source).reason, "invalid_release_scope")
        self.assertEqual(source.calls, 0)

    def test_validated_observation_carries_release_scope_and_receipt(self):
        result = evaluate_distribution(self.scope, StaticEvidence(self.snapshot))
        self.assertTrue(result.approved)
        self.assertEqual(result.scope, self.scope)
        self.assertEqual(result.submission_id, self.snapshot.submission_id)
        self.assertEqual(result.required_status, self.snapshot.required_status)
        self.assertEqual(result.observed_at, self.snapshot.observed_at)
        self.assertEqual(result.expires_at, self.snapshot.expires_at)
        for field in ("job_id", "product_id", "release_candidate", "build_id", "platform"):
            with self.subTest(field=field):
                mismatch = replace(self.snapshot, scope=replace(self.scope, **{field: "other"}))
                denied = evaluate_distribution(self.scope, StaticEvidence(mismatch))
                self.assertFalse(denied.approved)
                self.assertEqual(denied.reason, "evidence_scope_mismatch")
                self.assertIsNone(denied.submission_id)
