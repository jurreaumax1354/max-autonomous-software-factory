import unittest

from factory.core.models import Job, JobId, LifecycleState, ProductionTier, Project, ProjectId
from factory.delivery.contracts import Gate
from factory.pipelines.contracts import PipelinePlan, PipelineStage
from factory.quality.contracts import RepairPolicy


class ContractTests(unittest.TestCase):
    def test_tiers_and_gates_are_distinct(self):
        self.assertEqual(len(ProductionTier), 5)
        self.assertNotEqual(Gate.PRODUCT_COMPLETE, Gate.DISTRIBUTION_COMPLETE)

    def test_composable_plan_reuses_stages(self):
        stage = PipelineStage(name="test", capability="qualification.test")
        micro = PipelinePlan(ProductionTier.MICRO, (stage,))
        advanced = PipelinePlan(ProductionTier.ADVANCED, (stage,))
        self.assertEqual(micro.stages[0], advanced.stages[0])

    def test_repair_policy_requires_a_finite_nonnegative_budget(self):
        self.assertEqual(RepairPolicy(0).max_attempts, 0)
        for value in (-1, True, None, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    RepairPolicy(value)

    def test_job_belongs_to_project(self):
        project = Project(ProjectId("p1"), "Example", ProductionTier.STANDARD)
        job = Job(JobId("j1"), project.id, LifecycleState.INTAKE)
        self.assertEqual(job.project_id, project.id)


if __name__ == "__main__":
    unittest.main()
