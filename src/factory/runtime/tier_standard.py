"""Trusted, offline Standard product scaffold: Progress Quest."""

_SOURCE = """import argparse
from contextlib import closing, contextmanager
from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import NamedTemporaryFile


DB = Path("quest.sqlite3")
CHECKPOINT = Path("quest-checkpoint.json")
APPLICATION_ID = 0x51555354
VERSION = 1
GOALS = (2, 3, 5)


class SaveError(ValueError):
    pass


@dataclass(frozen=True)
class Progress:
    level: int = 1
    points: int = 0

    def __post_init__(self):
        if type(self.level) is not int or not 1 <= self.level <= len(GOALS) + 1:
            raise SaveError("invalid level")
        cap = GOALS[self.level - 1] if self.level <= len(GOALS) else 1
        if type(self.points) is not int or not 0 <= self.points < cap:
            raise SaveError("invalid progress points")

    def practice(self):
        if self.level > len(GOALS):
            return self
        if self.points + 1 == GOALS[self.level - 1]:
            return Progress(self.level + 1)
        return Progress(self.level, self.points + 1)

    def report(self):
        state = "complete" if self.level > len(GOALS) else "in-progress"
        return f"level={self.level} points={self.points} state={state}"


@contextmanager
def open_save():
    with closing(sqlite3.connect(DB, timeout=2)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        application_id, = db.execute("PRAGMA application_id").fetchone()
        version, = db.execute("PRAGMA user_version").fetchone()
        if application_id == 0 and version == 0 and not db.execute(
            "SELECT 1 FROM sqlite_schema LIMIT 1"
        ).fetchone():
            db.execute("CREATE TABLE progress (id INTEGER PRIMARY KEY CHECK (id = 1), "
                       "level INTEGER NOT NULL, points INTEGER NOT NULL)")
            db.execute("INSERT INTO progress VALUES (1, 1, 0)")
            db.execute(f"PRAGMA application_id = {APPLICATION_ID}")
            db.execute(f"PRAGMA user_version = {VERSION}")
        elif application_id != APPLICATION_ID or version != VERSION:
            raise SaveError("unsupported save identity or schema version")
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise SaveError("save integrity check failed")
        records = db.execute("SELECT id, level, points FROM progress").fetchall()
        if len(records) != 1 or records[0][0] != 1:
            raise SaveError("missing or invalid progress record")
        yield db, Progress(*records[0][1:])


def checkpoint(progress):
    data = {"version": VERSION, "level": progress.level, "points": progress.points}
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", dir=CHECKPOINT.parent, delete=False,
                                encoding="utf-8") as stream:
            temporary = Path(stream.name)
            stream.write(json.dumps(data, sort_keys=True) + "\\n")
        temporary.replace(CHECKPOINT)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def read_checkpoint():
    try:
        with CHECKPOINT.open(encoding="utf-8") as stream:
            payload = json.loads(stream.read(4097))
    except (OSError, UnicodeError, ValueError) as exc:
        raise SaveError("invalid or unavailable checkpoint") from exc
    if not isinstance(payload, dict) or payload.keys() != {"version", "level", "points"}:
        raise SaveError("invalid checkpoint structure")
    if type(payload["version"]) is not int or payload["version"] != VERSION:
        raise SaveError("unsupported checkpoint version")
    return Progress(payload["level"], payload["points"])


def run(action):
    restored = read_checkpoint() if action == "restore" else None
    with open_save() as (db, progress):
        if action == "checkpoint":
            checkpoint(progress)
        if action in {"practice", "restore"}:
            progress = restored if action == "restore" else progress.practice()
            db.execute("UPDATE progress SET level = ?, points = ? WHERE id = 1",
                       (progress.level, progress.points))
    return progress


def main():
    parser = argparse.ArgumentParser(description="Progress Quest offline progression tracker")
    parser.add_argument("action", choices=("status", "practice", "checkpoint", "restore"))
    try:
        print(run(parser.parse_args().action).report())
    except (SaveError, sqlite3.DatabaseError, OSError) as exc:
        print("save rejected", file=sys.stdout)
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
"""


def build_program(Scaffold, Case):
    """Adapt Progress Quest to the shared versioned scaffold catalog."""
    return Scaffold(
        "progress-quest.pyz",
        _SOURCE,
        "Progress Quest\nOriginal offline three level practice campaign.\n"
        "Complete successive levels with 2, 3 and 5 practice sessions.\n",
        (
            Case(("restore",), "save rejected", 2),
            Case(("practice",), "level=1 points=1 state=in-progress"),
            Case(("checkpoint",), "level=1 points=1 state=in-progress"),
            Case(("practice",), "level=2 points=0 state=in-progress"),
            Case(("status",), "level=2 points=0 state=in-progress"),
            Case(("restore",), "level=1 points=1 state=in-progress"),
            Case(("status",), "level=1 points=1 state=in-progress"),
            Case(("practice",), "level=2 points=0 state=in-progress"),
        ),
    )
