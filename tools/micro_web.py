"""Build only the two pinned local engineering samples. No dispatch or release."""
import argparse
import json
from pathlib import Path
import tempfile

from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.web_package import inventory
from tools.web_production import package

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "products/micro"
PINS = json.loads((SOURCE / "inventory.json").read_text())
CATALOG = json.loads((ROOT / "config/micro-catalog.json").read_text())


def build(name, output):
    if name not in ("focus", "pattern"):
        raise ValueError("unreviewed product")
    item, = [row for row in CATALOG["items"] if row.get("source") == name]
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for filename in ("index.html", "main.js", "style.css"):
            source = SOURCE if filename == "style.css" else SOURCE / name
            (stage / filename).write_bytes((source / filename).read_bytes())
        snapshot, files = inspect_with_contents(stage)
    if snapshot["findings"] or inventory(files) != PINS[name]:
        raise ValueError("source review required: " + str(snapshot["findings"]))
    output.mkdir()
    logs = []
    verified = package(output, files, lambda action, **data: logs.append(dict(action=action, **data)))
    for path, content in verified.items():
        (output / path).write_bytes(content)
    manifest = dict(schemaVersion="1.0", projectId=item["sku"], productVersion="0.1.0",
                    sourceRevision="sha256:" + _digest(snapshot["files"]), factoryTier=1,
                    gamesTier=None, engineRecipe="micro-web-local/v1", governorDecisionId=None,
                    targets={"web": "LOCAL_ONLY"}, publicationStatus="NOT_SUBMITTED",
                    artifacts=[{"path": "site.zip", "sha256": digest(output / "site.zip")}],
                    qualification="NOT_VERIFIED", qaEvidence=[], source=snapshot["files"],
                    commerceEvidence=dict(sandboxPurchase=None, livePurchase=None,
                                          fulfillment=None, refundTest=None), log=logs)
    (output / "release.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for product in ("pattern", "focus"):
        print(build(product, args.output / product)["artifacts"])
