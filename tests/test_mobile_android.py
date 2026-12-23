"""Source and member checks only; no fixture is a mobile package."""
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo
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

    def test_normalize_resource_inputs_before_alignment(self):
        with tempfile.TemporaryDirectory() as folder:
            outputs = []
            for year in (2000, 2010):
                path = Path(folder) / "intermediate.zip"
                with ZipFile(path, "w") as z:
                    for name in sorted(["resources.arsc", "assets/engine.js"], reverse=year == 2010):
                        z.writestr(ZipInfo(name, (year, 1, 1, 0, 0, 0)), b"fixture", ZIP_DEFLATED)
                build.normalize_intermediate(path)
                with ZipFile(path) as z:
                    self.assertEqual(z.getinfo("resources.arsc").compress_type, ZIP_STORED)
                    self.assertEqual(z.read("assets/engine.js"), b"fixture")
                outputs.append(path.read_bytes())
            self.assertEqual(*outputs)

    def test_unverified_jdk_stops_before_compilation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            engine = root / "engine.js"
            engine.write_bytes(b"synthetic")
            result = dict(prerequisites="BLOCKED", missing=[], incompatible_or_unverified=["wrong JDK"])
            for name in build.OUTPUTS:
                with patch.object(build, "android_inventory", return_value={"targets": {name: result}}):
                    with self.assertRaisesRegex(SystemExit, "wrong JDK"):
                        build.build(name, engine, build.sha(engine.read_bytes()), root / "job")
                self.assertFalse((root / "job").exists())
