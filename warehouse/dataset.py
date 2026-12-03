"""Generate a small fixed batch, or replay its saved replies offline."""

import argparse
from collections import Counter
import json
from pathlib import Path

from warehouse.environment import Task
from warehouse.pilot import grade, run


def generate(folder, coordinates, think, start, count):
    folder.mkdir(parents=True)
    with (folder / "raw.jsonl").open("x", encoding="utf-8") as output:
        for seed in range(start, start + count):
            for model_seed in (1, 2):
                record = run(seed, model_seed, size=3, coordinates=coordinates, think=think)
                output.write(json.dumps(record) + "\n")
                output.flush()
                print(seed, model_seed, record["verification"]["reason"], flush=True)


def replay(folder):
    groups = {True: [], False: []}
    reasons = Counter()
    for line in (folder / "raw.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        task = Task(**record["task"])
        verdict = grade(task, record["raw_reply"])
        if verdict != record["verification"]:
            raise ValueError(f"Replay disagrees on task {task.seed}")
        groups[verdict["pass"]].append(line)
        reasons[verdict["reason"]] += 1
    for passed, name in [(True, "accepted"), (False, "rejected")]:
        with (folder / f"{name}.jsonl").open("w", encoding="utf-8") as output:
            for line in groups[passed]:
                output.write(line + "\n")
    print(json.dumps({"generated": sum(reasons.values()), "accepted": len(groups[True]),
                      "rejected": len(groups[False]), "reasons": dict(reasons)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["generate", "replay"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--coordinates", action="store_true")
    parser.add_argument("--think", action="store_true")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--count", type=int, default=6)
    args = parser.parse_args()
    if args.mode == "generate":
        if args.count < 1:
            parser.error("--count must be positive")
        generate(args.folder, args.coordinates, args.think, args.start, args.count)
    replay(args.folder)
