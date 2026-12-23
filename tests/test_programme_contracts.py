"""Integration checkpoint before dispatch; no SDK or browser dependency."""
import unittest

from factory.runtime.product_intake import _digest
from test_consolidated_export import ConsolidatedTests as _Base
from tools.consolidated_export import branch_id
from tools import consolidated_export as export


class ContractTests(unittest.TestCase):
    setUp = _Base.setUp
    prepare = _Base.prepare

    def test_job_bindings(self):
        self.prepare()
        execution = self.job["execution"]
        plan = execution["plan"]
        self.assertEqual(plan["contract"], "execution-plan/v1")
        self.assertEqual(plan["profile"], "consolidated-export/v1")
        self.assertEqual(execution["sha256"], _digest(plan))
        self.assertFalse(plan["execution_authorized"])
        self.assertFalse(self.job["delivery_authorized"])
        row = export.product_intake.reconcile(self.store, plan["product"]["product_id"], plan["checkpoint"])
        self.assertEqual(row["plan"]["contract"], "production-plan/v1")
        self.assertEqual(row["plan_sha256"], plan["production_plan_sha256"])
        self.assertEqual(row["plan"]["intake_id"], plan["intake_id"])
        for target, identity in self.job["branches"].items():
            self.assertEqual(identity, branch_id(execution["sha256"], target))
            self.assertTrue(plan["destinations"][target]["adapter"])

    def test_no_selection_drift(self):
        self.prepare()
        self.job["required"].pop()
        with self.assertRaises(ValueError):
            export.run(self.store, self.source, self.output, self.job, self.providers)
        self.assertFalse(self.output.exists())


del _Base
