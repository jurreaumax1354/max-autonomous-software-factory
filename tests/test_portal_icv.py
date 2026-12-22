"""Synthetic shape and lineage checks; no private executor is attached."""

import copy
from dataclasses import replace
import unittest

from factory.runtime.portal_icv import (
    PortalIcvAssignment, correlate_project_icv_draft,
)


class PortalIcvTests(unittest.TestCase):
    def setUp(self):
        self.assignment = PortalIcvAssignment(
            "synthetic-project", "synthetic-step", "synthetic-workflow",
            "synthetic-assignment", "analysis-icv", "analysis", "fixture-provider", "fixture-model",
        )
        self.draft = {
            "projectId": "synthetic-project", "stepId": "synthetic-step",
            "workflowId": "synthetic-workflow", "assignmentId": "synthetic-assignment",
            "icvId": "analysis-icv", "summary": "Draft ready for review.",
            "payload": {
                "text": "Synthetic draft", "completedBy": "analysis-icv",
                "provider": "fixture-provider", "model": "fixture-model", "requiresReview": True,
            },
        }

    def test_correlates_only_expected_draft_shape(self):
        actual = correlate_project_icv_draft(self.assignment, self.draft)
        self.assertIsNotNone(actual)
        self.assertEqual(actual.assignment, self.assignment)
        self.assertEqual(actual.summary, self.draft["summary"])

    def test_rejects_cross_lineage_or_missing_workflow(self):
        for key in ("projectId", "stepId", "workflowId", "assignmentId", "icvId"):
            with self.subTest(field=key):
                foreign = {**self.draft, key: "other-identity"}
                self.assertIsNone(correlate_project_icv_draft(self.assignment, foreign))
        no_workflow = {key: value for key, value in self.draft.items() if key != "workflowId"}
        self.assertIsNone(correlate_project_icv_draft(self.assignment, no_workflow))

    def test_rejects_wrong_capability_and_payload_attribution(self):
        self.assertIsNone(correlate_project_icv_draft(
            replace(self.assignment, capability="writing"), self.draft,
        ))
        for key, value in (("completedBy", "writer-icv"), ("provider", "other"),
                           ("model", "other"), ("requiresReview", 1), ("text", "")):
            with self.subTest(field=key):
                wrong = copy.deepcopy(self.draft)
                wrong["payload"][key] = value
                self.assertIsNone(correlate_project_icv_draft(self.assignment, wrong))

    def test_running_or_denied_response_cannot_be_taken_as_a_draft(self):
        self.assertIsNone(correlate_project_icv_draft(None, self.draft))
        for result in ({"status": "running"}, {"error": "Not authorized"}, {}):
            with self.subTest(result=result):
                self.assertIsNone(correlate_project_icv_draft(self.assignment, result))
