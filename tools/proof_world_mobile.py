"""Link the exact reviewed MAX-CORE closure into a native-host script, without running it."""
import argparse
from pathlib import Path
import re

from factory.runtime.acceptance import _encode, _hash
from factory.runtime.android_profile import DIRECT, PLAY
from factory.runtime.first_party_web import closure, REFERENCE
from factory.runtime.ios_profile import TARGET as IOS
from factory.runtime.product_intake import _digest
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.web_package import inventory

ROOT = Path(__file__).resolve().parents[1] / "products/proof-world/mobile"
TARGETS = {PLAY: "aab", DIRECT: "apk", IOS: "app"}


def link(files):
    # Only these pinned sources can reach the linker. This is not an arbitrary JS parser.
    graph = closure(files)
    modules = []
    seen = set()

    def visit(name):
        if name in seen:
            return
        for child in graph[name].values():
            visit(child)
        seen.add(name)
        text = files[name].decode()
        if name == "world.js":
            # Replace browser-only storage with the host ABI, retaining model validation.
            text = text[:text.index("async function digest")] + text[text.index("export function cells"):]
        text = re.sub(r'^(?:import|export) \{.*?\} from ".*?";\n', '', text, flags=re.M)
        modules.append(re.sub(r"^export ", "", text, flags=re.M))

    visit("world.js")
    modules.append((ROOT / "host.js").read_text())
    return ('(function () {\n"use strict";\n' + "\n".join(modules) + "\n})();\n").encode()


def prepare(source, output):
    snapshot, files = inspect_with_contents(source)
    engine = link(files)
    output.mkdir(mode=0o700)
    (output / "engine.js").write_bytes(engine)
    plan = dict(contract="proof-world-mobile-source/v1", product="proof-world", version="1.0.0",
                source=_digest(snapshot["files"]), reference=REFERENCE, inventory=inventory(files),
                engine_sha256=_hash(engine), linker_sha256=_hash(Path(__file__).read_bytes()),
                host_sha256=_hash((ROOT / "host.js").read_bytes()), targets=TARGETS,
                application_id="org.maxfactory.proofworld", distribution=False)
    (output / "source.json").write_bytes(_encode(plan))
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(prepare(args.source, args.output)["engine_sha256"])
