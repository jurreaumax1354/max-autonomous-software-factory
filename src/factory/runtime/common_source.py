"""Reviewed local counter/v1 projections. No imported code or build commands."""
from functools import lru_cache
import re

from factory.quality.universal import NATIVE, WEB
from factory.runtime import android_profile as android, ios_profile as ios, web_package
from factory.runtime.acceptance import _encode
from factory.runtime.product_intake import TARGETS, _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.source_snapshot import _describe


def specification(files, product):
    if set(files) != {"counter.json"}:
        raise ValueError("unexpected dependencies or missing counter")
    spec = strict_json(files["counter.json"])
    if (not isinstance(spec, dict) or set(spec) != {"contract", "label", "application", "build", "apple"}
            or not all(isinstance(value, str) for value in spec.values())
            or spec["contract"] != "counter/v1" or spec["apple"] not in ("swift", "objc")
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ]{0,31}", spec["label"])
            or not re.fullmatch(r"org\.example\.counter[a-z0-9]{0,32}", spec["application"])
            or not re.fullmatch(r"[1-9][0-9]{0,3}", spec["build"])
            or not re.fullmatch(r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}", product["product_version"])
            or product["rights_reference"] != "fixture-only" or product["product_type"] != "micro-app"
            or product.get("engine", []) not in ([], ["counter"])
            or any(product.get(k) for k in ("permissions", "capabilities", "network", "backend",
                                           "third_party", "authentication", "storage", "build_requirements"))):
        raise ValueError("unsupported counter version, identity, dependencies or scope")
    return spec


def java_project(spec, version):
    app, build, label = spec["application"], spec["build"], spec["label"]
    return {
        android.GRADLE: (f'plugins {{ id "com.android.application" }}\n'
                         f'android {{ compileSdk 35 defaultConfig {{ applicationId "{app}" '
                         f'minSdk 24 targetSdk 35 versionCode {build} versionName "{version}" }} }}').encode(),
        android.MANIFEST: android.manifest(app, version, build),
        android.JAVA: f"""package {app};
public class MainActivity extends android.app.Activity {{
    private long count;
    protected void onCreate(android.os.Bundle state) {{
        super.onCreate(state);
        final android.widget.Button button = new android.widget.Button(this);
        button.setText("{label}");
        button.setOnClickListener(new android.view.View.OnClickListener() {{
            public void onClick(android.view.View view) {{
                button.setText(Long.toString(++count));
            }}
        }});
        setContentView(button);
    }}
}}
""".encode(),
        "app/src/main/res/values/strings.xml":
            f'<resources><string name="app_name">{label}</string></resources>'.encode(),
    }


@lru_cache(maxsize=1)
def _icon():
    return web_package.icon(1024)


def project(files, product, target):
    spec = specification(files, product)
    label = spec["label"]
    version = product["product_version"]
    if target in WEB:
        return {"index.html": f'<main><button type="button" data-count="0">{label}</button></main>'.encode()}
    if target in android.OUTPUTS:
        return java_project(spec, version)
    if target != ios.TARGET:
        raise ValueError("no export pathway")
    name = "Fixture.swift" if spec["apple"] == "swift" else "main.m"
    config = dict(bundle=spec["application"], build=spec["build"], version=version, family="iphone",
                  minimum_os="16.0", launch="UILaunchScreen", export=ios.EXPORT, signing="unsigned",
                  privacy="owner-review-required", entitlements=[], capabilities=[])
    return {ios.PROJECT: ios.project(name), name: ios.counter_source(name, label),
            "icon.png": _icon(), "ios.json": _encode(config)}


def projected_inputs(files, product, target):
    if "counter.json" not in files:
        return files
    return project(files, product, target)


def describe(body, files):
    selected = body["engine"]["selected"] or {}
    family = selected.get("family")
    product = body["product"]
    declared = product.get("engine", [])
    common = family == "counter"
    if common:
        kind = "CROSS_PLATFORM_SUPPORTED"
    elif any(name in NATIVE for name in declared):
        kind = "ADAPTER_REQUIRED"
    elif not family:
        kind = "UNKNOWN"
    elif set(body["engine"]["blockers"]) - {"native modules require SDK review"}:
        kind = "UNSUPPORTED"
    elif family == "static-web":
        try:
            web_package.web_files(files, product["product_name"])
            kind = "WEB_SUPPORTED"
        except ValueError:
            kind = "UNSUPPORTED"
    elif family in ("ios", "android"):
        kind = "NATIVE_SUPPORTED"
    else:
        kind = "ADAPTER_REQUIRED"
    projects, compatibility = {}, {}
    for target, branch in body["destinations"].items():
        output, signing, tools, checks = TARGETS[target]
        candidate = projected_inputs(files, product, target)
        supported = (bool(branch["recipe"]) if target in WEB else
                     branch.get("source_dependencies_checked", branch.get("dependencies_verified", False)))
        supported = supported and kind not in ("UNKNOWN", "UNSUPPORTED", "ADAPTER_REQUIRED")
        state = kind
        if kind in ("WEB_SUPPORTED", "NATIVE_SUPPORTED", "CROSS_PLATFORM_SUPPORTED") and not supported:
            state = "SOURCE_TRANSFORMATION_REQUIRED"
        compatibility[target] = state
        projects[target] = {
            "contract": "platform-project/v1", "target": target,
            "transform": "counter/v1" if common else "identity",
            "inventory": web_package.inventory(candidate), "output": output, "requires": tools,
            "signing": signing, "qualification": checks, "prepared": bool(supported),
            "runtime": "browser" if target in WEB else "UIKit" if target == ios.TARGET else "Android",
            "platform_assets": _describe(candidate)["assets"] if common else [],
        }
    return {"contract": "common-source/v1", "synthetic": True, "classification": kind,
            "compatibility": compatibility, "projects": projects, "source_sha256": body["source_sha256"],
            "product": product["product_id"], "repository": product["repository"],
            "version": product["product_version"], "engine": selected, "languages": body["engine"]["languages"],
            "shared_assets": _describe(files)["assets"], "plan_sha256": body["production_plan_sha256"]}


def prepare(plan, target, files, root, record):
    """After authorization only. Persist deterministic inputs separately from outputs."""
    if "counter.json" not in files:
        return files
    inputs = project(files, plan["product"], target)
    descriptor = plan["common_source"]["projects"][target]
    if web_package.inventory(inputs) != descriptor["inventory"] or descriptor["target"] != target:
        raise ValueError("changed project")
    folder = root / "prepared"
    folder.mkdir(mode=0o700)
    for name, data in inputs.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    record("projection", descriptor_sha256=_digest(descriptor))
    return inputs
