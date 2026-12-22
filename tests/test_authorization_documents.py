"""Checks for the documented authorization contract and safeguards."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "docs/governance/manufacturing-authorization-policy.md"
ARCHITECTURE = ROOT / "docs/architecture/authorization-architecture.md"
CONTRACTS = ROOT / "docs/architecture/kernel-contracts.md"
DECISIONS = ROOT / "docs/governance/founder-decision-register.md"

STARTING_CONTRACT = '''export type AuthorizationGate =
  | "AUTH_0"
  | "AUTH_1"
  | "AUTH_2"
  | "AUTH_3"
  | "AUTH_4";

export type AuthorizationDecision =
  | "authorized"
  | "denied"
  | "blocked"
  | "revision_required";

export interface ManufacturingAuthorization {
  id: string;
  projectId: string;
  jobId?: string;
  gate: AuthorizationGate;
  decision: AuthorizationDecision;
  authorizedBy: string;
  scope: {
    repositories: string[];
    targets: string[];
    permittedActions: string[];
    maxSpendUSD: number;
  };
  issuedAt: string;
  expiresAt?: string;
  evidenceReferences: string[];
}'''


def normalize(text):
    return re.sub(r"\s+", " ", text)


class AuthorizationDocumentTests(unittest.TestCase):
    def test_starting_contract_preserves_founder_supplied_fields(self):
        text = CONTRACTS.read_text(encoding="utf-8")
        blocks = re.findall(r"```typescript\n(.*?)\n```", text, re.DOTALL)
        self.assertEqual(blocks, [STARTING_CONTRACT])

    def test_five_authorization_gates_and_tiers_are_distinct(self):
        text = POLICY.read_text(encoding="utf-8")
        gates_section = text.split("## Five authorization gates", 1)[1].split(
            "## Autonomous work", 1
        )[0]
        gates = re.findall(r"^\| (AUTH-\d) \|", gates_section, re.MULTILINE)
        self.assertEqual(gates, [f"AUTH-{i}" for i in range(5)])
        for tier in ("Micro", "Standard", "Advanced", "Connected", "Enterprise/Immersive"):
            self.assertIn(tier, gates_section)
        self.assertIn("Gate A (Product Complete)", gates_section)
        self.assertIn("Gate B (Distribution Complete)", gates_section)

    def test_external_and_distribution_grants_are_not_inferred(self):
        text = normalize(POLICY.read_text(encoding="utf-8"))
        self.assertIn("It is not inferred from manufacturing authorization.", text)
        self.assertIn("It is not inferred from manufacturing authorization or Gate A.", text)
        self.assertIn("no credential access without scoped permission", text)
        self.assertIn("no external schema or database changes without explicit authorization", text)
        self.assertIn("no ICV self-expansion of permissions", text)
        self.assertIn("maxSpendUSD: 0", text)
        self.assertIn("not a universal approved budget", text)

    def test_autonomy_and_readiness_require_the_documented_boundaries(self):
        text = normalize(POLICY.read_text(encoding="utf-8"))
        self.assertIn("demonstrated operational capabilities and evidence, not registered capabilities alone", text)
        self.assertIn("Ordinary in-scope choices do not require routine renewed Founder approval", text)
        self.assertIn("Independent tasks whose own applicable authorization, readiness and limits remain valid may continue", text)

    def test_portal_runner_remains_unauthorized(self):
        text = POLICY.read_text(encoding="utf-8").split("## Portal Runner status", 1)[1]
        self.assertIn("MAX-FACTORY-T1-JOB-001", text)
        expected = {
            "AUTH-0": "NOT VERIFIED",
            "AUTH-1": "NOT GRANTED",
            "AUTH-2": "NOT ACTIVATED",
            "AUTH-3": "NOT ESTABLISHED",
            "Gate A": "NOT EVALUATED",
            "AUTH-4": "NOT GRANTED",
            "Gate B": "NOT EVALUATED",
        }
        rows = dict(re.findall(r"^\| (AUTH-\d|Gate [AB]) \| ([A-Z ]+) \|$", text, re.MULTILINE))
        self.assertEqual(rows, expected)

    def test_founder_decisions_and_seven_contracts_remain_visible(self):
        decisions = normalize(DECISIONS.read_text(encoding="utf-8")).lower()
        self.assertIn("**pending**", decisions)
        for topic in ("max-standards ownership", "standards review intervals",
                      "qualification thresholds", "exception and waiver authority"):
            self.assertIn(topic, decisions)
        text = CONTRACTS.read_text(encoding="utf-8")
        for name in ("QualificationRequirement", "PlatformQualificationProfile",
                     "QualificationEvidence", "QualificationResult", "GameplayQualification",
                     "ProductCompletionGate", "DistributionCompletionGate"):
            self.assertIn(f"`{name}`", text)

    def test_linked_docs_exist_and_enforcement_is_proposed(self):
        text = normalize(ARCHITECTURE.read_text(encoding="utf-8"))
        for term in ("DOCUMENTED_ONLY", "scope", "expiry", "revocation", "every protected action"):
            self.assertIn(term, text)
        for path in (ROOT / "docs").rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if "://" not in target and not target.startswith("#"):
                    with self.subTest(document=path, target=target):
                        self.assertTrue((path.parent / target.split("#", 1)[0]).is_file())


if __name__ == "__main__":
    unittest.main()
