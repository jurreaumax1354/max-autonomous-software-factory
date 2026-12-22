"""Synthetic histories test Gate B checks, never destination authentication."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from factory.runtime.destination_verification import (
    AuthenticatedHistory, DestinationEvent, DestinationPolicy, LocalDestinationVerifier,
)
from factory.runtime.distribution import DistributionScope, DistributionStatus as Status, evaluate_distribution


class SyntheticHistorySource:
    def __init__(self, history):
        self.history = history
        self.calls = 0

    def read_verified(self, scope):
        self.calls += 1
        return self.history


class LocalDestinationVerificationTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "archive"
        self.path.write_bytes(b"synthetic test build")
        self.scope = DistributionScope("job", "project", "rc1", "build1", "desktop", "v1",
                                       "fixture", sha256(self.path.read_bytes()).hexdigest())
        now = datetime.now(timezone.utc)
        self.policy = DestinationPolicy("fixture", "desktop", "v1", "test-issuer", "test-owner-policy",
                                        Status.PUBLISHED, timedelta(minutes=5))
        self.validated = DestinationEvent(self.scope, "test-issuer", "validation", Status.VALIDATED,
                                          now - timedelta(minutes=2))
        self.submitted = replace(self.validated, id="submitted", status=Status.SUBMITTED, submission_id="s1")
        self.accepted = replace(self.submitted, id="accepted", status=Status.ACCEPTED)
        self.published = replace(self.submitted, id="published", status=Status.PUBLISHED)
        self.history = AuthenticatedHistory(
            self.scope, "test-issuer", "test-owner-policy", "validation", "eligible", "declared", "auth4",
            now - timedelta(minutes=1), now + timedelta(minutes=2),
            (self.validated, self.submitted, self.accepted, self.published),
        )
        self.source = SyntheticHistorySource(self.history)
        self.verifier = LocalDestinationVerifier(self.path, self.policy, self.source)

    def check(self, *events):
        self.source.history = replace(self.history, events=events)
        return self.verifier.review(self.scope)

    def test_explicit_required_outcome_is_independent_of_earlier_states(self):
        for event in self.history.events:
            with self.subTest(event=event.id):
                index = self.history.events.index(event)
                review = self.check(*self.history.events[:index + 1])
                self.assertIs(review.status, event.status)
                self.assertEqual(evaluate_distribution(self.scope, self.verifier).approved,
                                 event.status is Status.PUBLISHED)
        self.check(self.validated, self.submitted, self.accepted)
        accept_policy = replace(self.policy, required_status=Status.ACCEPTED)
        reviewer = LocalDestinationVerifier(self.path, accept_policy, self.source)
        self.assertTrue(evaluate_distribution(self.scope, reviewer).approved)
        self.assertIs(reviewer.review(self.scope).status, Status.ACCEPTED)

    def test_package_bytes_and_candidate_checked_before_a_history_can_pass(self):
        self.path.write_bytes(b"wrong build")
        self.assertEqual(self.verifier.review(self.scope).reason, "package_digest_mismatch")
        self.assertEqual(self.source.calls, 0)
        self.path.write_bytes(b"synthetic test build")
        for name in ("job_id", "product_id", "build_id", "release_candidate", "profile_version"):
            with self.subTest(field=name):
                changed = replace(self.scope, **{name: "other"})
                self.assertFalse(evaluate_distribution(changed, self.verifier).approved)

    def test_duplicate_evidence_is_idempotent_conflicts_are_rejected(self):
        result = self.check(*self.history.events, self.accepted, self.published)
        self.assertEqual(len(result.event_ids), 4)
        self.assertTrue(evaluate_distribution(self.scope, self.verifier).approved)
        conflict = replace(self.accepted, status=Status.REJECTED)
        result = self.check(self.validated, self.submitted, self.accepted, conflict)
        self.assertEqual(result.reason, "conflicting_outcome_id")
        self.assertFalse(evaluate_distribution(self.scope, self.verifier).approved)
        result = self.check(self.validated, self.submitted, self.accepted, replace(conflict, id="rejected"))
        self.assertEqual(result.reason, "conflicting_or_unordered_history")

    def test_rejection_is_attributable_and_never_implies_acceptance(self):
        rejection = replace(self.submitted, id="reject", status=Status.REJECTED)
        result = self.check(self.validated, self.submitted, rejection)
        self.assertEqual(result.status, Status.REJECTED)
        self.assertEqual(result.snapshot.destination_outcome, "reject")
        self.assertFalse(evaluate_distribution(self.scope, self.verifier).approved)

    def test_mismatched_submission_and_missing_acceptance_are_blocked(self):
        unrelated = replace(self.accepted, submission_id="s2")
        result = self.check(self.validated, self.submitted, unrelated)
        self.assertEqual(result.reason, "submission_mismatch")
        self.assertFalse(evaluate_distribution(self.scope, self.verifier).approved)
        result = self.check(self.validated, self.submitted, self.published)
        self.assertEqual(result.reason, "conflicting_or_unordered_history")

    def test_untrusted_missing_stale_and_incomplete_evidence_fail_closed(self):
        stale = datetime.now(timezone.utc) - timedelta(minutes=6)
        future = datetime.now(timezone.utc) + timedelta(hours=1)
        cases = (
            (None, "trusted_history_unavailable"),
            (replace(self.history, issuer="imposter"), "history_scope_or_trust_mismatch"),
            (replace(self.history, approval_reference="different"), "history_scope_or_trust_mismatch"),
            (replace(self.history, events=(replace(self.validated, issuer="imposter"),)), "invalid_outcome"),
            (replace(self.history, events=(replace(self.validated, occurred_at=future),)), "invalid_outcome"),
            (replace(self.history, authorization=""), "incomplete_history"),
            (replace(self.history, observed_at=stale), "invalid_history_window"),
            (replace(self.history, expires_at=stale), "invalid_history_window"),
        )
        for history, reason in cases:
            with self.subTest(reason=reason):
                self.source.history = history
                self.assertEqual(self.verifier.review(self.scope).reason, reason)
                self.assertFalse(evaluate_distribution(self.scope, self.verifier).approved)

    def test_missing_or_revoked_authority_at_next_read_is_not_cached(self):
        self.assertTrue(evaluate_distribution(self.scope, self.verifier).approved)
        self.source.history = None
        self.assertFalse(evaluate_distribution(self.scope, self.verifier).approved)
        self.assertEqual(self.source.calls, 2)
