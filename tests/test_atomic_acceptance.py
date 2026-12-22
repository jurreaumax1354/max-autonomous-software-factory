"""Faults in local synthetic acceptance. No operational transport or authority."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from factory.runtime import acceptance
from tools.governor_bridge import JOB, SyntheticBridge, exercise


class AtomicTests(unittest.TestCase):
    def bridge(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return SyntheticBridge(Path(directory.name))

    def rejected(self, bridge):
        self.assertFalse(exercise(bridge)["trace"]["result_accepted"])
        root = bridge.root / JOB
        self.assertFalse((root / "manifest.json").exists())
        self.assertFalse(json.loads((root / "report.json").read_bytes())["gate_a"])
        return root

    def test_withdrawal_during_validation_or_after_provider_reply(self):
        for stage in ("validate", "returned", "changed_back", "unavailable", "timeout"):
            with self.subTest(stage=stage):
                bridge = self.bridge()
                original = bridge.decide
                count = 0

                def decide(request):
                    nonlocal count
                    if request.action == "package":
                        count += 1
                        if count == 2:
                            if stage == "validate":
                                bridge.source.revoked = True
                            if stage == "timeout":
                                raise TimeoutError
                            if stage == "unavailable":
                                raise OSError
                    reply = original(request)
                    if count == 2 and stage in {"returned", "changed_back"}:
                        bridge.source.revoked = True
                        if stage == "changed_back":
                            bridge.source.revoked = False
                    return reply

                with patch.object(bridge, "decide", side_effect=decide):
                    root = self.rejected(bridge)
                self.assertEqual(count, 2)
                self.assertEqual(acceptance.reconcile(root), "UNACCEPTED")

    def test_expiry_at_commit_and_conflicting_local_generation(self):
        publish = acceptance._publish
        for fault in ("expired", "generation", "audit"):
            with self.subTest(fault=fault):
                bridge = self.bridge()

                def before_link(path, data, validate):
                    if fault == "generation":
                        bridge.acceptance_fence.generation += 1
                    if fault == "audit":
                        (path.parent / "audit.jsonl").write_text("{}")
                    if fault == "expired":
                        with patch.object(acceptance, "datetime") as clock:
                            clock.now.return_value = datetime.now(timezone.utc) + timedelta(hours=1)
                            return publish(path, data, validate)
                    return publish(path, data, validate)

                with patch.object(acceptance, "_publish", before_link):
                    root = self.rejected(bridge)
                self.assertFalse((root / "acceptance.json").exists())

    def test_wrong_scope_and_reused_package_decision(self):
        for field in ("job", "product", "tier", "target", "assignment", "replay", "expanded"):
            with self.subTest(field=field):
                bridge = self.bridge()
                original = bridge.decide
                first = None

                def altered(request):
                    nonlocal first
                    if request.action == "package" and first is not None:
                        if field == "replay":
                            return first
                        if field == "expanded":
                            bridge.source.denied = frozenset({"package"})
                    reply = original(request)
                    if request.action == "package":
                        first = reply
                    return reply

                accept = acceptance.accept

                def swap(root, payload, result, *args):
                    if field in result:
                        result[field] = "other"
                    return accept(root, payload, result, *args)

                with patch.object(bridge, "decide", altered), patch.object(acceptance, "accept", swap):
                    root = self.rejected(bridge)
                self.assertFalse((root / "acceptance.json").exists())

    def test_competing_commits_and_replay_preserve_single_manifest(self):
        bridge = self.bridge()
        original = acceptance.accept
        winners = []

        def compete(root, payload, result, fence, generation, refresh, record):
            proof = refresh()
            barrier = Barrier(2, timeout=5)

            def contender():
                barrier.wait()
                try:
                    return original(root, payload, result, fence, generation, lambda: proof, record)
                except (ValueError, FileExistsError):
                    return None

            with ThreadPoolExecutor(2) as pool:
                winners.extend(filter(None, pool.map(lambda _: contender(), range(2))))
            with self.assertRaises((ValueError, FileExistsError)):
                original(root, payload, result, fence, generation, lambda: proof, record)
            return winners[0]

        with patch.object(acceptance, "accept", compete):
            self.assertTrue(exercise(bridge)["trace"]["result_accepted"])
        root = bridge.root / JOB
        commit = json.loads((root / "acceptance.json").read_bytes())
        self.assertEqual(winners, [commit["transaction"]])
        self.assertEqual(acceptance.reconcile(root), "COMPLETE")
        self.assertEqual(commit["authorization"]["bridge"]["scope"]["assignment"],
                         commit["result"]["assignment"])
        self.assertEqual(commit["authorization"]["bridge"]["decision"],
                         commit["authorization"]["decision_id"])

    def test_restart_never_promotes_interrupted_output(self):
        # SystemExit escapes all normal task failure handlers. Reconcile in a new process.
        for stage, expected in (
            ("before_refresh", "UNACCEPTED"), ("after_refresh", "UNACCEPTED"),
            ("commit", "UNACCEPTED"), ("after_commit", "COMMIT_UNCONFIRMED"),
            ("before_manifest", "COMMITTED_INCOMPLETE"), ("manifest", "COMMITTED_INCOMPLETE"),
            ("after_manifest", "COMMITTED_INCOMPLETE"),
        ):
            with self.subTest(stage=stage):
                bridge = self.bridge()
                publish = acceptance._publish
                accept = acceptance.accept

                def interrupted(root, payload, result, fence, generation, refresh, record):
                    if stage == "before_refresh":
                        raise SystemExit
                    return accept(root, payload, result, fence, generation, refresh, record)

                def stop(path, data, validate):
                    commit = path.name == "acceptance.json"
                    if stage == ("after_refresh" if commit else "before_manifest"):
                        raise SystemExit
                    if stage == ("commit" if commit else "manifest"):
                        with patch.object(acceptance.os, "link", side_effect=SystemExit):
                            publish(path, data, validate)
                    publish(path, data, validate)
                    if stage == ("after_commit" if commit else "after_manifest"):
                        raise SystemExit

                with patch.object(acceptance, "_publish", stop), patch.object(
                        acceptance, "accept", interrupted), self.assertRaises(SystemExit):
                    exercise(bridge)
                root = bridge.root / JOB
                restart = subprocess.run([sys.executable, "-m", "factory.runtime.acceptance", str(root)],
                                         capture_output=True, text=True, timeout=5)
                self.assertEqual(restart.stdout.strip(), expected, restart.stderr)
                self.assertEqual(restart.returncode, 1)
                self.assertEqual((root / "manifest.json").exists(), stage == "after_manifest")
                self.assertFalse((root / "report.json").exists())

    def test_no_freshness_primitive_blocks_even_a_valid_proposal(self):
        bridge = self.bridge()
        with patch.object(SyntheticBridge, "acceptance_fence", None):
            root = self.rejected(bridge)
        self.assertEqual(acceptance.reconcile(root), "UNACCEPTED")

    def test_exclusive_link_never_replaces_a_prior_commit(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "acceptance.json"
            barrier = Barrier(2, timeout=5)

            def try_publish(data):
                try:
                    acceptance._publish(target, data, barrier.wait)
                    return data
                except FileExistsError:
                    return None

            with ThreadPoolExecutor(2) as pool:
                results = list(pool.map(try_publish, (b"one", b"two")))
            self.assertEqual([target.read_bytes()], list(filter(None, results)))
            self.assertFalse((target.parent / "manifest.json").exists())

    def test_uncertain_link_failure_does_not_publish(self):
        link = acceptance.os.link

        def ambiguous(*args):
            link(*args)
            raise OSError("lost commit acknowledgment")

        with patch.object(acceptance.os, "link", ambiguous):
            root = self.rejected(self.bridge())
        self.assertEqual(acceptance.reconcile(root), "COMMIT_UNCONFIRMED")

    def test_reconcile_refuses_tampering_and_orphan_manifest(self):
        bridge = self.bridge()
        self.assertTrue(exercise(bridge)["trace"]["result_accepted"])
        root = bridge.root / JOB
        for name in ("acceptance.json", "manifest.json", "queue-planner.pyz",
                     "audit.jsonl", "report.json"):
            with self.subTest(file=name):
                path = root / name
                original = path.read_bytes()
                path.write_bytes(original + b"!")
                self.assertEqual(acceptance.reconcile(root), "INCONSISTENT")
                path.write_bytes(original)
        (root / "acceptance.json").unlink()
        self.assertEqual(acceptance.reconcile(root), "INCONSISTENT")
