"""Trusted version 1 headless scene simulator for the Advanced tier."""

import json


_SCENE = {
    "version": 1,
    "bounds": [12, 10, 12],
    "assets": {
        "probe": {"primitive": "box", "color": "#ffaa44"},
        "deck": {"primitive": "box", "color": "#334455"},
    },
    "entities": [
        {"id": "station", "asset": "deck", "position": [0, 1, 0], "size": [6, 1, 6]},
        {"id": "survey", "asset": "probe", "position": [2, 6, 2], "size": [1, 1, 1],
         "velocity": [1, 0, 0]},
        {"id": "relay", "asset": "probe", "position": [10, 5, 10], "size": [1, 1, 1],
         "velocity": [1, 0, 0]},
    ],
}

_SOURCE = r"""import argparse
from dataclasses import dataclass, replace
import json
from pathlib import Path
import re
import sys
from time import perf_counter_ns
from typing import Protocol
from zipfile import ZipFile

Vec3 = tuple[int, int, int]


@dataclass(frozen=True)
class Entity:
    id: str
    asset: str
    position: Vec3
    size: Vec3
    velocity: Vec3 | None
    animation: str = "idle"


@dataclass(frozen=True)
class Scene:
    bounds: Vec3
    assets: tuple[tuple[str, str, str], ...]
    entities: tuple[Entity, ...]


@dataclass(frozen=True)
class Frame:
    tick: int
    entities: tuple[Entity, ...]
    collisions: int


class RenderAdapter(Protocol):
    # Host adapters consume an immutable deterministic frame and scene assets.
    # This interface grants no access to devices or external resources.
    def present(self, scene: Scene, frame: Frame) -> None: ...


class HeadlessFrameAdapter:
    def __init__(self):
        self.snapshot = None

    def present(self, scene: Scene, frame: Frame) -> None:
        self.snapshot = {
            "tick": frame.tick,
            "collisions": frame.collisions,
            "rendering": "headless",
            "entities": [
                {"id": body.id, "asset": body.asset, "position": body.position,
                 "animation": body.animation}
                for body in frame.entities
            ],
        }


def vector(raw, low, high) -> Vec3:
    if (type(raw) is not list or len(raw) != 3
            or any(type(n) is not int or not low <= n <= high for n in raw)):
        raise ValueError("invalid 3D vector")
    return tuple(raw)


def overlaps(a, a_size, b, b_size):
    # Half-open AABBs: touching faces do not overlap.
    return all(lo < hi_b + size_b and hi_b < lo + size_a
               for lo, size_a, hi_b, size_b in zip(a, a_size, b, b_size))


def load_scene(raw):
    if (not isinstance(raw, dict) or set(raw) != {"version", "bounds", "assets", "entities"}
            or type(raw["version"]) is not int or raw["version"] != 1):
        raise ValueError("unsupported scene schema")
    bounds = vector(raw["bounds"], 1, 64)
    assets = raw["assets"]
    if not isinstance(assets, dict) or not 1 <= len(assets) <= 16:
        raise ValueError("invalid asset catalog")
    for name, asset in assets.items():
        if (not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", name)
                or not isinstance(asset, dict) or set(asset) != {"primitive", "color"}
                or asset["primitive"] != "box" or not isinstance(asset["color"], str)
                or not re.fullmatch(r"#[0-9a-fA-F]{6}", asset["color"])):
            raise ValueError("invalid asset definition")
    bodies = raw["entities"]
    if not isinstance(bodies, list) or not 1 <= len(bodies) <= 32:
        raise ValueError("invalid entity list")
    entities = {}
    for body in bodies:
        required = {"id", "asset", "position", "size"}
        if (not isinstance(body, dict) or not required <= body.keys()
                or body.keys() - (required | {"velocity"})):
            raise ValueError("invalid entity schema")
        name, asset = body["id"], body["asset"]
        if (not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", name)
                or name in entities or not isinstance(asset, str) or asset not in assets):
            raise ValueError("duplicate entity or unknown asset")
        position, size = vector(body["position"], 0, 63), vector(body["size"], 1, 64)
        if any(n + s > bound for n, s, bound in zip(position, size, bounds)):
            raise ValueError("entity outside scene bounds")
        if any(overlaps(position, size, other.position, other.size) for other in entities.values()):
            raise ValueError("initial entity overlap")
        velocity = vector(body["velocity"], -4, 4) if "velocity" in body else None
        entities[name] = Entity(name, asset, position, size, velocity)
    return Scene(bounds, tuple((name, data["primitive"], data["color"])
                               for name, data in sorted(assets.items())),
                 tuple(entities[name] for name in sorted(entities)))


def simulate(scene: Scene, ticks: int, renderer: RenderAdapter | None = None) -> Frame:
    if type(ticks) is not int or not 0 <= ticks <= 120:
        raise ValueError("ticks must be in [0, 120]")
    bodies = list(scene.entities)
    collisions = 0
    frame = Frame(0, tuple(bodies), collisions)
    if renderer is not None:
        renderer.present(scene, frame)
    for tick in range(1, ticks + 1):
        for index, body in enumerate(bodies):
            if body.velocity is None:
                continue
            pos, vel = list(body.position), list(body.velocity)
            vel[1] = max(-4, vel[1] - 1)
            grounded = False
            for axis in range(3):
                direction = 1 if vel[axis] > 0 else -1
                for _ in range(abs(vel[axis])):
                    candidate = pos.copy()
                    candidate[axis] += direction
                    if (candidate[axis] < 0 or candidate[axis] + body.size[axis] > scene.bounds[axis]
                            or any(i != index and overlaps(candidate, body.size, other.position, other.size)
                                   for i, other in enumerate(bodies))):
                        grounded = grounded or (axis == 1 and direction == -1)
                        vel[axis] = 0
                        collisions += 1
                        break
                    pos = candidate
            animation = ("stride" if vel[0] or vel[2] else "landed") if grounded else "airborne"
            bodies[index] = replace(body, position=tuple(pos), velocity=tuple(vel), animation=animation)
        frame = Frame(tick, tuple(bodies), collisions)
        if renderer is not None:
            renderer.present(scene, frame)
    return frame


def main():
    parser = argparse.ArgumentParser(description="Orbital Survey: deterministic headless scene simulation")
    parser.add_argument("action", choices=("validate", "simulate", "profile"))
    parser.add_argument("ticks", type=int, nargs="?")
    args = parser.parse_args()
    if (args.action == "validate") != (args.ticks is None):
        parser.error("simulate and profile require a tick count; validate does not")
    try:
        entry = Path(sys.argv[0])
        if entry.suffix == ".pyz":
            with ZipFile(entry) as package:
                asset = package.read("about.txt")
        else:
            asset = entry.with_name("about.txt").read_bytes()
        scene = load_scene(json.loads(asset))
        if args.action == "validate":
            print(f"scene=1;entities={len(scene.entities)};assets={len(scene.assets)};renderer=headless")
            return
        renderer = HeadlessFrameAdapter()
        start = perf_counter_ns()
        simulate(scene, args.ticks, renderer)
        result = renderer.snapshot
        if args.action == "profile":
            result["elapsed_ns"] = perf_counter_ns() - start
        print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    except (OSError, KeyError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
"""


def build_program(Scaffold, Case):
    return Scaffold(
        "scene.pyz",
        _SOURCE,
        json.dumps(_SCENE, sort_keys=True) + "\n",
        (
            Case(("validate",), "scene=1;entities=3;assets=2;renderer=headless"),
            Case(("simulate", "3"), '{"collisions":3,"entities":[{"animation":"landed","asset":"probe",'
                 '"id":"relay","position":[11,0,10]},{"animation":"idle","asset":"deck","id":"station",'
                 '"position":[0,1,0]},{"animation":"stride","asset":"probe","id":"survey",'
                 '"position":[5,2,2]}],"rendering":"headless","tick":3}'),
            Case(("simulate", "121"), "", 2),
        ),
    )
