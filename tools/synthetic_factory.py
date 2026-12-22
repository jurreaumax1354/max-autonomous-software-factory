"""Exercise the local runtime with a synthetic, explicitly bounded authority."""

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path

from factory.core.models import ProductionTier, Project, ProjectId
from factory.quality.contracts import RepairPolicy
from factory.runtime.acceptance import LocalFence
from factory.runtime.local import LocalFactory, Objective


@dataclass(frozen=True)
class SyntheticPermission:
    """Test double for the unconnected operational authority; local actions only."""

    root: Path
    denied: frozenset[str] = frozenset()
    acceptance_fence: LocalFence = field(default_factory=LocalFence, init=False, compare=False)
    actions = frozenset({"initialize", "generate", "build", "test", "inventory",
                         "qualify", "package", "complete", "repair"})

    def permits(self, principal: str, action: str, resource: str) -> bool:
        path = Path(resource).resolve()
        return (
            principal == f"local-icv:{action}"
            and action in self.actions
            and action not in self.denied
            and path.parent == self.root.resolve()
            and path.name.startswith("synthetic-")
        )


def objective() -> Objective:
    return Objective(Project(ProjectId("synthetic-converter"), "Temperature Converter",
                             ProductionTier.MICRO))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Existing job output directory")
    args = parser.parse_args()
    job = LocalFactory(SyntheticPermission(args.output), RepairPolicy(1)).run(
        objective(), args.output, faulty_fixture=True)
    print(job)
    if not json.loads((job / "report.json").read_text())["local_delivery_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
