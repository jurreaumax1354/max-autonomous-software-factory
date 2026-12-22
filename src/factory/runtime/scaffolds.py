"""Fixed, first-party Python CLI scaffolds and bounded acceptance vectors."""

from dataclasses import dataclass
from types import MappingProxyType

from factory.runtime.tier_micro import build_program as micro_program
from factory.runtime.tier_standard import build_program as standard_program
from factory.runtime.tier_advanced import build_program as advanced_program
from factory.runtime.tier_connected import build_program as connected_program
from factory.runtime.tier_immersive import build_program as immersive_program


@dataclass(frozen=True)
class Case:
    args: tuple[str, ...]
    stdout: str
    status: int = 0


@dataclass(frozen=True)
class Scaffold:
    archive: str
    source: str
    asset: str
    cases: tuple[Case, ...]
    fault_source: str | None = None


_CONVERTER = """import argparse

parser = argparse.ArgumentParser(description="Synthetic Celsius to Fahrenheit converter")
parser.add_argument("celsius", type=float)
args = parser.parse_args()
print(round(args.celsius * 9 / 5 + 32, 6))
"""

PROGRAMS = MappingProxyType({
    "queue-planner@1": micro_program(Scaffold, Case),
    "progress-quest@1": standard_program(Scaffold, Case),
    "scene-sim@1": advanced_program(Scaffold, Case),
    "session-sync@1": connected_program(Scaffold, Case),
    "immersive-replay@1": immersive_program(Scaffold, Case),
    "unit-converter@1": Scaffold(
        "converter.pyz", _CONVERTER, "Original synthetic converter asset\n",
        (Case(("0",), "32.0"), Case(("100",), "212.0"), Case(("-40",), "-40.0")),
        _CONVERTER.replace("+ 32", "+ 31"),
    ),
    "progress-log@1": Scaffold(
        "progress.pyz",
        """import argparse
from contextlib import closing
import sqlite3

parser = argparse.ArgumentParser(description="Local exercise progress log")
parser.add_argument("action", choices=("advance", "status"))
args = parser.parse_args()
with closing(sqlite3.connect("progress.sqlite3")) as db, db:
    db.execute("CREATE TABLE IF NOT EXISTS progress (id INTEGER PRIMARY KEY CHECK(id=1), level INTEGER)")
    db.execute("INSERT OR IGNORE INTO progress VALUES (1, 0)")
    if args.action == "advance":
        db.execute("UPDATE progress SET level=level+1 WHERE id=1")
    print(db.execute("SELECT level FROM progress WHERE id=1").fetchone()[0])
""",
        "Synthetic progress counter; persistence uses a per-directory local SQLite file.\n",
        (Case(("status",), "0"), Case(("advance",), "1"),
         Case(("advance",), "2"), Case(("status",), "2"), Case(("reset",), "", 2)),
    ),
    "motion-lab@1": Scaffold(
        "motion.pyz",
        """import argparse

parser = argparse.ArgumentParser(description="Headless 3D motion fixture")
parser.add_argument("steps", type=int)
args = parser.parse_args()
if not 0 <= args.steps <= 60:
    parser.error("steps must be in [0, 60]")
x = z = 0
y = 6
vy = 0
for _ in range(args.steps):
    x += 2
    z -= 1
    vy -= 1
    y += vy
    if y < 0:
        y = 0
        vy = 0
print(f"{x},{y},{z};vy={vy}")
""",
        "Synthetic fixed-step headless motion with a ground plane; no renderer.\n",
        (Case(("0",), "0,6,0;vy=0"), Case(("2",), "4,3,-2;vy=-2"),
         Case(("4",), "8,0,-4;vy=0"), Case(("61",), "", 2)),
    ),
    "loopback-relay@1": Scaffold(
        "relay.pyz",
        """import argparse
import socket

parser = argparse.ArgumentParser(description="Bounded local socket relay")
parser.add_argument("message", choices=("ping", "status"))
args = parser.parse_args()
left, right = socket.socketpair()
with left, right:
    left.settimeout(2)
    right.settimeout(2)
    left.sendall((args.message + "\\n").encode("ascii"))
    with right.makefile("rb") as inbound:
        request = inbound.readline(16)
    response = {b"ping\\n": b"pong\\n", b"status\\n": b"ready\\n"}[request]
    right.sendall(response)
    with left.makefile("rb") as inbound:
        print(inbound.readline(16).decode("ascii").strip())
""",
        "Socket-pair request and response; no listener, routing or external network.\n",
        (Case(("ping",), "pong"), Case(("status",), "ready"), Case(("admin",), "", 2)),
    ),
    "pose-replay@1": Scaffold(
        "pose.pyz",
        """import argparse
import json
import zipfile
import sys

parser = argparse.ArgumentParser(description="Headless pose timeline replay")
parser.add_argument("time_ms", type=int)
args = parser.parse_args()
with zipfile.ZipFile(sys.argv[0]) as app:
    poses = json.loads(app.read("about.txt"))
if not poses[0]["ms"] <= args.time_ms <= poses[-1]["ms"]:
    parser.error("time outside recorded trace")
for start, end in zip(poses, poses[1:]):
    if start["ms"] <= args.time_ms <= end["ms"]:
        f = (args.time_ms - start["ms"]) / (end["ms"] - start["ms"])
        xyz = [round(a + (b - a) * f, 6) for a, b in zip(start["xyz"], end["xyz"])]
        print(json.dumps(xyz))
        break
""",
        '[{"ms":0,"xyz":[0,0,0]},{"ms":10,"xyz":[2,4,6]},{"ms":20,"xyz":[4,4,8]}]\n',
        (Case(("5",), "[1.0, 2.0, 3.0]"), Case(("15",), "[3.0, 4.0, 7.0]"),
         Case(("20",), "[4.0, 4.0, 8.0]"), Case(("21",), "", 2)),
    ),
})
