"""Reviewed Proof World closure only. Import syntax is not a trust boundary."""
from base64 import b64encode
from pathlib import Path
import posixpath
import re

from factory.runtime import production_catalog as catalog
from factory.runtime.acceptance import _encode, _hash
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.web_package import inventory

PROFILE = "max-native-esmodule-web/v1"
# Independent pin of the reviewed reference manifest, including all source hashes.
REFERENCE = "015498d84a6ab4caf25aaf7fe9ff32147c0fa18141fd6bf6dea75bfc3219f76d"
BASELINE = "bb18d1e20dedaf694dbd9fd07ab0f9395cc91eaa"
REQUEST = {
    "contract": "product-intake/v1", "product_id": "proof-world", "product_name": "Proof World",
    "product_version": "1.0.0", "product_type": "game", "project_id": "max-games",
    "repository": "jurreaumax1354/max-autonomous-software-factory", "source_revision": BASELINE,
    "owner": "MAX", "targets": ["web"], "platforms": ["Web"],
    "rights_reference": "MAX-NATIVE-FIRST-PARTY-WEB-MANUFACTURING-001 local only",
    "scope": [PROFILE], "runtime": ["ES modules", "secure context", "Web Locks", "Web Crypto"],
    "storage": ["origin localStorage"], "network": ["same-origin static resources only"],
}


def closure(files):
    """Resolve only syntax reviewed for this exact release; never evaluate JS."""
    if _hash(files.get("product.json", b"")) != REFERENCE:
        raise ValueError("unreviewed reference manifest")
    meta = strict_json(files["product.json"])
    if inventory(files) != {**meta["inventory"], "product.json": REFERENCE}:
        raise ValueError("reference inventory mismatch")
    edges = {}
    visiting = set()

    def visit(path):
        if path in visiting or path not in meta["inventory"]:
            raise ValueError("cycle or unregistered dependency")
        if path in edges:
            return
        visiting.add(path)
        text = files[path].decode()
        if path == meta["entry"]:
            refs = re.findall(r'(?:href|src)="([^"]+)"', text)
        elif path.endswith(".js"):
            refs = re.findall(r'^(?:import|export) \{[^}\n]+\} from "([^"]+)";', text, re.M)
        else:
            refs = []
        children = {}
        for ref in refs:
            child = posixpath.normpath(posixpath.join(posixpath.dirname(path), ref))
            visit(child)
            children[ref] = child
        edges[path] = children
        visiting.remove(path)

    visit(meta["entry"])
    if edges.keys() != meta["inventory"].keys():
        raise ValueError("unreachable resource")
    return edges


def resolve(product, files, branch):
    if product != REQUEST or not branch["recipe"] or branch["toolchain"] != "READY":
        raise ValueError("unsupported first-party scope or host")
    recipe = dict(branch["recipe"], id=PROFILE, engine="max-native-esmodule", targets=["web"],
                  artifacts={"web": "site.zip"}, reference_sha256=REFERENCE,
                  implementation_sha256=_hash(Path(__file__).read_bytes()), graph=closure(files),
                  configuration="link reviewed imports and add entry integrity",
                  provenance=BASELINE, compatibility="Proof World 1.0.0 local only")
    adapter = dict(branch["adapter"], recipes={recipe["engine"]: PROFILE},
                   version="1.2.0", validation_available=True)
    return dict(branch, recipe=recipe, candidate=recipe, adapter=adapter, blockers=[],
                state=catalog.AdapterState.READY_FOR_BUILD)


def manufacture(files, plan):
    """Link leaves first. Directory-relative references become sibling hash URLs."""
    graph = closure(files)
    descriptor = plan["destinations"]["web"]
    recipe = descriptor["recipe"]
    if (plan["product"] != REQUEST or recipe["id"] != PROFILE or recipe["graph"] != graph
            or recipe["implementation_sha256"] != _hash(Path(__file__).read_bytes())):
        raise ValueError("recipe mismatch")
    output = {}
    paths = {}
    for path, children in graph.items():
        body = files[path].decode()
        for specifier, child in children.items():
            name = paths[child]
            if path == "index.html":
                sri = b64encode(bytes.fromhex(_hash(output[name]))).decode()
                body = body.replace(f'"{specifier}"', f'"{name}" integrity="sha256-{sri}"')
            else:
                body = body.replace(f'from "{specifier}"', f'from "./{posixpath.basename(name)}"')
        data = body.encode()
        name = "index.html" if path == "index.html" else f"assets/{_hash(data)}{Path(path).suffix}"
        paths[path] = name
        output[name] = data

    output["product.json"] = _encode({"id": REQUEST["product_id"], "version": REQUEST["product_version"],
                                      "entry": "index.html", "reference_sha256": REFERENCE})
    output["launch.txt"] = b"Serve this directory on localhost with JavaScript MIME support. Open index.html.\n"
    manifest = {"contract": "first-party-web-package/v1", "target": "web",
                "source_sha256": plan["source_sha256"], "reference_sha256": REFERENCE,
                "production_plan_sha256": plan["production_plan_sha256"],
                "recipe": PROFILE, "recipe_sha256": _digest(recipe),
                "adapter_sha256": _digest(descriptor["adapter"]),
                "resources": paths, "sha256": inventory(output)}
    output["manufacturing.json"] = _encode(manifest)
    return output
