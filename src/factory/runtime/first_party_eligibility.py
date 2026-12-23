"""Closed local eligibility register. A declaration is neither title nor a grant."""
from factory.runtime import first_party_web as web
from factory.runtime.acceptance import _encode
from factory.runtime.product_intake import _digest

CONTRACT = "first-party-max-product-eligibility/v1"
EXPORT = "first-party-consolidated-export/v1"
SOURCE = "612eb8627ff6f778a10777f40ca35dccf279c8a0a263fe0bc2fd97f45bfb4ad7"
PLAN = "ab52f6adb399721e2be295ec463b599bb1e7a67b80fdbed8ba47f11e2720e355"
PACKAGE = "a0202f1b8eeb194b7a2b92c7f8f66af44f7bbcd0a4c1c5259f2fb3f953cc2100"
QUALIFICATION = "1a2d8c6c2d6af32d1892c2926989a09cde0ec6ba498b3d37c1d81b497678d0ae"


def decision():
    """Reviewed local release only. Never derive permission from submitted metadata."""
    return {
        "contract": CONTRACT, "pathway": "first-party-max",
        "product_id": "proof-world", "version": "1.0.0", "project": "max-games",
        "declared_owner": "MAX", "legal_title": "NOT_VERIFIED",
        "authority_reference": "MAX-NATIVE-FIRST-PARTY-CONSOLIDATED-EXPORT-001",
        "rights_reference": web.REQUEST["rights_reference"],
        "source_contract": "proof-world-reference/v1", "repository": web.REQUEST["repository"],
        "revision": web.BASELINE, "product_manifest_sha256": web.REFERENCE,
        "source_sha256": SOURCE, "u02_sha256": PLAN,
        "prior_commit": "842060b69ba638c6c58b627d345165a8ce4d50a9",
        "prior_qualification_sha256": QUALIFICATION, "expected_artifact_sha256": PACKAGE,
        "destinations": {"web": web.PROFILE},
        "requirements": ["synthetic-local authorization", "Chromium", "local Gate A", "U06 reconciliation"],
        "status": "ELIGIBLE_LOCAL_TEST_ONLY", "operational": "BLOCKED",
        "distribution_authorized": False,
    }


def bind(record, execution):
    """Bind a reviewed U02 plan and decision into a separate local execution context."""
    plan = execution["plan"]
    if (_encode(record) != _encode(decision()) or _digest(plan) != PLAN
            or execution["sha256"] != PLAN or plan["product"] != web.REQUEST
            or plan["source_sha256"] != SOURCE or plan["profile"] != web.PROFILE
            or set(plan["destinations"]) != {"web"}
            or plan["destinations"]["web"]["recipe"]["id"] != web.PROFILE):
        raise ValueError("unapproved first-party decision or execution")
    scoped = dict(plan, export_contract=EXPORT, u02_sha256=PLAN, eligibility_sha256=_digest(record))
    return {"plan": scoped, "sha256": _digest(scoped), "u02_audit": execution["audit"]}
