"""Local Proof World derivative; Web approval alone never enables this destination."""
from pathlib import Path

from factory.runtime import first_party_eligibility as web, production_catalog as catalog
from factory.runtime.acceptance import _encode, _hash
from factory.runtime.execution_plan import _tasks
from factory.runtime.product_intake import _digest
from factory.runtime.web_package import icon, inventory, pack, worker

PROFILE = "max-native-esmodule-pwa/v1"
CONTRACT = "first-party-pwa-manufacturing/v1"
TARGET = "web+pwa"
INDEX = "9c9bd800fcca562a996c465cefa1cc651cdad14cbe768b9b7cb5aa95f4a805a4"


def decision():
    return {"contract": CONTRACT, "product": "proof-world", "version": "1.0.0",
            "authority": "MAX-NATIVE-FIRST-PARTY-PWA-MANUFACTURING-001",
            "rights": "local synthetic test only", "distribution_authorized": False,
            "legal_title": "NOT_VERIFIED", "target": TARGET, "recipe": PROFILE,
            "source_sha256": web.SOURCE, "web_index_sha256": INDEX,
            "web_artifact_sha256": web.PACKAGE, "web_decision_sha256": _digest(web.decision()),
            "requires": ["Web Gate A", "fresh synthetic authorization", "manifest", "install offer",
                         "offline interaction", "reload", "cache recovery", "update", "local Gate A"]}


def manufacture(base):
    if _hash(pack(base)) != web.PACKAGE:
        raise ValueError("unrecognized Web dependency")
    files = dict(base)
    del files["manufacturing.json"]
    manifest = {"name": "Proof World", "short_name": "Proof World", "scope": "./",
                "start_url": "./index.html", "display": "standalone", "theme_color": "#102e2a",
                "background_color": "#102e2a", "icons": []}
    for size in (192, 512):
        name = f"icon{size}.png"
        files[name] = icon(size)  # Existing generic Factory test tiles, no brand claim.
        manifest["icons"].append({"src": name, "type": "image/png", "sizes": f"{size}x{size}"})
    files["manifest.webmanifest"] = _encode(manifest)
    files["index.html"] = files["index.html"].replace(
        b"connect-src 'none'", b"connect-src 'self'; worker-src 'self'").replace(
        b"<title>", b'<link rel="manifest" href="manifest.webmanifest">\n'
        b'<meta name="theme-color" content="#102e2a">\n<script src="runtime.js"></script>\n<title>')
    files["runtime.js"] = (
        b"addEventListener('beforeinstallprompt',()=>window.installOffered=true);\n"
        b"navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'})"
        b".catch(error=>console.error('Offline setup failed',error));\n")
    files["launch.txt"] = (b"Use a dedicated secure origin with JS and manifest MIME types. "
                           b"Open index.html online first. Wait for service worker control before offline use. "
                           b"Keep local storage and cache data. No distribution authorization.\n")
    files["manufacturing.json"] = _encode({**decision(), "sha256": inventory(files)})
    files["sw.js"] = worker(files)
    return files


def bind(parent, eligibility):
    if (_encode(eligibility) != _encode(decision()) or parent["contract"] != web.EXPORT
            or parent["eligibility"] != web.decision()):
        raise ValueError("invalid PWA eligibility")
    prior = parent["execution"]["plan"]
    registry = catalog.catalog(chromium=True)
    catalog.verify_catalog(registry, catalog.CHROMIUM_PIN)
    recipe = dict(prior["destinations"]["web"]["recipe"], id=PROFILE, targets=[TARGET],
                  configuration="verified Web closure + scoped offline shell",
                  dependencies=[web.PACKAGE], artifacts={TARGET: "site.zip"},
                  implementation_sha256=_hash(Path(__file__).read_bytes()))
    adapter = dict(registry["adapters"][TARGET], recipes={recipe["engine"]: PROFILE},
                   version="1.2.0", validation_available=True)
    resolved = catalog.resolve(registry, prior["engine"], TARGET, prior["host"], chromium=True)
    if not resolved["recipe"] or resolved["toolchain"] != "READY":
        raise ValueError("PWA prerequisites missing")
    branch = dict(resolved, recipe=recipe, candidate=recipe, adapter=adapter, blockers=[],
                  state=catalog.AdapterState.READY_FOR_BUILD)
    plan = dict(prior, profile=PROFILE, export_contract=CONTRACT,
                catalog_sha256=_digest([catalog.CHROMIUM_PIN, branch]),
                eligibility_sha256=_digest(eligibility), parent_index_sha256=INDEX,
                expected_artifact_sha256="d91f4c4333c5f8e5b729656101e707dc2c8cfec33c70c5f3087969f2d3a16385",
                destinations={TARGET: branch})
    # Reuse the accepted Web package checkpoint; never dispatch a second Web job.
    parent_package = next(t["id"] for t in prior["tasks"]
                          if t["target"] == "web" and t["stage"] == "package")
    del plan["tasks"]
    tasks = _tasks(_digest(plan), {"web": {"output": "site.zip"}, TARGET: {"output": "site.zip"}})
    plan["tasks"] = [t for t in tasks if t["target"] != "web"]
    prepare = next(t for t in plan["tasks"] if t["stage"] == "prepare")
    prepare["depends_on"] = [plan["tasks"][0]["id"], parent_package]
    plan["web_checkpoint"] = parent_package
    return {"plan": plan, "sha256": _digest(plan)}
