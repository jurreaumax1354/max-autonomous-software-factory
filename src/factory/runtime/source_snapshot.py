"""Bounded local source exports. No extraction, imports, or build commands."""

from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import os
from pathlib import Path
import stat
import struct
from time import monotonic
import unicodedata
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile
import zlib

from factory.runtime.sim_distribution import strict_json

MAX_FILES = 512
MAX_FILE = 2 * 1024**2
MAX_ARCHIVE = 8 * 1024**2
MAX_TOTAL = 16 * 1024**2
SECONDS = 5
LANGUAGES = {
    ".html": "HTML", ".css": "CSS", ".js": "JavaScript", ".mjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript",
    ".kt": "Kotlin", ".java": "Java", ".swift": "Swift", ".m": "Objective-C",
    ".gd": "GDScript", ".cs": "C#", ".cpp": "C++",
    ".py": "Python", ".dart": "Dart",
}
MEDIA = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff",
         ".jpeg": b"\xff\xd8\xff", ".ogg": b"OggS", ".woff2": b"wOF2"}
TEXT = {".gradle", ".kts", ".properties", ".pbxproj", ".plist", ".podspec",
        ".godot", ".uproject", ".tscn", ".xcconfig", ".json", ".txt", ".md", ".yaml", ".yml", ".toml", ".lock", ".csv",
        ".webmanifest", ".svg", ".xml", ".gitignore"}
MANIFESTS = {"package.json", "package-lock.json", "pubspec.yaml", "pubspec.lock",
             "pyproject.toml", "requirements.txt"}


def _read_at(parent, name, limit):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o111:
            raise ValueError("expected non-executable regular file")
        data = stream.read(limit + 1)
        if len(data) > limit or len(data) != info.st_size or os.fstat(fd).st_ctime_ns != info.st_ctime_ns:
            raise ValueError("oversized or changing file")
        return data


def _directory(fd, prefix, remaining, deadline):
    with os.scandir(fd) as entries:
        for entry in entries:
            remaining[0] -= 1
            name = prefix + entry.name
            if remaining[0] < 0 or monotonic() > deadline or name.count("/") >= 16:
                raise ValueError("directory limits exceeded")
            if entry.is_dir(follow_symlinks=False):
                child = os.open(entry.name, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                try:
                    yield from _directory(child, name + "/", remaining, deadline)
                finally:
                    os.close(child)
            elif entry.is_file(follow_symlinks=False):
                yield name, _read_at(fd, entry.name, MAX_FILE)
            else:
                raise ValueError("links and special files forbidden")


def _zip(data, deadline):
    # Bound the central directory before ZipFile allocates per-entry objects.
    # This snapshot profile excludes ZIP64, split disks, comments and prepended data.
    if len(data) < 22 or data[-22:-18] != b"PK\x05\x06":
        raise ValueError("missing ZIP end record")
    disk, start, entries, count, size, offset, comment = struct.unpack("<4H2IH", data[-18:])
    if (disk or start or comment or entries != count or count > MAX_FILES
            or size > MAX_FILES * 1024 or offset + size != len(data) - 22
            or not data.startswith(b"PK\x03\x04")):
        raise ValueError("unsupported archive layout")
    with ZipFile(BytesIO(data)) as archive:
        if len(archive.filelist) != count:
            raise ValueError("archive entry limit")
        for item in archive.filelist:
            mode = item.external_attr >> 16
            if (monotonic() > deadline or item.orig_filename != item.filename
                    or item.flag_bits & 1 or item.file_size > MAX_FILE
                    or item.compress_type not in (ZIP_STORED, ZIP_DEFLATED)):
                raise ValueError("unsupported ZIP entry")
            if item.is_dir():
                if stat.S_IFMT(mode) not in (0, stat.S_IFDIR) or item.file_size:
                    raise ValueError("invalid ZIP directory")
                _path(item.filename[:-1])
                continue
            if stat.S_IFMT(mode) not in (0, stat.S_IFREG) or mode & 0o111:
                raise ValueError("non-regular or executable ZIP member")
            yield item.filename, archive.read(item)


def _path(name):
    parts = name.split("/")
    if (not name.isprintable() or len(name) > 512 or len(parts) > 16
            or "\\" in name or ":" in name or unicodedata.normalize("NFC", name) != name
            or any(p in ("", ".", "..", ".git") or p.endswith((" ", ".")) for p in parts)):
        raise ValueError("unsafe source path")


def _files(root, deadline):
    if ".." in root.parts or root.resolve() != root.absolute():
        raise ValueError("invalid source locator")
    if root.is_dir():
        fd = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            yield from _directory(fd, "", [MAX_FILES], deadline)
        finally:
            os.close(fd)
    elif root.is_file() and root.suffix.lower() == ".zip":
        yield from _zip(_read_at(None, root, MAX_ARCHIVE), deadline)
    else:
        raise ValueError("expected directory or ZIP")


def inspect_source(root: Path):
    return inspect_with_contents(root)[0]


def inspect_with_contents(root: Path):
    """Return inspected bytes for in-memory discovery without re-opening by name."""
    deadline = monotonic() + SECONDS
    files = {}
    seen = set()
    total = 0
    try:
        for name, data in _files(root, deadline):
            _path(name)
            total += len(data)
            if total > MAX_TOTAL or monotonic() > deadline or name.casefold() in seen:
                raise ValueError("source limit or duplicate path")
            seen.add(name.casefold())
            ext = Path(name).suffix.lower()
            if ext in MEDIA:
                if not data.startswith(MEDIA[ext]):
                    raise ValueError("invalid asset header")
            else:
                if (ext not in LANGUAGES and ext not in TEXT
                        and Path(name).name not in ("LICENSE", "README", ".gitignore")):
                    raise ValueError("unsupported file type")
                if b"\0" in data or data.startswith((b"MZ", b"\x7fELF", b"#!", b"PK\x03\x04")):
                    raise ValueError("unexpected executable or archive")
                data.decode("utf-8")
            files[name] = data
    except (OSError, BadZipFile, EOFError, NotImplementedError, zlib.error, struct.error) as exc:
        raise ValueError("unreadable source") from exc
    for name in seen:
        if any(str(parent) in seen for parent in Path(name).parents):
            raise ValueError("file and directory collision")
    try:
        result = _describe(files)
    except RecursionError as exc:
        raise ValueError("manifest nesting limit") from exc
    if monotonic() > deadline:
        raise ValueError("inspection timeout")
    return result, files

def _npm(files, findings):
    package = strict_json(files["package.json"])
    if not isinstance(package, dict):
        raise ValueError("invalid package.json")
    scripts = package.get("scripts", {})
    if not isinstance(scripts, dict):
        raise ValueError("invalid scripts")
    if not isinstance(scripts.get("build"), str) or not scripts["build"].strip():
        findings.append("missing npm build script")
    groups = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
    declared = {k: package.get(k, {}) for k in groups}
    if not all(isinstance(group, dict) and all(isinstance(v, str) and v for v in group.values())
               for group in declared.values()):
        raise ValueError("invalid dependency map")
    if "package-lock.json" in files:
        lock = strict_json(files["package-lock.json"])
        packages = lock.get("packages") if isinstance(lock, dict) else None
        if not isinstance(packages, dict) or not isinstance(packages.get(""), dict):
            raise ValueError("unsupported npm lock")
        if any(packages[""].get(k, {}) != declared[k] for k in groups):
            raise ValueError("lock declarations disagree")
        for name in declared["dependencies"] | declared["devDependencies"]:
            resolved = packages.get("node_modules/" + name)
            if not isinstance(resolved, dict) or not isinstance(resolved.get("version"), str) or not resolved["version"]:
                raise ValueError("unresolved runtime dependency")
    elif any(declared.values()):
        raise ValueError("missing dependency lock")
    return declared


class _WebReferences(HTMLParser):
    """Check direct static inputs only; runtime and bundler resolution belong to U02."""

    def __init__(self, files, findings):
        super().__init__()
        self.files = files
        self.findings = findings

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "link" and fields.get("rel") in ("stylesheet", "manifest", "icon"):
            ref = fields.get("href")
        elif tag in ("img", "script", "audio", "video", "source"):
            ref = fields.get("src")
        else:
            return
        if not ref:
            return
        url = urlsplit(ref)
        if url.scheme or url.netloc:
            if "nonlocal web input requires review" not in self.findings:
                self.findings.append("nonlocal web input requires review")
            return
        path = unquote(url.path).removeprefix("/").removeprefix("./")
        _path(path)
        if path not in self.files:
            raise ValueError("missing static web input")


def _describe(files):
    findings = []
    languages = set()
    inventory = []
    manifests = []
    assets = []
    for name, data in sorted(files.items()):
        path = Path(name)
        ext = path.suffix.lower()
        if ext in LANGUAGES and data.strip():
            languages.add(LANGUAGES[ext])
        if path.name in MANIFESTS:
            if name != path.name or not data.strip():
                raise ValueError("nested or empty dependency manifest")
            manifests.append(name)
        if ext in MEDIA or ext == ".svg" or "assets" in path.parts:
            assets.append(name)
        inventory.append({"path": name, "bytes": len(data), "sha256": sha256(data).hexdigest()})
    if "counter.json" in files:
        if set(files) != {"counter.json"} or not isinstance(strict_json(files["counter.json"]), dict):
            raise ValueError("invalid counter inputs")
        return {"files": inventory, "languages": ["counter JSON"], "assets": [],
                "entry_points": ["counter.json"], "manifests": [], "dependencies": {},
                "framework_hints": ["counter"], "build_system_hint": "counter", "findings": []}
    if not languages - {"CSS"}:
        raise ValueError("no source")
    if "package-lock.json" in files and "package.json" not in files:
        raise ValueError("orphan lock")
    entries = [n for n in ("index.html", "main.py", "__main__.py", "lib/main.dart",
                            "src/main.ts", "src/main.tsx", "src/main.js", "index.js")
               if files.get(n, b"").strip()]
    dependencies = {}
    if "package.json" in files:
        dependencies = _npm(files, findings)
        build = "npm"
    elif "index.html" in entries:
        build = "static-web"
        parser = _WebReferences(files, findings)
        parser.feed(files["index.html"].decode())
        parser.close()
    else:
        build = None
        findings.append("missing supported build configuration")
    if not entries:
        # Additional source-only project roots. Keep pre-existing snapshots identical.
        entries = sorted(n for n, data in files.items() if data.strip() and (
            n in ("project.godot", "ProjectSettings/ProjectVersion.txt",
                  "app/src/main/AndroidManifest.xml") or
            n.endswith((".xcodeproj/project.pbxproj", ".uproject"))))
    if not entries:
        raise ValueError("unrecognized entry point")
    if "pubspec.lock" in files and "pubspec.yaml" not in files:
        raise ValueError("orphan pubspec lock")
    if set(manifests) - {"package.json", "package-lock.json"}:
        findings.append("additional dependency manifests require review")
    names = set().union(*dependencies.values())
    frameworks = sorted(names.intersection({"react", "vue", "vite", "three", "phaser", "svelte"}))
    if "pubspec.yaml" in files and b"sdk: flutter" in files["pubspec.yaml"]:
        frameworks.append("flutter")
    if not frameworks and build != "static-web":
        findings.append("unknown engine or framework")
    return {"files": inventory, "languages": sorted(languages), "assets": assets,
            "entry_points": entries, "manifests": manifests, "dependencies": dependencies,
            "framework_hints": frameworks, "build_system_hint": build, "findings": findings}
