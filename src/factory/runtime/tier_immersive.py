"""Trusted offline immersive replay scaffold; no device or enterprise connector."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .scaffolds import Case, Scaffold


SCENE = """{
  "schema": 1,
  "scene": "training-loop",
  "max_gap_ms": 100,
  "max_speed_mm_per_ms": 20,
  "frames": [
    {"ms": 0, "xyz_mm": [0, 0, 0], "heading_deg": 350},
    {"ms": 100, "xyz_mm": [1000, 0, 0], "heading_deg": 10},
    {"ms": 200, "xyz_mm": [1000, 0, 1000], "heading_deg": 30}
  ]
}
"""

SOURCE = r"""import argparse
from bisect import bisect_left
from dataclasses import dataclass
import json
import math
import sys
from time import perf_counter_ns
from typing import Protocol
from zipfile import ZipFile


@dataclass(frozen=True)
class Pose:
    ms: int
    xyz_mm: tuple[float, float, float]
    heading_deg: float


class PoseSource(Protocol):
    # Device adapters must yield poses in the scene coordinate frame and clock.
    def frames(self) -> tuple[Pose, ...]: ...


class AuditSink(Protocol):
    # A future enterprise adapter may receive these redacted local events.
    def record(self, event: dict) -> None: ...


@dataclass(frozen=True)
class Scene:
    name: str
    poses: tuple[Pose, ...]
    timestamps: tuple[int, ...]

    def at(self, instant: int) -> Pose:
        if not self.timestamps[0] <= instant <= self.timestamps[-1]:
            raise ValueError("time outside recorded scene")
        right = bisect_left(self.timestamps, instant)
        end = self.poses[right]
        if end.ms == instant:
            return end
        start = self.poses[right - 1]
        fraction = (instant - start.ms) / (end.ms - start.ms)
        coordinates = tuple(round(a + (b - a) * fraction, 6)
                            for a, b in zip(start.xyz_mm, end.xyz_mm))
        delta = (end.heading_deg - start.heading_deg + 180) % 360 - 180
        heading = round((start.heading_deg + fraction * delta) % 360, 6) % 360
        return Pose(instant, coordinates, heading)


class ArchivedPoseSource:
    def __init__(self, raw_frames: object):
        self.raw_frames = raw_frames

    def frames(self) -> tuple[Pose, ...]:
        frames = self.raw_frames
        if not isinstance(frames, list) or not 2 <= len(frames) <= 10_000:
            raise ValueError("scene requires 2–10000 frames")
        poses = []
        for frame in frames:
            if not isinstance(frame, dict) or set(frame) != {"ms", "xyz_mm", "heading_deg"}:
                raise ValueError("invalid pose fields")
            instant, xyz, heading = frame["ms"], frame["xyz_mm"], frame["heading_deg"]
            if not isinstance(xyz, list):
                raise ValueError("invalid position")
            poses.append(Pose(instant, tuple(xyz), heading))
        return tuple(poses)


def load_scene(document: object) -> Scene:
    if (not isinstance(document, dict)
            or set(document) != {"schema", "scene", "max_gap_ms", "max_speed_mm_per_ms", "frames"}
            or type(document["schema"]) is not int or document["schema"] != 1):
        raise ValueError("unsupported scene schema")
    name, gap, speed = document["scene"], document["max_gap_ms"], document["max_speed_mm_per_ms"]
    if not isinstance(name, str) or not 1 <= len(name) <= 64 or not name.isascii() or not name.isprintable():
        raise ValueError("invalid scene name")
    if type(gap) is not int or not 1 <= gap <= 1000 or type(speed) is not int or not 1 <= speed <= 1000:
        raise ValueError("invalid continuity limits")
    return assemble_scene(name, gap, speed, ArchivedPoseSource(document["frames"]))


def assemble_scene(name: str, max_gap: int, max_speed: int, source: PoseSource) -> Scene:
    poses = source.frames()
    if not isinstance(poses, tuple) or not 2 <= len(poses) <= 10_000:
        raise ValueError("scene requires 2–10000 frames")
    for pose in poses:
        if not isinstance(pose, Pose) or type(pose.ms) is not int or not 0 <= pose.ms <= 3_600_000:
            raise ValueError("invalid pose or timestamp")
        if (not isinstance(pose.xyz_mm, tuple) or len(pose.xyz_mm) != 3
                or any(type(n) not in (int, float) or not -1e6 <= n <= 1e6 for n in pose.xyz_mm)):
            raise ValueError("invalid position")
        if type(pose.heading_deg) not in (int, float) or not 0 <= pose.heading_deg < 360:
            raise ValueError("invalid heading")
    for start, end in zip(poses, poses[1:]):
        elapsed = end.ms - start.ms
        if not 0 < elapsed <= max_gap:
            raise ValueError("discontinuous pose timestamps")
        if math.dist(start.xyz_mm, end.xyz_mm) > max_speed * elapsed:
            raise ValueError("discontinuous pose position")
    return Scene(name, poses, tuple(frame.ms for frame in poses))


class MemoryAudit:
    def __init__(self):
        self.events = []

    def record(self, event: dict) -> None:
        self.events.append(event)


def serialized(pose: Pose) -> dict:
    return {"ms": pose.ms, "xyz_mm": pose.xyz_mm, "heading_deg": pose.heading_deg}


def run_scenario(scene: Scene, fault_ms: int | None, audit: AuditSink) -> dict:
    start, stop = scene.timestamps[0], scene.timestamps[-1]
    waypoints = tuple(sorted(set(scene.timestamps) | {(start + stop) // 2}))
    if fault_ms is not None and fault_ms not in waypoints:
        raise ValueError("fault must identify a scenario waypoint")
    recovered = 0
    for instant in waypoints:
        # A controlled transient sampling fault leaves replay progress unchanged.
        for attempt in (1, 2):
            if instant == fault_ms and attempt == 1:
                audit.record({"event": "sample_retry", "at_ms": instant, "attempt": attempt})
                recovered += 1
                continue
            final = scene.at(instant)
            break
    audit.record({"event": "scenario_complete", "samples": len(waypoints)})
    return {"scene": scene.name, "samples": len(waypoints), "recoveries": recovered,
            "final": serialized(final)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline immersive training replay")
    parser.add_argument("--role", choices=("observer", "operator"), default="observer",
                        help="synthetic fixture role; not an authenticated identity")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("validate")
    commands.add_parser("sample").add_argument("ms", type=int)
    commands.add_parser("scenario").add_argument("--fault-ms", type=int)
    commands.add_parser("measure").add_argument("--samples", type=int, choices=range(1, 101), default=10)
    args = parser.parse_args()
    if args.action == "scenario" and args.role != "operator":
        parser.error("scenario requires the synthetic operator role")
    try:
        with ZipFile(sys.argv[0]) as archive:
            asset = archive.getinfo("about.txt")
            if asset.file_size > 1024 * 1024:
                raise ValueError("scene exceeds local size limit")
            scene = load_scene(json.loads(archive.read(asset)))
        if args.action == "validate":
            result = {"scene": scene.name, "frames": len(scene.poses), "runtime": "offline"}
        elif args.action == "sample":
            result = serialized(scene.at(args.ms))
        elif args.action == "scenario":
            audit = MemoryAudit()
            result = run_scenario(scene, args.fault_ms, audit)
            result["audit"] = audit.events
        else:
            start, stop = scene.timestamps[0], scene.timestamps[-1]
            began = perf_counter_ns()
            for index in range(args.samples):
                scene.at(start + (stop - start) * index // max(1, args.samples - 1))
            result = {"samples": args.samples, "elapsed_ns": perf_counter_ns() - began,
                      "frame_count": len(scene.poses), "runtime": "offline"}
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
"""


def build_program(scaffold: type["Scaffold"], case: type["Case"]) -> "Scaffold":
    """Provide package data and deterministic acceptance vectors to LocalFactory."""
    return scaffold(
        "immersive-replay.pyz", SOURCE, SCENE,
        (
            case(("validate",), '{"frames":3,"runtime":"offline","scene":"training-loop"}'),
            case(("sample", "50"), '{"heading_deg":0.0,"ms":50,"xyz_mm":[500.0,0.0,0.0]}'),
            case(("sample", "201"), "", 2),
            case(("scenario",), "", 2),
            case(("--role", "operator", "scenario", "--fault-ms", "100"),
                 '{"audit":[{"at_ms":100,"attempt":1,"event":"sample_retry"},'
                 '{"event":"scenario_complete","samples":3}],"final":'
                 '{"heading_deg":30,"ms":200,"xyz_mm":[1000,0,1000]},'
                 '"recoveries":1,"samples":3,"scene":"training-loop"}'),
        ),
    )
