"""Consistency checks for the proposed authorization lifecycle design."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHITECTURE = ROOT / "docs/architecture/authorization-architecture.md"
CONTRACTS = ROOT / "docs/architecture/kernel-contracts.md"
POLICY = ROOT / "docs/governance/manufacturing-authorization-policy.md"


def normalized(path):
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


class AuthorizationLifecycleDocumentationTests(unittest.TestCase):
    def test_transition_table_covers_the_proposed_lifecycle(self):
        text = ARCHITECTURE.read_text(encoding="utf-8")
        section = text.split("## Authorization lifecycle and decisions", 1)[1].split(
            "## Effective time, expiry and revocation", 1
        )[0]
        rows = [line for line in section.splitlines() if line.startswith("| ")]
        transitions = [row.split("|")[1].strip() for row in rows[2:]]
        self.assertEqual(transitions, [
            "PROPOSED → PENDING_APPROVAL",
            "PENDING_APPROVAL → AUTHORIZED",
            "PENDING_APPROVAL → DENIED",
            "PENDING_APPROVAL → REVISION_REQUIRED",
            "REVISION_REQUIRED → PROPOSED",
            "AUTHORIZED → ACTIVE",
            "AUTHORIZED or ACTIVE → SUSPENDED",
            "SUSPENDED → ACTIVE",
            "Any nonterminal state → REVOKED",
            "Any nonterminal state → EXPIRED",
        ])
        for row in rows[2:]:
            cells = [cell.strip() for cell in row.strip("|").split("|")]
            self.assertEqual(len(cells), 3)
            self.assertTrue(all(cells), row)
        for state in ("PROPOSED", "PENDING_APPROVAL", "AUTHORIZED", "ACTIVE",
                      "SUSPENDED", "REVOKED", "EXPIRED", "DENIED", "REVISION_REQUIRED"):
            self.assertIn(state, section)

    def test_approval_alone_is_not_executable_permission(self):
        text = normalized(ARCHITECTURE)
        self.assertIn("it is not an active executable permission", text)
        self.assertIn("Only the separate activation checks move it to ACTIVE", text)
        self.assertIn("A blocked approval remains PENDING_APPROVAL", text)
        self.assertIn("a blocked active grant is SUSPENDED", text)

    def test_scope_and_factory_context_are_explicit(self):
        text = normalized(CONTRACTS)
        for field in ("factoryId", "projectId", "manufacturingJobId", "productOwnerId",
                      "authorizingPrincipalId", "bemaxExecutorId", "icvIdentityIds",
                      "repositoryId", "ownerId", "tiers", "platforms", "targets",
                      "permittedActions", "prohibitedActions", "resourceLimits",
                      "dependencyAuthorizationIds", "evidenceReferences", "effectiveAt",
                      "expiresAt", "revokedBy", "revocationReason", "revokedAt"):
            with self.subTest(field=field):
                self.assertIn(field, text)
        self.assertIn("without a fabricated project or job", text)
        self.assertIn("Prohibited actions and explicit denies take precedence", text)

    def test_resource_and_task_enforcement_are_separate_from_grants(self):
        text = normalized(ARCHITECTURE)
        for resource in ("Monetary spending", "Compute and build capacity", "Storage",
                         "External services and APIs", "Credentials and signing resources",
                         "Cloud and production infrastructure"):
            with self.subTest(resource=resource):
                self.assertIn(resource, text)
        self.assertIn("Before each task", text)
        self.assertIn("Recheck before protected actions", text)
        self.assertIn("immediately deny affected operations", text)
        self.assertIn("independent tasks may continue", text)
        self.assertIn("does not grant AUTH-3 spending", text)

    def test_revocation_fails_closed_when_audit_is_unavailable(self):
        text = normalized(ARCHITECTURE)
        self.assertIn("revocation, expiry and emergency containment must still fail closed immediately", text)
        self.assertIn("If no durable channel is available, keep affected work blocked", text)
        self.assertIn("DENIED, REVOKED and EXPIRED are terminal for that record", text)

    def test_scope_changes_require_new_review_and_cannot_be_self_granted(self):
        text = normalized(ARCHITECTURE)
        self.assertIn("material changes require a new proposal and review", text)
        self.assertIn("delegation must not exceed its grantor's scope, time or budget", text)
        self.assertIn("executors may not alter policy, bypass enforcement or self-expand permissions", text)

    def test_protected_actions_require_auditable_outcomes(self):
        text = normalized(ARCHITECTURE)
        self.assertIn("Persist append-only authorization decisions and audit events", text)
        self.assertIn("Record a traceable attempt, decision and outcome for every protected action", text)
        self.assertIn("if durable audit cannot be established, block the operation", text)

    def test_pending_delegation_authority_is_not_assigned(self):
        decisions = ROOT / "docs/governance/founder-decision-register.md"
        text = normalized(decisions).split("In addition, the following decisions are **PENDING**:", 1)[1]
        for decision in ("Approver delegation", "Revoker delegation",
                         "Delegation validity and revocation rules"):
            with self.subTest(decision=decision):
                self.assertIn(f"**{decision}:** The Founder must decide", text)

    def test_gate_systems_remain_distinct(self):
        text = normalized(POLICY)
        self.assertIn("separate from Gate A (Product Complete) and Gate B (Distribution Complete)", text)
        self.assertIn("It is not inferred from manufacturing authorization or Gate A.", text)
        self.assertIn("An approved decision must also be activated", text)


if __name__ == "__main__":
    unittest.main()
