"""Trusted Micro product: prioritize, filter and summarize a synthetic work queue."""

_SOURCE = r"""import argparse
import json

def plan_queue(tasks, budget, label=None):
    if not isinstance(tasks, list) or not 0 <= budget <= 1440:
        raise ValueError("invalid queue or time budget")
    seen = set()
    for task in tasks:
        if (not isinstance(task, dict) or set(task) != {"id", "priority", "minutes", "label"}
                or not isinstance(task["id"], str) or not task["id"] or task["id"] in seen
                or not isinstance(task["label"], str) or type(task["priority"]) is not int
                or not 1 <= task["priority"] <= 5 or type(task["minutes"]) is not int
                or not 1 <= task["minutes"] <= 1440):
            raise ValueError("invalid or duplicate task")
        seen.add(task["id"])
    selected = []
    left = budget
    for task in sorted(tasks, key=lambda item: (-item["priority"], item["id"])):
        if (label is None or task["label"] == label) and task["minutes"] <= left:
            selected.append(task["id"])
            left -= task["minutes"]
    return {"selected": selected, "minutes_remaining": left}

if __name__ == "__main__":
    import sys
    from zipfile import ZipFile
    parser = argparse.ArgumentParser(description="Prioritized local work queue")
    parser.add_argument("minutes", type=int)
    parser.add_argument("--label")
    args = parser.parse_args()
    try:
        with ZipFile(sys.argv[0]) as archive:
            queue = json.loads(archive.read("about.txt"))
        print(json.dumps(plan_queue(queue, args.minutes, args.label), sort_keys=True))
    except ValueError as exc:
        parser.exit(2, f"{exc}\n")
"""

_ASSET = """[
  {"id":"draft","priority":5,"minutes":30,"label":"writing"},
  {"id":"proof","priority":4,"minutes":15,"label":"writing"},
  {"id":"triage","priority":4,"minutes":10,"label":"operations"},
  {"id":"cleanup","priority":2,"minutes":20,"label":"operations"}
]
"""


def build_program(scaffold, case):
    return scaffold("queue-planner.pyz", _SOURCE, _ASSET, (
        case(("50",), '{"minutes_remaining": 5, "selected": ["draft", "proof"]}'),
        case(("30", "--label", "operations"), '{"minutes_remaining": 0, "selected": ["triage", "cleanup"]}'),
        case(("0",), '{"minutes_remaining": 0, "selected": []}'),
        case(("-1",), "", 2),
    ))
