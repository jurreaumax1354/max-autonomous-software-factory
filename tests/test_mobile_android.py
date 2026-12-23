"""Source and member checks only; no fixture is a mobile package."""
import unittest
from xml.etree.ElementTree import fromstring

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location("proof_world_android",
                               Path(__file__).parents[1] / "products/proof-world/mobile/android/build.py")
build = module_from_spec(spec)
spec.loader.exec_module(build)


class ProofWorldAndroid(unittest.TestCase):
    def test_inputs_and_identity(self):
        engine = b"synthetic bytes"
        files = build.inputs(engine, build.sha(engine))
        root = fromstring(files[build.MANIFEST])
        self.assertEqual(root.get("package"), "org.maxfactory.proofworld")
        self.assertFalse(root.findall("uses-permission"))
        self.assertEqual(files["assets/engine.js"], engine)
        with self.assertRaises(ValueError):
            build.inputs(engine + b"changed", build.sha(engine))

    def test_asset_is_destination_specific(self):
        pin = build.sha(b"expected")
        for target, name, other in [("google-play", "base/assets/engine.js", "assets/engine.js"),
                                    ("android-direct", "assets/engine.js", "base/assets/engine.js")]:
            build.verify_engine(target, {name: pin}, pin)
            for inventory in ({}, {other: pin}, {name: "corrupt"}, {name: pin, other: pin}):
                with self.assertRaises(ValueError):
                    build.verify_engine(target, inventory, pin)
