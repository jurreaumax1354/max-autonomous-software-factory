"""Fixed synthetic executor; inspect only the byte stream provided by Factory."""

from hashlib import sha256
import json
import sys


if __name__ == "__main__":
    request = json.loads(sys.stdin.buffer.readline(4096))
    if (request["icv_id"] != "synthetic-icv-inspector" or request["capability"] != "archive-inventory"
            or request["provider"] != "synthetic" or request["model"] != "inventory-v1"):
        raise SystemExit(1)
    data = sys.stdin.buffer.read(1024 * 1024 + 1)
    if not 0 < len(data) <= 1024 * 1024:
        raise SystemExit(1)
    print(json.dumps({**request, "sha256": sha256(data).hexdigest(), "size": len(data)}))
