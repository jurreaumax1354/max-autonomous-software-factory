"""Static HTML subset: reconstruct safe markup, never run product scripts."""

from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import re
import struct
from zipfile import ZipFile, ZipInfo
import zlib

from factory.runtime.acceptance import _encode, _hash
from factory.runtime.product_intake import _digest

PROFILE = "local-static-chromium/v1"
WORKER = Path(__file__).with_name("web_worker.js")
BOOT = b"""window.factoryErrors=[];
addEventListener('error',()=>factoryErrors.push('error'),true);
addEventListener('unhandledrejection',()=>factoryErrors.push('rejection'));
for(const b of document.querySelectorAll('button[data-count]')){
  b.onclick=()=>b.textContent=String(++b.dataset.count);
}
window.factoryReady=true;
"""
STYLE = b"body{max-width:60rem;margin:auto;padding:1rem;overflow-wrap:anywhere}img{max-width:100%}"
SECURITY = ("default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; "
            "manifest-src 'self'; worker-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'")


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.stack = []
        self.assets = set()

    def handle_starttag(self, tag, attrs):
        allowed = {"img": {"src", "alt"}, "button": {"data-count", "type"}, "html": {"lang"},
                   "link": {"rel", "href"}, "meta": {"charset", "name", "content"}}
        if tag not in allowed and tag not in "head title body main h1 h2 p section div span ul li strong br".split():
            raise ValueError("unsupported markup or script")
        fields = dict(attrs)
        if (len(attrs) != len(fields) or set(fields) - allowed.get(tag, set())
                or any(v is None for v in fields.values())):
            raise ValueError("unsafe attribute")
        if tag == "img":
            name = fields.get("src", "")
            if "alt" not in fields or not re.fullmatch(r"[\w/-]+\.png", name) or name.startswith("/"):
                raise ValueError("invalid local image or missing alt")
            self.assets.add(name)
        if tag == "button" and fields.get("data-count", "0") != "0":
            raise ValueError("invalid counter")
        if tag == "link" and fields != {"rel": "manifest", "href": "manifest.webmanifest"}:
            raise ValueError("unsupported resource")
        if tag in ("html", "head", "body", "link", "meta"):
            return
        self.parts.append("<" + tag + "".join(f' {k}="{escape(v)}"' for k, v in attrs) + ">")
        if tag not in ("br", "img"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("html", "head", "body"):
            return
        if not self.stack or self.stack.pop() != tag:
            raise ValueError("unbalanced markup")
        self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        self.parts.append(escape(data))


def icon(size):
    def chunk(label, data):
        return struct.pack(">I", len(data)) + label + data + struct.pack(">I", zlib.crc32(label + data))
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    rows = b"".join(b"\0" + b"".join(b"\xff\xcb\x52" if size//4 < x < size*3//4
                     and size//4 < y < size*3//4 else b"\x17\x36\x54" for x in range(size))
                    for y in range(size))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def web_files(source, product):
    page = Markup()
    page.feed(source["index.html"].decode())
    page.close()
    if page.stack or not page.parts:
        raise ValueError("invalid application markup")
    allowed = {"index.html", "manifest.webmanifest", "sw.js", "icon192.png", "icon512.png"}
    if set(source) - allowed - page.assets or not page.assets <= source.keys():
        raise ValueError("unreviewed or missing resources")
    html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{SECURITY}">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(product)}</title><link rel="stylesheet" href="layout.css">'
            '<script defer src="runtime.js"></script></head><body>'
            + "".join(page.parts) + "</body></html>")
    return {"index.html": html.encode(), "layout.css": STYLE, "runtime.js": BOOT,
            **{name: source[name] for name in page.assets}}


def inventory(files):
    return {name: _hash(data) for name, data in sorted(files.items())}


def worker(files):
    hashes = inventory(files)
    return WORKER.read_bytes().replace(b"__FILES__", _encode(hashes)).replace(
        b"__VERSION__", _digest(hashes).encode())


def pwa_files(base, product, source):
    files = dict(base)
    manifest = {"name": product, "short_name": product[:12], "start_url": "./index.html",
                "scope": "./", "display": "standalone", "icons": []}
    for size in (192, 512):
        name = f"icon{size}.png"
        files[name] = icon(size)
        manifest["icons"].append({"src": name, "sizes": f"{size}x{size}", "type": "image/png"})
    files["manifest.webmanifest"] = _encode(manifest)
    files["index.html"] = files["index.html"].replace(
        b"</head>", b'<link rel="manifest" href="manifest.webmanifest"></head>', 1)
    files["runtime.js"] += (
        b"addEventListener('beforeinstallprompt',()=>window.installOffered=true);\n"
        b"navigator.serviceWorker.register('./sw.js');\n"
    )
    files["sw.js"] = worker(files)
    for name in ("manifest.webmanifest", "sw.js", "icon192.png", "icon512.png"):
        if name in source and source[name] != files[name]:
            raise ValueError("unsupported supplied PWA resource: " + name)
    return files


def pack(files):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name in sorted(files):
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, files[name])
    return buffer.getvalue()


def verify_package(path, hashes):
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted(hashes):
            raise ValueError("inventory mismatch")
        files = {name: archive.read(name) for name in hashes}
    if inventory(files) != hashes or path.read_bytes() != pack(files):
        raise ValueError("artifact mismatch")
    return files
