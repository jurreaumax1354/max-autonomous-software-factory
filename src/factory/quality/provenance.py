"""U06 bounded evidence from already inspected U01 bytes and U02 descriptors."""
from pathlib import Path
import re
from xml.etree import ElementTree

from factory.runtime import android_profile, ios_profile
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json


def supply(snapshot, files, product):
    issues, components, declarations = set(), [], {}
    for group in snapshot["dependencies"].values():
        for name, spec in group.items():
            if name in declarations and declarations[name] != spec:
                issues.add("conflicting dependency declarations")
            declarations[name] = spec
    packages = {}
    if "package-lock.json" in files:
        packages = strict_json(files["package-lock.json"])["packages"]
    for name, spec in declarations.items():
        node = packages.get("node_modules/" + name)
        version = node.get("version") if isinstance(node, dict) else None
        if not version:
            issues.add("missing locked dependency")
        elif re.fullmatch(r"\d+\.\d+\.\d+", spec) and version != spec:
            issues.add("version conflict")
        elif spec != version:
            issues.add("range or reference unverified")
    for path, item in sorted(packages.items()):
        if not path:
            continue
        if not isinstance(item, dict) or not item.get("version"):
            issues.add("incomplete lock record")
            continue
        license_id = item.get("license")
        if not license_id:
            issues.add("missing dependency license")
        if not item.get("integrity"):
            issues.add("missing dependency integrity")
        components.append({"path": path, "version": item["version"], "license": license_id,
                           "declared_integrity": item.get("integrity")})
    if declarations or components:
        issues.add("dependency bytes and licenses not independently verified")
    if not product.get("licenses"):
        issues.add("license declaration missing")
    if set(snapshot["manifests"]) - {"package.json", "package-lock.json"}:
        issues.add("additional package manager review required")
    inventory = snapshot["files"]
    return {"contract": "local-sbom/v1", "components": components,
            "declared": snapshot["dependencies"], "licenses": product.get("licenses"),
            "rights_verified": False, "third_party": product.get("third_party"),
            "findings": sorted(issues), "files": inventory,
            "locks": [r for r in inventory if r["path"].endswith((".lock", "-lock.json"))],
            "assets": [r for r in inventory if r["path"] in snapshot["assets"]]}


def compliance(product, target, files):
    findings = []
    result = {"privacy": product.get("privacy"), "data_collection_verified": False,
              "security_capabilities": product.get("capabilities"), "permissions": product.get("permissions"),
              "declarations": product.get("compliance"), "sdk_privacy": None, "owner_review_required": True,
              "legal_review_required": True, "policy_verified": False, "findings": findings}
    if target == ios_profile.TARGET:
        result.update(privacy_manifests=[n for n in files if Path(n).suffix == ".xcprivacy"],
                      required_reason_apis=None, entitlements=None)
        if "ios.json" in files:
            try:
                info = ios_profile.metadata(files, product["product_version"])
                result.update(entitlements=info["entitlements"], apple_privacy=info["privacy"])
            except (TypeError, ValueError, RecursionError):
                findings.append("invalid Apple declarations")
        if not result["privacy_manifests"]:
            findings.append("Apple privacy manifest not evidenced")
    elif target in android_profile.OUTPUTS:
        result["android_permissions"] = None
        if android_profile.MANIFEST in files:
            raw = files[android_profile.MANIFEST]
            try:
                if b"<!" in raw:
                    raise ValueError("unsupported XML")
                root = ElementTree.fromstring(raw)
                permissions = [node.get("{http://schemas.android.com/apk/res/android}name")
                               for node in root if node.tag.startswith("uses-permission")]
                result["android_permissions"] = permissions
                if (root.tag != "manifest" or not all(permissions)
                        or sorted(permissions) != sorted(product.get("permissions", []))):
                    findings.append("permission mismatch")
            except (ValueError, ElementTree.ParseError, LookupError):
                findings.append("invalid Android manifest")
    else:
        result["network"] = product.get("network")
        result["storage"] = product.get("storage")
    return result


def environment(plan, target, sbom):
    descriptor = plan["destinations"][target]
    recipe = descriptor.get("recipe")
    return {"host": plan["host"], "engine": plan["engine"], "destination": target,
            "adapter": descriptor["adapter"], "recipe": recipe, "catalog_sha256": plan["catalog_sha256"],
            "recipe_sha256": _digest(recipe) if recipe else None,
            "adapter_sha256": _digest(descriptor["adapter"]), "configuration_sha256": _digest(plan["product"]),
            "build_configuration": plan["product"].get("build_requirements"),
            "sdk_constraints": plan["engine"]["sdk_constraints"],
            "tool_paths": descriptor.get("tool_paths"), "candidate": descriptor.get("candidate"),
            "tool_gaps": descriptor.get("tool_gaps", []) + descriptor.get("blockers", []),
            "locks": sbom["locks"], "limits": plan["limits"]}


def compare(first, second):
    """Compare recorded observations only. Independent custody is an operator prerequisite."""
    if any(not row["stages"]["local_acceptance"] or not row["artifact_sha256"] for row in (first, second)):
        return "INSUFFICIENT_EVIDENCE"
    for key in ("product", "source_sha256", "target", "environment"):
        if first[key] != second[key]:
            return "DIFFERENT_INPUTS"
    if first["transaction"] == second["transaction"]:
        return "SAME_ATTEMPT"
    return "OBSERVED_EQUAL" if first["artifact_sha256"] == second["artifact_sha256"] else "DIFFERENT_BYTES"
