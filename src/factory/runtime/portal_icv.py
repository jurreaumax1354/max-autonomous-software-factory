"""Correlate Portal Project ICV draft metadata; does not connect or authorize."""

from dataclasses import dataclass
import re
from typing import Mapping


_CAPABILITY_ICV = {
    "analysis": "analysis-icv",
    "writing": "writer-icv",
    "review": "review-icv",
}
_ID = re.compile(r"[A-Za-z0-9_-]{1,120}")


@dataclass(frozen=True)
class PortalIcvAssignment:
    """Expected values from the authorized Portal assignment and provider config."""

    project_id: str
    step_id: str
    workflow_id: str
    assignment_id: str
    icv_id: str
    capability: str
    provider: str
    model: str


@dataclass(frozen=True)
class PortalIcvDraftReference:
    """Correlated draft metadata only; neither authorization nor approval evidence."""

    assignment: PortalIcvAssignment
    summary: str


def correlate_project_icv_draft(
    assignment: PortalIcvAssignment, response: Mapping[str, object],
) -> PortalIcvDraftReference | None:
    """Check a draft returned through a trusted, separately authorized read path.

    Follows Portal's project-icv-gateway.ts response at ce6db3f. The caller
    must supply current, independently verified Portal and Factory scope.
    The response does not attest approval, lease validity or review completion.
    """
    if (type(assignment) is not PortalIcvAssignment
            or not all(isinstance(value, str) and _ID.fullmatch(value) for value in (
            assignment.project_id, assignment.step_id, assignment.workflow_id,
            assignment.assignment_id, assignment.icv_id))
            or not isinstance(assignment.capability, str)
            or _CAPABILITY_ICV.get(assignment.capability) != assignment.icv_id
            or not all(isinstance(value, str) and value.strip() for value in (
                assignment.provider, assignment.model))):
        return None
    if not isinstance(response, Mapping):
        return None
    expected = {
        "projectId": assignment.project_id,
        "stepId": assignment.step_id,
        "workflowId": assignment.workflow_id,
        "assignmentId": assignment.assignment_id,
        "icvId": assignment.icv_id,
    }
    if any(response.get(key) != value for key, value in expected.items()):
        return None
    summary, payload = response.get("summary"), response.get("payload")
    if (not isinstance(summary, str) or not summary.strip() or len(summary) > 4000
            or not isinstance(payload, Mapping)
            or payload.get("requiresReview") is not True
            or payload.get("completedBy") != assignment.icv_id
            or payload.get("provider") != assignment.provider
            or payload.get("model") != assignment.model):
        return None
    # The private handler emits text or a structured discovery draft. Do not
    # promote or copy either into execution evidence.
    if "text" in payload:
        draft = payload["text"]
        if ("discovery" in payload or not isinstance(draft, str)
                or not draft.strip() or len(draft) > 24000):
            return None
    elif not isinstance(payload.get("discovery"), Mapping) or not payload["discovery"]:
        return None
    return PortalIcvDraftReference(assignment, summary.strip())
