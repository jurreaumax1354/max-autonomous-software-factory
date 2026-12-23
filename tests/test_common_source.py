"""Common-source contract and isolated synthetic execution."""
import json
import unittest

import test_consolidated_export as fixture
from factory.runtime import android_profile as android, ios_profile as ios, product_intake
from factory.runtime.local import digest
from tools import consolidated_export as export, programme

SPEC = {"contract": "counter/v1", "label": "Add point", "application": "org.example.counterscore",
        "build": "7", "apple": "swift"}


class CommonTests(unittest.TestCase):
    setUp = fixture.ConsolidatedTests.setUp
    def prepare(self):
        request = fixture.REQUEST | {"product_version": "1.0.0", "targets": list(product_intake.TARGETS)}
        row = product_intake.register(self.store, self.source, request)
        self.job = export.prepare(self.store, request["product_id"], row["audit_sha256"], self.source)
        self.providers = {t: fixture.SyntheticProvider(self.output, job=j, project=request["project_id"])
                          for t, j in self.job["branches"].items()}

    execute = fixture.ConsolidatedTests.execute
    verify = fixture.ConsolidatedTests.verify

    def counter(self, **changes):
        (self.source / "index.html").unlink(missing_ok=True)
        (self.source / "counter.json").write_text(json.dumps(SPEC | changes))

    def test_common_contract(self):
        self.counter()
        self.prepare()
        plan = self.job["execution"]["plan"]
        profile = plan["common_source"]
        self.assertEqual(profile["contract"], "common-source/v1")
        self.assertEqual(profile["classification"], "CROSS_PLATFORM_SUPPORTED")
        self.assertEqual(profile["source_sha256"], plan["source_sha256"])
        self.assertEqual(len(profile["projects"]), 5)
        for target in android.OUTPUTS:
            self.assertEqual(plan["destinations"][target]["identity"]["application_id"], SPEC["application"])
        self.assertTrue(plan["destinations"][ios.TARGET]["dependencies_verified"])

    def test_static_does_not_become_native(self):
        self.prepare()
        profile = self.job["execution"]["plan"]["common_source"]
        self.assertEqual(profile["classification"], "WEB_SUPPORTED")
        self.assertEqual(profile["compatibility"][ios.TARGET], "SOURCE_TRANSFORMATION_REQUIRED")

    def test_max_native_requires_adapter(self):
        request = fixture.REQUEST | {"engine": ["MAX RENDER"]}
        row = product_intake.register(self.store, self.source, request)
        job = export.prepare(self.store, request["product_id"], row["audit_sha256"], self.source)
        self.assertEqual(job["execution"]["plan"]["common_source"]["classification"], "ADAPTER_REQUIRED")
        self.assertIsNone(job["execution"]["plan"]["destinations"]["web"]["recipe"])

    def test_invalid_contract_and_scope(self):
        from factory.runtime.common_source import specification
        product = fixture.REQUEST | {"product_version": "1.0.0"}
        for change in ({"contract": "counter/v2"}, {"apple": "custom"}, {"signing": "production"},
                       {"label": '";'}, {"application": "com.example.invalid"}, {"build": "0"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                specification({"counter.json": json.dumps(SPEC | change).encode()}, product)
        for field in ("network", "permissions", "authentication", "third_party", "capabilities"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                specification({"counter.json": json.dumps(SPEC).encode()}, product | {field: ["extra"]})
        self.counter()
        (self.source / "package.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.prepare()

    def test_objc_and_rejected_project_tampering(self):
        self.counter(apple="objc")
        self.prepare()
        plan = self.job["execution"]["plan"]
        self.assertEqual(plan["destinations"][ios.TARGET]["recipe"], "main.m")
        plan["common_source"]["projects"]["web"]["inventory"] = {}
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.output.exists())

    def test_native_denial_and_recovery(self):
        self.counter()
        self.prepare()
        for provider in self.providers.values():
            provider.revoked = True
        result = self.execute()
        self.assertEqual(result["verdict"], "REJECTED")
        self.assertFalse(list(self.output.rglob("prepared")))
        self.assertFalse(list(self.output.rglob("manifest.json")))
        with self.assertRaises(FileExistsError):
            self.execute()

    def test_device_failure_and_evidence_substitution(self):
        from factory.quality.programme import device_observation
        scope = dict(target=android.DIRECT, job="fixture", plan_sha256="0"*64, artifact_sha256="1"*64)
        record = scope | {"stages": {"local_acceptance": True, "integrity_verified": True}}
        report = dict(scope=scope, contract="runtime-observation/v1", installed_sha256="1"*64,
                      environment="android-emulator", observations={"installation": True, "launch": False})
        pin = product_intake._digest(report)
        result = device_observation(record, report, pin)
        self.assertEqual(result["observations"]["launch"], "FAILED")
        self.assertEqual(result["human_playability"], "NOT_VERIFIED")
        self.assertFalse(result["authorizes_delivery"])
        with self.assertRaises(ValueError):
            device_observation(record, report | {"environment": "physical-android"}, pin)
        with self.assertRaises(ValueError):
            device_observation(record | {"target": android.PLAY}, report, pin)
        report["observations"]["interaction"] = True
        with self.assertRaises(ValueError):
            device_observation(record, report, product_intake._digest(report))

    @unittest.skipUnless(fixture.BROWSER, "shared Chromium required")
    def test_reconciliation_and_branch_damage(self):
        self.counter()
        self.prepare()
        result = self.execute()
        pin = digest(self.output / "index.json")
        self.assertEqual(self.verify(pin), result)
        self.assertEqual(result["verdict"], "PARTIAL")
        for target, row in result["branches"].items():
            self.assertEqual(row["local_pass"], target in export.WEB)
            self.assertTrue(row["qualification_sha256"])
            folder = self.output / row["job"]
            if target in android.OUTPUTS:
                self.assertTrue((folder / "prepared" / android.JAVA).is_file())
            self.assertFalse(row["delivery_accepted"])
        folder = self.output / self.job["branches"][ios.TARGET]
        (folder / "prepared/Fixture.swift").write_text("unexpected")
        changed = programme.review(self.store, self.source, self.output, pin)["review"]
        self.assertEqual(changed["branches"][ios.TARGET]["status"], "QUARANTINED")
        self.assertEqual(changed["branches"]["web"]["runtime"]["state"], "LOCAL_PASS")
        self.assertEqual(changed["delivery"], "BLOCKED")

    def test_discovery_only_numeric_xcode_with_compatible_sdk(self):
        import plistlib
        for version, sdk_version in [("20.1", "16.0"), ("21.0", "15.0"), ("19.9", "17.0"),
                                     ("22.0-beta", "18.0")]:
            contents = self.root / ("Xcode-" + version + ".app") / "Contents"
            sdk = contents / "Developer/Platforms/iPhoneOS.platform/Developer/SDKs/iPhoneOS.sdk"
            sdk.mkdir(parents=True)
            (sdk / "SDKSettings.plist").write_bytes(plistlib.dumps({"Version": sdk_version}))
            info = dict(CFBundleIdentifier="com.apple.dt.Xcode", CFBundleShortVersionString=version)
            (contents / "Info.plist").write_bytes(plistlib.dumps(info))
            tool = contents / "Developer/usr/bin/xcodebuild"
            tool.parent.mkdir(parents=True)
            tool.touch(mode=0o700)
        candidate = ios.installed_xcode(self.root)
        self.assertEqual(candidate["version"], "20.1")
        self.assertFalse(candidate["stability_verified"])

    def test_no_signers_in_unsigned_candidates(self):
        self.counter()
        self.prepare()
        for target in android.OUTPUTS:
            candidate = self.job["execution"]["plan"]["destinations"][target]["candidate"]
            self.assertEqual(candidate["signing"], "unsigned")
            self.assertFalse(set(candidate["requires"]) & {"keytool", "apksigner", "jarsigner"})
