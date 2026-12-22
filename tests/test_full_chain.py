"""Check downstream containment at the Factory/ICV/SIM integration boundaries."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from factory.runtime.bemax_interop import FactoryInbox
from tools.bemax_factory_fixture import (
    JOB, PEER, SyntheticProvider, SyntheticResolver, fixture_inspection, prepared, simulator,
)
from tools.sim_distribution_exercise import invocation


class ChainTests(unittest.TestCase):
    def execute(self, simulate, *, denied=(), cached=None, mutate=None):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        provider = SyntheticProvider(root, denied=frozenset(denied), inspect_archive=True)
        decide = provider.decide

        def boundary(request):
            if request.action == "simulate" and mutate:
                mutate(root / JOB)
            return decide(request)

        provider.decide = boundary
        inbox = FactoryInbox(root, SyntheticResolver(provider), simulate,
                             inspection=fixture_inspection(), cached_archive=cached)
        request = prepared()
        ack = inbox.submit(PEER, request)
        self.assertTrue(ack["accepted"])
        self.assertTrue(inbox.submit(PEER, request)["replayed"])
        inbox.run_next()
        inbox.run_next()
        result = inbox.read(PEER, JOB, request["correlation_id"], result=True)
        self.assertEqual(result["correlation_id"], ack["correlation_id"])
        self.assertEqual(result["gate_b_ext"], "BLOCKED")
        return result

    def test_cache_and_icv_denials_prevent_distribution(self):
        for params in (dict(cached=b"wrong archive"), dict(denied={"icv.inspect"})):
            with self.subTest(params=params):
                simulate = Mock()
                result = self.execute(simulate, **params)
                simulate.assert_not_called()
                self.assertNotEqual(result["state"], "completed")
                self.assertNotIn("gate_a", result)
                self.assertNotIn("gate_b_sim", result)

    def test_manifest_or_archive_changed_after_gate_a_never_reaches_sim(self):
        for name in ("manifest.json", "queue-planner.pyz"):
            with self.subTest(name=name):
                simulate = Mock()
                result = self.execute(simulate, mutate=lambda root: (root / name).write_bytes(b"changed"))
                simulate.assert_not_called()
                self.assertEqual(result["state"], "failed")
                self.assertNotIn("artifact", result)

    def test_gate_a_does_not_authorize_simulation(self):
        simulate = Mock()
        result = self.execute(simulate, denied={"simulate"})
        simulate.assert_not_called()
        self.assertEqual(result["gate_a"]["result"], "PASSED")
        self.assertEqual(result["gate_b_sim"]["result"], "GATE_B_SIM_BLOCKED")
        self.assertEqual(result["gate_b_sim"]["reason"], "simulation_not_authorized")

    @unittest.skipUnless(os.getenv("MAX_SIM_TEST_MODEL") and os.getenv("MAX_SIM_TEST_RUNNER"),
                         "requires compiled MAX-SIM and local runner")
    def test_signed_failures_survive_readback_without_retry(self):
        for scenario, status in (("reject", "rejected"), ("publication-failure", "accepted"),
                                 ("rollback", "rollback")):
            with self.subTest(scenario=scenario), TemporaryDirectory() as keys:
                simulate = Mock(wraps=simulator(Path(keys)))
                with patch("tools.bemax_factory_fixture.invocation",
                           side_effect=lambda verifier, _: invocation(verifier, scenario)):
                    result = self.execute(simulate)
                simulate.assert_called_once()
                self.assertEqual(result["state"], "completed")
                self.assertEqual(result["gate_a"]["result"], "PASSED")
                sim = result["gate_b_sim"]
                self.assertEqual((sim["result"], sim["status"]), ("GATE_B_SIM_FAILED", status))
                self.assertIn("sim-receipt.sig", sim["references"])
