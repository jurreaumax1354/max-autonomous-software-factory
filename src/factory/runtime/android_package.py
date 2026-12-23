"""Local Android SDK adapters. All tool invocations use fixed argument lists."""
import os
from pathlib import Path
import re
import secrets
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns
from xml.etree import ElementTree
from zipfile import ZipFile, ZIP_STORED

from factory.runtime.acceptance import _hash
from factory.runtime.android_profile import DIRECT, JAVA, MANIFEST, OUTPUTS, PLAY, Signing
from factory.runtime.local import digest


def inspect_archive(path, target):
    """Structural rejection only. Require OEM tool inspection and signature verification too."""
    if path.name != OUTPUTS[target] or path.stat().st_size > 64 * 1024**2:
        raise ValueError("wrong artifact or size")
    names = {}
    with ZipFile(path) as archive:
        items = archive.infolist()
        if len(items) > 2048 or sum(i.file_size for i in items) > 128 * 1024**2:
            raise ValueError("archive limit")
        for item in items:
            name = item.filename
            if (name in names or name.startswith("/") or "\\" in name or ".." in name.split("/")
                    or item.flag_bits & 1 or item.orig_filename != name):
                raise ValueError("unsafe package entry")
            names[name] = _hash(archive.read(item))
        apk = {"AndroidManifest.xml", "classes.dex", "resources.arsc"}
        aab = {"BundleConfig.pb", "base/manifest/AndroidManifest.xml", "base/dex/classes.dex",
               "base/resources.pb"}
        required, excluded = (apk, aab) if target == DIRECT else (aab, apk)
        if not required <= names.keys() or excluded & names.keys():
            raise ValueError("missing or mixed package layout")
        if any(not archive.getinfo(k).file_size for k in required):
            raise ValueError("empty package member")
        dex = "classes.dex" if target == DIRECT else "base/dex/classes.dex"
        if not archive.read(dex).startswith(b"dex\n"):
            raise ValueError("invalid DEX")
    return names


def validate_metadata(target, data, identity):
    if target == PLAY:
        root = ElementTree.fromstring(data)
        prefix = "{http://schemas.android.com/apk/res/android}"
        actual = (root.get("package"), root.get(prefix+"versionCode"), root.get(prefix+"versionName"))
    else:
        match = re.search(rb"(?m)^package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", data)
        actual = tuple(v.decode() for v in match.groups()) if match else ()
    if actual != (identity["application_id"], str(identity["version_code"]), identity["version_name"]):
        raise ValueError("compiled package identity mismatch")


class AndroidSDK:
    def __init__(self, root, paths, record):
        self.root = root.resolve()
        self.paths = paths
        self.record = record
        self.env = {"PATH": str(Path(paths["java"]).parent) + ":/usr/bin:/bin",
                    "HOME": str(self.root), "TMPDIR": str(self.root), "LANG": "C",
                    "ANDROID_USER_HOME": str(self.root / "android-home")}

    def call(self, tool, *args, password=None):
        start = monotonic_ns()
        env = self.env if password is None else {**self.env, "TEST_PASS": password}
        result = subprocess.run([self.paths[tool], *args], cwd=self.root, env=env, timeout=90,
                                stdin=subprocess.DEVNULL, capture_output=True)
        self.record("tool", name=tool, status=result.returncode, elapsed_ns=monotonic_ns()-start)
        if result.returncode:
            raise ValueError(f"{tool} failed ({result.returncode})")
        return result.stdout

    def bundle(self, *args):
        return self.call("java", "-jar", self.paths["bundletool.jar"], *args)

    def compile(self, files):
        if not re.match(rb"javac 17[. ]", self.call("javac", "-version")):
            raise ValueError("requires JDK 17")
        for name in (MANIFEST, JAVA, "app/src/main/res/values/strings.xml"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(files[name])
        classes = self.root / "classes"
        classes.mkdir()
        jar = self.paths["android.jar"]
        self.call("javac", "-proc:none", "-encoding", "UTF-8", "--release", "8", "-classpath",
                  jar, "-d", "classes", JAVA)
        with ZipFile(self.root / "compiled.jar", "x") as archive:
            for path in sorted(classes.rglob("*.class")):
                archive.write(path, path.relative_to(classes))
        self.call("d8", "--release", "--min-api", "24", "--lib", jar, "--output", "dex.zip", "compiled.jar")
        self.call("aapt2", "compile", "--dir", "app/src/main/res", "-o", "res.zip")

    def package(self, target):
        args = ["link", "-I", self.paths["android.jar"], "--manifest", MANIFEST, "-o", "linked.zip"]
        if target == PLAY:
            args.append("--proto-format")
        self.call("aapt2", *args, "res.zip")
        with ZipFile(self.root / "dex.zip") as archive:
            dex = archive.read("classes.dex")
        if target == PLAY:
            with ZipFile(self.root / "linked.zip") as linked, ZipFile(self.root / "base.zip", "x") as base:
                for name in linked.namelist():
                    dest = "manifest/AndroidManifest.xml" if name == "AndroidManifest.xml" else name
                    base.writestr(dest, linked.read(name))
                base.writestr("dex/classes.dex", dex)
            self.bundle("build-bundle", "--modules=base.zip", "--output=unsigned.aab")
        elif target == DIRECT:
            with ZipFile(self.root / "linked.zip", "a") as linked:
                linked.writestr("classes.dex", dex, compress_type=ZIP_STORED)
            self.call("zipalign", "-f", "4", "linked.zip", "unsigned.apk")
        else:
            raise ValueError("unsupported target")

    def test_sign(self, target):
        # No configurable key path. Temporary material is never part of the delivery.
        with TemporaryDirectory(dir=self.root) as temp:
            store = str(Path(temp) / "test.p12")
            secret = secrets.token_hex(24)
            options = ["-keystore", store, "-storepass:env", "TEST_PASS"]
            self.call("keytool", "-genkeypair", "-alias", "fixture", "-keyalg", "RSA",
                      "-storetype", "PKCS12", "-dname", "CN=Factory Synthetic Only",
                      "-validity", "2", *options, password=secret)
            cert = self.call("keytool", "-exportcert", "-alias", "fixture", *options, password=secret)
            name = OUTPUTS[target]
            if target == PLAY:
                self.call("jarsigner", *options, "-signedjar", name, "unsigned.aab", "fixture",
                          password=secret)
                self.call("jarsigner", "-verify", "-strict", *options, name, "fixture", password=secret)
            else:
                self.call("apksigner", "sign", "--ks", store, "--ks-pass", "env:TEST_PASS",
                          "--out", name, "unsigned.apk", password=secret)
                proof = self.call("apksigner", "verify", "--print-certs", name)
                if not cert or _hash(cert).encode() not in proof:
                    raise ValueError("test signer mismatch")
            return {"state": Signing.TEST, "certificate_sha256": _hash(cert),
                    "signed_sha256": digest(self.root / name)}

    def verify(self, target, identity, signing):
        name = OUTPUTS[target]
        path = self.root / name
        if signing["state"] != Signing.TEST or digest(path) != signing["signed_sha256"]:
            raise ValueError("signer or signed bytes changed")
        return self._inspect(target, identity)

    def inspect_unsigned(self, target, identity):
        path = self.root / OUTPUTS[target]
        (self.root / ("unsigned" + path.suffix)).rename(path)
        return self._inspect(target, identity)

    def _inspect(self, target, identity):
        name = OUTPUTS[target]
        inventory = inspect_archive(self.root / name, target)
        if target == PLAY:
            self.bundle("validate", "--bundle=" + name)
            metadata = self.bundle("dump", "manifest", "--bundle=" + name, "--module=base")
        else:
            self.call("zipalign", "-c", "4", name)
            metadata = self.call("aapt2", "dump", "badging", name)
        validate_metadata(target, metadata, identity)
        return inventory
